# Lake lifecycle

## State machine

| State | Owner | Required output | Exit condition |
|---|---|---|---|
| `brief` | Terra | Confirmed objective, constraints, non-goals | Enough clarity to draft stable requirement IDs |
| `requirements-draft` | Terra | Requirements v0 | Review packet is self-contained |
| `lake-review:r1` | Opus reviewer 1 | Evidence-backed report | Report captured unchanged |
| `lake-review:revision-1` | Terra | Requirements v1 + dispositions | Every r1 finding decided |
| `lake-review:r2` | New Opus reviewer 2 | Independent report | Report captured unchanged |
| `requirements-approved` | Terra/user | Requirements v2 + dispositions | No unresolved P0/P1 |
| `design` | Terra | ADRs and compact architecture | Decisions map to requirement IDs |
| `tasks` | Terra | One file per executable task | Every approved requirement is covered |
| `implementation` | Opus/Sonnet | Scoped code/docs changes | Task AC evaluated |
| `verification` | Worker/Terra | Raw AC and integration evidence | Required checks pass |
| `audit` | Terra | Intent-gap assessment | No unhandled requirement gap |
| `done` | Terra | Current state and handoff | DoD satisfied |

Never move backward by overwriting history. Add a requirement version entry, ADR amendment, review disposition, or returned-task report.

## Canonical artifacts

- `AGENTS.md`: durable repository rules; closest file wins.
- `KNOWLEDGE.md`: the only current-state board; rewrite current truth rather than append a diary.
- `docs/requirements/<slug>.md`: canonical approved specification with stable IDs and version history.
- `docs/reviews/<slug>-opus-r1.md`: immutable round-1 report plus Terra dispositions.
- `docs/reviews/<slug>-opus-r2.md`: immutable round-2 report plus Terra dispositions.
- `docs/adr/NNNN-<slug>.md`: why a material decision was made; amend rather than erase.
- `tasks/T-*.md`: executable contract and worker report.
- `tasks/archive/`: completed task contracts after integration.

## Requirement template

```markdown
# <Feature> requirements

- status: requirements-draft
- version: 0
- owner: gpt-5.6-terra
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

Create a new non-persistent Opus CLI process. Provide requirements v1 and source evidence only. Explicitly prohibit reading `docs/reviews/*-opus-r1.md`. Do not paste round-1 findings into the round-2 prompt. The second report should discover remaining gaps independently, not verify compliance with the first report.

## Parallel work

Parallelize read-heavy exploration and tasks with disjoint paths. Serialize requirements ownership, disposition, shared schema changes, migrations, integration, and writes to the same files. Each worker must name its allowed paths and must not use stash, checkout, reset, or broad cleanup commands.
