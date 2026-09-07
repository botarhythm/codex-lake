# A1 / A2 capacity policy

A1/A2 describes where Astra is used, independently of reasoning effort. It adapts Ocean's F1/F2 capacity cycle without importing Claude pricing or cache assumptions.

## Choose and record the phase

Honor explicit user declarations: `A1` means normal Astra-led operation; `A2` or a request to conserve Astra means a lighter coordinator with focused Astra judgments. Preserve this choice across turns. With no declaration, use A1. Never change the root model simply because a recommendation differs.

| Responsibility | A1 | A2 |
|---|---|---|
| Operational coordinator | `gpt-6-astra` | `gpt-5.6-sol`; explicitly select available Terra if Sol is unavailable |
| Requirements, important AC/design decisions | Astra | Fresh Astra judgment; light coordinator records the decision |
| Mechanically closed implementation | Sol/Terra; Astra medium when appropriate | Sol/Terra; Luna for tiny bounded work |
| Ambiguous or difficult implementation | Astra | Light coordinator investigates/decomposes, then Astra handles judgment |
| Requirements reviews | Two independent fresh Astra reviewers | The same two reviews |
| Verification and routine progress | Appropriate worker/coordinator | Light coordinator and local commands |
| Elevated audits | Fresh Astra | Fresh Astra |

Record state at the start of the target project's `KNOWLEDGE.md`:

```yaml
lake_capacity:
  requested_phase: A1
  selection_source: default # default / user
  effective_phase: A1 # A1 / A2 / null when actual root is unknown
  root_model: gpt-6-astra
  phase_status: active # active / transition-pending / capacity-blocked
  quota_observed_at: null
  quota_scope: unknown # account / model / unknown
  quota_remaining_percent: null
  quota_resets_at: null
  recommendation: null
  reason: initial configuration
```

The quota snapshot is account-wide or model-specific evidence, not a quota allocation owned by the repository. Do not put account IDs, authentication data, or other secrets in artifacts.

## Read quota conservatively

Use `get_usage_limits` when available at startup, before unusually large dispatch, on a limit error, or at a phase transition. Avoid per-task polling. Parse the tool's JSON text or structured payload and add its acquisition timestamp as `observed_at`; retain only needed rate-limit fields. Prefer `rateLimitsByLimitId`; use the legacy field only when the map is unavailable.

Confirm which bucket IDs apply to the target Astra model before supplying `applicable_limits`. Mark shared `codex` capacity as `account`, never as Astra-only. Never borrow Spark's separate bucket. If applicability is unknown, leave the map empty. Compute remaining as clamped `100 - usedPercent`; null, invalid, stale, future-dated, or reset-expired observations are unknown. Missing secondary windows may mean not applicable; malformed existing windows make the result incomplete. Re-fetch after the reset time instead of assuming recovery. Unknown or incomplete quota limits large dispatch; it does not imply zero or infinite capacity.

Suggested phase thresholds start at remaining <=20% for A2 and >=40% for A1; between them retain the requested phase. They are adjustable Lake policy, not product limits or verified savings. No automatic switching. An exhausted model-only bucket blocks Astra but need not block independent light work; an exhausted shared bucket blocks all work consuming that bucket. Keep `requested_phase` intact and record `capacity-blocked` separately. Explicit runtime limit errors stop affected calls even if a previous snapshot looked healthy.

## Genuine A2 transition

Delegating from an Astra root leaves the coordinator on Astra. Until the actual root changes, record `effective_phase: A1`, `requested_phase: A2`, and `transition-pending`.

Checkpoint changed paths, outstanding tasks, confirmed requirements, decisions, and raw validation evidence in the target repository. Write a short handoff. Use a supported existing-task model switch or a user-provided light-model task, then verify the actual root before marking A2 active. Do not create a new user-visible task without an explicit request. A running root cannot change its identity through skill text. Complete safe checkpoint work while awaiting a required switch; don't run a long Astra conversation and describe it as full A2.

## Astra entry points in A2

