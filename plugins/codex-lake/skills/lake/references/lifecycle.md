# Lake lifecycle

A1 uses an Astra operational coordinator; A2 uses Sol/Terra. Important requirement/AC/design decisions and mandatory audits remain Astra judgments in both phases. Read [capacity-policy.md](capacity-policy.md) for the `lake_capacity` state block at the top of `KNOWLEDGE.md`.

## State machine

| State | Owner | Required output | Exit condition |
|---|---|---|---|
| `brief` | Operational coordinator | Confirmed objective, constraints, non-goals; one-page brief when exploratory | Enough clarity to draft stable requirement IDs |
| `requirements-draft` | Operational coordinator | Requirements v0 | Review packet is self-contained |
| `lake-review:r1` | Fresh GPT-6 reviewer 1 | Evidence-backed report | Report captured unchanged |
| `lake-review:revision-1` | Operational coordinator | Requirements v1 + dispositions | Every r1 finding decided |
| `lake-review:r2` | Fresh GPT-6 reviewer 2 | Independent report | Report captured unchanged |
| `requirements-approved` | Operational coordinator/user | Requirements v2 + dispositions | No unresolved P0/P1 |
| `design` | Operational coordinator | ADRs and compact architecture | Decisions map to requirement IDs |
| `tasks` | Operational coordinator | One file per executable task | Every approved requirement is covered |
| `implementation` | Codex worker | Scoped code/docs changes | Task AC evaluated |
| `verification` | Worker/Operational coordinator | Raw AC and integration evidence | Required checks pass |
| `audit` | Operational coordinator | Intent-gap assessment | No unhandled requirement gap |
| `done` | Operational coordinator | Current state and handoff | DoD satisfied |

Never move backward by overwriting history. Add a requirement version entry, ADR amendment, review disposition, or returned-task report.

## Canonical artifacts

- `AGENTS.md`: durable repository rules; closest file wins.
- `KNOWLEDGE.md`: the only current-state board; rewrite current truth rather than append a diary.
- `docs/requirements/<slug>.md`: canonical approved specification with stable IDs and version history.
- `docs/briefs/<slug>.md`: concise intent boundary for an exploratory request; preserve decisions and uncertainty without prescribing a solution.
- `docs/reviews/<slug>-r1.md`: immutable round-1 report; dispositions in `<slug>-r1-dispositions.md`.
- `docs/reviews/<slug>-r2.md`: immutable round-2 report; dispositions in `<slug>-r2-dispositions.md`.
- `docs/adr/NNNN-<slug>.md`: why a material decision was made; amend rather than erase.
- `tasks/T-*.md`: executable contract and worker report.
- `tasks/archive/`: completed task contracts after integration.
- `docs/<domain>/cases.jsonl` and `docs/<domain>/LEARNINGS.md`: Lake Loop evidence and distilled learning for recurring quality exploration.

## Requirement template

```markdown
# <Feature> requirements

- status: requirements-draft
- version: 0
- owner: <actual operational coordinator>
- adjudicator: gpt-6-astra
- created: YYYY-MM-DD

## Problem and users
## Outcomes and success measures
## Scope
### In scope
### Non-goals
## Functional requirements
- FR-001: ...
## Non-functional requirements
- NFR-001: ...
## Constraints and dependencies
## Security, privacy, migration, rollback, and observability
## Assumptions
## Unresolved questions
## Requirement acceptance criteria
- RAC-001: `<command or procedure>` → <expected result>
## Traceability
| Requirement | Design/ADR | Tasks | Verification |
## Version history
```

## Gates

- Requirements gate: two reports exist, dispositions exist, and no P0/P1 remains.
- Design gate: each material choice has rationale and maps to requirements.
- Task gate: each task has allowed/forbidden paths and 3–7 AC items.
- Implementation gate: the assigned worker and permissions match the model contract.
- Completion gate: task and integration AC pass, audits are complete, and current state is updated.

## Context isolation for review 2

Use a fresh GPT-6 agent with no inherited conversation. Supply a clean current-specification snapshot and source evidence only, as defined by Lake Review. Prohibit reading round-1 artifacts, dispositions, and history. The second report discovers remaining gaps independently.

## Parallel work

Parallelize read-heavy exploration and tasks with disjoint paths. Serialize requirements ownership, disposition, shared schema changes, migrations, integration, and writes to the same files. Each worker must name its allowed paths and must not use stash, checkout, reset, or broad cleanup commands.
