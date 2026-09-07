import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'plugins/codex-lake/skills/lake/scripts'


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


policy = load('capacity_policy')
scope = load('scope_size')
NOW = 1788739200  # 2026-09-07T00:00:00Z


def request():
    return {'requested_phase': 'A2', 'root_model': 'gpt-5.6-sol',
            'available_models': ['gpt-6-astra', 'gpt-5.6-sol', 'gpt-5.6-luna'],
            'applicable_limits': {'codex': 'account'},
            'usage': {'observed_at': '2026-09-07T00:00:00Z', 'rateLimitsByLimitId': {
                'codex': {'primary': {'usedPercent': 2, 'resetsAt': NOW + 3600}}}},
            'task': {'ac_complete': True, 'mechanical_ac': True, 'bounded_impact': True,
                     'judgment_required': False, 'done_index': 1}}


class CapacityTests(unittest.TestCase):
    def decide(self, data):
        return policy.decide(data, NOW)

    def test_closed_a2_and_tiny(self):
        data = request()
        result = self.decide(data)
        self.assertEqual(result['candidate_model'], 'gpt-5.6-sol')
        self.assertFalse(result['audit_required'])
        self.assertEqual(result['quota']['remaining_percent'], 98)
        data['task']['tiny'] = True
        self.assertEqual(self.decide(data)['candidate_model'], 'gpt-5.6-luna')

    def test_a1_root_and_medium(self):
        data = request()
        data.update(requested_phase='A1', root_model='gpt-6-astra', available_models=['gpt-6-astra'])
        result = self.decide(data)
        self.assertEqual((result['effective_phase'], result['phase_status'], result['effort']), ('A1', 'active', 'medium'))

    def test_root_transition_is_not_performed(self):
        data = request()
        data['root_model'] = 'gpt-6-astra'
        original = copy.deepcopy(data)
        result = self.decide(data)
        self.assertEqual((result['requested_phase'], result['effective_phase'], result['phase_status']), ('A2', 'A1', 'transition-pending'))
        self.assertEqual(data, original)

    def test_escalation_and_mandatory_audits(self):
        for task_patch in ({'attempts': 2}, {'return_reason': 'ac-dispute'}, {'judgment_required': True}):
            data = request()
            data['task'].update(task_patch)
            self.assertEqual(self.decide(data)['candidate_model'], 'gpt-6-astra')
        for task_patch in ({'security': True}, {'irreversible': True}, {'first_executor_result': True}, {'attempts': 1}, {'mechanical_ac': False}, {'done_index': 5}):
            data = request()
            data['task'].update(task_patch)
            self.assertTrue(self.decide(data)['audit_required'])

    def test_unknown_task_does_not_route_as_closed(self):
        data = request()
        data['task'] = {}
        self.assertEqual(self.decide(data)['candidate_model'], 'gpt-6-astra')

    def test_threshold_boundaries_are_advisory(self):
        for used, phase, expected in [(80, 'A1', 'A2'), (60, 'A2', 'A1'), (70, 'A2', 'A2'), (70, 'A1', 'A1')]:
            data = request()
            data['requested_phase'] = phase
            data['usage']['rateLimitsByLimitId']['codex']['primary']['usedPercent'] = used
            result = self.decide(data)
            self.assertEqual(result['recommendation'], expected)
            self.assertEqual(result['requested_phase'], phase)

    def test_stale_unknown_expired_and_invalid_usage(self):
        for patch in ({'usedPercent': None}, {'usedPercent': True}, {'usedPercent': '2'}, {'usedPercent': float('nan')}, {'resetsAt': NOW}):
            data = request()
            data['usage']['rateLimitsByLimitId']['codex']['primary'].update(patch)
            self.assertIsNone(self.decide(data)['quota']['remaining_percent'])
        for observed in (None, '2026-09-06T00:00:00Z', '2026-09-08T00:00:00Z', '2026-09-07T00:00:00'):
            data = request()
            data['usage']['observed_at'] = observed
            self.assertIsNone(self.decide(data)['quota']['remaining_percent'])

    def test_spark_does_not_substitute_and_mapping_precedence(self):
        data = request()
        data['usage']['rateLimitsByLimitId'] = {'codex_bengalfox': {'primary': {'usedPercent': 0, 'resetsAt': NOW + 50}}}
        data['usage']['rateLimits'] = {'limitId': 'codex', 'primary': {'usedPercent': 0, 'resetsAt': NOW + 50}}
        self.assertIsNone(self.decide(data)['quota']['remaining_percent'])

    def test_multiple_windows_partial_does_not_suggest_recovery(self):
        data = request()
        bucket = data['usage']['rateLimitsByLimitId']['codex']
        bucket['secondary'] = {'usedPercent': 90, 'resetsAt': NOW + 60}
        self.assertEqual(self.decide(data)['quota']['remaining_percent'], 10)
        bucket['secondary'] = {'usedPercent': None, 'resetsAt': NOW + 60}
        self.assertEqual(self.decide(data)['recommendation'], 'A2')

    def test_limits_block_review_without_billing_fallback(self):
        data = request()
        data['task']['stage'] = 'review'
        data['usage']['rateLimitsByLimitId']['codex']['primary']['usedPercent'] = 100
        result = self.decide(data)
        self.assertTrue(result['dispatch_blocked'])
        self.assertEqual(result['review_status'], 'review-blocked')
        self.assertFalse(result['extra_billing_allowed'])

    def test_model_only_limit_allows_independent_light_work(self):
        data = request()
        data['applicable_limits']['astra'] = 'model'
        data['usage']['rateLimitsByLimitId']['astra'] = {'primary': {'usedPercent': 100, 'resetsAt': NOW + 100}}
        result = self.decide(data)
        self.assertEqual(result['phase_status'], 'capacity-blocked')
        self.assertFalse(result['dispatch_blocked'])

    def test_no_model_substitution(self):
        data = request()
        data['available_models'] = ['gpt-5.6-sol']
        data['task']['stage'] = 'review'
        self.assertIsNone(self.decide(data)['candidate_model'])
        self.assertTrue(self.decide(data)['dispatch_blocked'])

    def test_requirements_review_does_not_schedule_an_implementation_audit(self):
        data = request()
        data['task'] = {'stage': 'review'}
        result = self.decide(data)
        self.assertFalse(result['audit_required'])
        self.assertEqual(result['candidate_model'], 'gpt-6-astra')

    def test_invalid_settings(self):
        for patch in ({'requested_phase': 'F1'}, {'low_threshold': 60, 'high_threshold': 20}, {'max_age_seconds': -1}):
            data = request()
            data.update(patch)
            with self.assertRaises(ValueError):
                self.decide(data)


class ScopeTests(unittest.TestCase):
    def test_overlap_generated_binary_and_hardlinks(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'a.py'
            source.write_bytes(b'12345678')
            (root / 'notes.md').write_bytes(b'123456')
            (root / 'binary.py').write_bytes(b'\0bad')
            (root / 'dist').mkdir()
            (root / 'dist/x.py').write_bytes(b'ignored')
            (root / 'copy.py').hardlink_to(source)
            result = scope.measure([root, source, root / 'dist'])
            self.assertEqual((result['files'], result['estimated_input_tokens']), (2, 4))

    def test_missing_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(scope.measure([Path(folder) / 'missing'])['errors'])

    def test_symlink_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'a.py').write_bytes(b'1234')
            try:
                (root / 'alias.py').symlink_to(root / 'a.py')
            except OSError:
                self.skipTest('OS does not permit symlink creation')
            self.assertEqual(scope.measure([root])['files'], 1)


if __name__ == '__main__':
    unittest.main()