1. Requirements/AC design and material design adjudication, including the two requirements reviews.
2. Returned-task diagnosis after two self-correction cycles, an AC dispute, or an out-of-scope requirement. Astra chooses AC repair, decomposition, direct solution, or a user decision. Workers never rewrite their own AC.
3. Audit: every security/irreversible task, first result for executor × project, result without mechanical AC, and self-corrected result. Sample about every fifth ordinary result, using the repository's completed-task count across sessions. Audit requests use Astra; normal passing tasks do not all return to Astra.

For irreversible actions, Astra evaluates the plan before execution and evidence afterwards; existing user authority remains valid. Model adjudication does not grant new user permissions. Reuse solved patterns and executable AC on cheaper workers the next time.

Create each fresh Astra packet under `tasks/runs/`: judgment needed and reason, settled scope, exact requirement/task/rule paths and revision, relevant raw diff/error/AC evidence paths, attempts, and read/write constraints. Summarize background, not primary evidence. Use `fork_turns="none"` and no inherited conversation. Record the answer durably in requirements, dispositions, ADR, or task results.

## Quality and billing boundaries

A2 preserves two independent Astra requirement reviews with separate dispositions, clean round-2 input, and no unresolved P0/P1. The light coordinator applies verified Astra decisions; it cannot independently weaken requirements or acceptance criteria. Review the requirements set, not every implementation task. For material amendments, record affected requirements and review the changed scope. If Astra capacity is unavailable, new requirements remain `review-blocked`; already approved independent work may continue on an available permitted route.

Claude Pro remains a selective second opinion, not an overflow pool. Never auto-enable API billing, extra usage, credit purchase, or usage resets. Do not repeatedly ask for approval for normal, already authorized subscription usage. No exact savings, dollar cost, or quota-to-token conversion is claimed.

## Offline helpers and routing evidence

Run from the Lake skill directory:

```text
python scripts/capacity_policy.py <absolute-request.json>
python scripts/scope_size.py <target-path> [more-paths]
```

`capacity_policy.py` is advice only: it reads input and prints JSON without calling models, changing state, or selecting an execution backend. The coordinator verifies available effort levels, explicit model requests, host permissions, runtime limits, and actual root before dispatch. Store its output plus actual execution metadata as `tasks/runs/<task>-routing.json`; update only the current-state fields in `KNOWLEDGE.md`.

Example request (the timestamp and quota values are illustrative; acquire live ones):

```json
{
  "requested_phase": "A2",
  "root_model": "gpt-5.6-sol",
  "available_models": ["gpt-6-astra", "gpt-5.6-sol"],
  "applicable_limits": {"codex": "account"},
  "max_age_seconds": 900,
  "low_threshold": 20,
  "high_threshold": 40,
  "usage": {
    "observed_at": "2026-09-07T00:00:00Z",
    "rateLimitsByLimitId": {
      "codex": {"primary": {"usedPercent": 2, "resetsAt": 1788742800}}
    }
  },
  "task": {
    "stage": "implementation",
    "ac_complete": true,
    "mechanical_ac": true,
    "bounded_impact": true,
    "judgment_required": false,
    "attempts": 0,
    "done_index": 1
  }
}
```

Optional task flags: `tiny`, `security`, `irreversible`, `first_executor_result`, `unresolved_hard_reasoning`; `return_reason` can be `ac-dispute` or `blocked`. Stages: `implementation`, `requirements`, `review`, `diagnosis`, `audit`, `preflight`, `postcheck`. `done_index` is the ordinal of the completed result for audit sampling (0 before completion). `audit_required` describes the additional review obligation, not permission for the implementer to self-audit.

`candidate_model: null` or `dispatch_blocked: true` forbids dispatch on that advice. A recommendation is never an applied phase. If usage is unknown, restrict large parallel work and gather evidence. `phase_status` may be blocked by Astra-only quota while an independent light task has `dispatch_blocked: false`.

Record actual model/agent ID, effort, phase, routing reason, primary evidence paths, start/end time, and available usage (`null` if absent). Keep parent and worker usage separate; do not sum cumulative counters twice. Compare completed quality, time, returned rate, and audit findings as well as call count. `scope_size.py` estimates input scale only and skips generated/dependency paths, symbolic links/junctions, hardlink duplicates, oversized and binary files; its errors must be disclosed rather than treating an incomplete scan as complete.
