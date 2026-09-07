#!/usr/bin/env python3
"""Offline Lake routing advice. Reads JSON; never dispatches or changes settings."""
import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ASTRA = 'gpt-6-astra'
LIGHT_ROOTS = ('gpt-5.6-sol', 'gpt-5.6-terra')


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def timestamp(value):
    if not isinstance(value, str):
        return None
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return result.timestamp() if result.tzinfo else None
    except ValueError:
        return None


def quota_summary(usage, applicable_ids, now, max_age_seconds):
    """Only caller-confirmed bucket mappings apply; Spark is never inferred."""
    unknown = {'scope': 'unknown', 'remaining_percent': None, 'resets_at': None,
               'blocked': False, 'blocked_scopes': [], 'incomplete': True, 'reason': 'missing-or-stale-usage'}
    observed = timestamp(usage.get('observed_at'))
    if observed is None or not 0 <= now - observed <= max_age_seconds:
        return unknown
    limits = usage.get('rateLimitsByLimitId')
    if not isinstance(limits, dict):
        legacy = usage.get('rateLimits')
        limits = {legacy.get('limitId'): legacy} if isinstance(legacy, dict) else {}
    windows, blocked_scopes, incomplete = [], set(), False
    for key, scope in applicable_ids.items():
        bucket = limits.get(key)
        if scope not in ('account', 'model') or not isinstance(bucket, dict):
            incomplete = True
            continue
        bucket_blocked = bool(bucket.get('rateLimitReachedType')) or bucket.get('spendControlReached') is True
        if bucket_blocked:
            blocked_scopes.add(scope)
        found = False
        for field in ('primary', 'secondary'):
            window = bucket.get(field)
            if window is None:
                continue
            if not isinstance(window, dict):
                incomplete = True
                continue
            used, reset = window.get('usedPercent'), window.get('resetsAt')
            if not number(used) or not number(reset) or reset <= now:
                incomplete = True
                continue
            remaining = min(100, max(0, 100 - used))
            windows.append((remaining, reset, scope, key))
            if remaining == 0:
                blocked_scopes.add(scope)
            found = True
        if not found:
            incomplete = True
    if not windows:
        return dict(unknown, blocked=bool(blocked_scopes), blocked_scopes=sorted(blocked_scopes), reason='no-current-applicable-window')
    remaining, reset, scope, key = min(windows)
    return {'scope': scope, 'limit_id': key, 'remaining_percent': remaining,
            'resets_at': reset, 'blocked': bool(blocked_scopes), 'blocked_scopes': sorted(blocked_scopes), 'incomplete': incomplete,
            'reason': 'partial-windows' if incomplete else 'observed'}


def decide(data, now=None):
    now = datetime.now(timezone.utc).timestamp() if now is None else now
    phase = data.get('requested_phase', 'A1')
    if phase not in ('A1', 'A2'):
        raise ValueError('requested_phase must be A1 or A2')
    low, high = data.get('low_threshold', 20), data.get('high_threshold', 40)
    age = data.get('max_age_seconds', 900)
    if not number(low) or not number(high) or not 0 <= low < high <= 100:
        raise ValueError('thresholds must satisfy 0 <= low < high <= 100')
    if not number(age) or age <= 0:
        raise ValueError('max_age_seconds must be positive')
    quota = quota_summary(data.get('usage') or {}, data.get('applicable_limits') or {}, now, age)
    remaining = quota['remaining_percent']
    recommendation = phase
    if quota['blocked'] or (remaining is not None and remaining <= low):
        recommendation = 'A2'
    elif remaining is not None and remaining >= high and not quota['incomplete']:
        recommendation = 'A1'
    root = data.get('root_model')
    effective = 'A1' if root == ASTRA else 'A2' if root in LIGHT_ROOTS else None
    status = 'active' if effective == phase else 'transition-pending'
    task = data.get('task') or {}
    stage = task.get('stage', 'implementation')
    if stage not in ('implementation', 'requirements', 'review', 'diagnosis', 'audit', 'preflight', 'postcheck'):
        raise ValueError('unknown task stage')
    attempts = task.get('attempts', 0)
    if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 0:
        raise ValueError('attempts must be a nonnegative integer')
    done_index = task.get('done_index', 0)
    if not isinstance(done_index, int) or isinstance(done_index, bool) or done_index < 0:
        raise ValueError('done_index must be a nonnegative integer')
    # Missing evidence is not proof that a task is mechanically closed.
    closed = all(task.get(key) is True for key in ('ac_complete', 'mechanical_ac', 'bounded_impact')) and task.get('judgment_required') is False
    mandatory_audit = any(task.get(k) is True for k in ('security', 'irreversible', 'first_executor_result')) or task.get('mechanical_ac') is not True or attempts > 0
    sampled = done_index > 0 and done_index % 5 == 0
    audit_required = stage == 'audit' or (stage == 'implementation' and (mandatory_audit or sampled))
    adjudication = stage in ('requirements', 'review', 'diagnosis', 'audit', 'preflight', 'postcheck') or attempts >= 2 or task.get('return_reason') in ('ac-dispute', 'blocked')
    needs_astra = adjudication or not closed
    candidates = [ASTRA] if needs_astra else list(LIGHT_ROOTS)
    if closed and task.get('tiny') is True:
        candidates.insert(0, 'gpt-5.6-luna')
    available = data.get('available_models', [])
    selected = next((m for m in candidates if m in available), None)
    if selected is None and closed and phase == 'A1' and ASTRA in available:
        selected = ASTRA
    effort = 'high' if adjudication or (selected == ASTRA and not closed) else 'medium'
    if selected == ASTRA and task.get('unresolved_hard_reasoning') is True:
        effort = 'xhigh'
    # This snapshot describes Astra-applicable quota. A model-only restriction
    # must not block unrelated workers; an account restriction applies to all.
    account_blocked = 'account' in quota['blocked_scopes']
    dispatch_blocked = selected is None or account_blocked or (quota['blocked'] and selected == ASTRA)
    if quota['blocked']:
        status = 'capacity-blocked'
    return {
        'requested_phase': phase, 'effective_phase': effective, 'phase_status': status,
        'root_model': root, 'recommendation': recommendation, 'quota': quota,
        'candidate_model': selected, 'effort': effort, 'dispatch_blocked': dispatch_blocked,
        'reason': 'astra-adjudication' if adjudication else 'judgment-not-mechanically-closed' if needs_astra else 'mechanically-closed',
        'audit_required': audit_required,
        'audit_reason': 'requested' if stage == 'audit' else 'mandatory' if audit_required and mandatory_audit else 'sample' if audit_required else 'none',
        'review_status': 'review-blocked' if stage == 'review' and dispatch_blocked else 'not-evaluated',
        'extra_billing_allowed': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='UTF-8 JSON request; see capacity-policy.md')
    args = parser.parse_args()
    try:
        result = decide(json.loads(args.input.read_text(encoding='utf-8')))
    except (ValueError, TypeError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    main()
