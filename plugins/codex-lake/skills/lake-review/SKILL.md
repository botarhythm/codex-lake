---
name: lake-review
description: Harden requirements through two independent GPT-6 Codex reviews with evidence-backed revisions and finding dispositions; use Claude selectively for a focused second opinion. Use for lake-review, /lake-review, requirements hardening, specification gap analysis, or Lake's requirements-review phase.
---

# Lake Review

Review one canonical requirements document in two fresh GPT-6 contexts. `$lake-review` is the formal entrypoint; `/lake-review` in text is informal. Astra owns important specification decisions and verifies every finding. In A2, the light operational coordinator prepares packets and records/applies Astra adjudications; it does not independently weaken requirements or AC. This skill authorizes native Codex reviewer subagents where host policy permits them.

Read [model-contract.md](references/model-contract.md) for models, isolation, and capacity policy, and [review-contract.md](references/review-contract.md) for rubrics and finding format.

Read the shared [A1/A2 capacity policy](../lake/references/capacity-policy.md). Both phases retain two independent Astra review rounds. Astra quota exhaustion blocks new requirements approval, not already approved independent work on an available route.

## Prepare

Use the user/Lake-selected canonical requirements, applicable `AGENTS.md`, and relevant primary sources. If no input is authoritative, resolve that ambiguity. Add stable requirement IDs in a recorded coordinator revision if absent. State confirmed decisions and scope exclusions.

Each reviewer is read-only: no implementation, canonical edits, or product-scope decisions. Give exact evidence paths rather than a coordinator's interpretation. Create `tasks/runs/<slug>-rN.prompt.md` and a requirements snapshot for each round. The snapshot must contain the current specification but omit previous review reports, dispositions, and review-specific version history; record its canonical version and hash separately. The reviewer uses this snapshot and primary evidence, not the full coordinator conversation.

## Round 1: completeness and feasibility

1. Dispatch a fresh `gpt-6-astra` reviewer with no inherited history, high reasoning, the round-1 rubric, snapshot, rule/evidence paths, and read-only instructions.
2. Preserve the returned report unchanged as `docs/reviews/<slug>-r1.md`. Save agent/model identity and available raw output under `tasks/runs/`. For external CLI exceptions, retain actual raw JSON too.
3. Verify each finding against source. Record `accepted`, `modified`, or `rejected` with evidence in `docs/reviews/<slug>-r1-dispositions.md` and revise canonical requirements to v1. Reject unsupported findings; require concrete counter-evidence to reject P0/P1.

## Round 2: independent adversarial review

1. Prepare a clean v1 snapshot and new prompt containing only current requirements, confirmed scope, evidence, and the round-2 rubric.
2. Dispatch a different fresh GPT-6 agent with no inherited history. Prohibit reading round-1 reports, dispositions, raw output, prompts, and any history revealing them. Do not reuse the first agent or session.
3. Save the unchanged result as `docs/reviews/<slug>-r2.md` with separate metadata/raw evidence.
4. Verify and disposition all findings in `docs/reviews/<slug>-r2-dispositions.md`, then revise requirements to v2.

Fresh contexts reduce anchoring but are not different model families. A targeted Claude Opus second opinion can address important correlated blind spots under the model contract. It is optional by default and does not replace either Codex round. Preserve its report and resolve its findings before approval if it is performed. Explicit user requests for Claude or two Opus rounds override the default; disclose quota or model blockers instead of silently substituting.

## Quality gate

Set `requirements-approved` only when both immutable reports and both disposition tables exist, P0/P1 findings are resolved, requirement AC remain executable and traceable, and residual P2/P3 risks are recorded. Accepted/modified findings must map to changed requirement IDs and a regression check. A user scope decision must be reflected in the requirements before the gate is satisfied.

Otherwise report `review-blocked` with exact unresolved evidence or decision. An approved quality gate permits already authorized design/implementation; it does not demand redundant user confirmation.

Report canonical path/version/status, report/disposition paths, actual models, finding counts, residual risks, and whether Lake can enter design.
