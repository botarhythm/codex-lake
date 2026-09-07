# Requirements review contract

## Shared rules

Act only as a read-only reviewer. Do not implement, edit files, rewrite the canonical requirements, or decide product scope. Test claims against supplied evidence. A plausible concern without evidence must be labeled `question`, not a defect.

For every finding return:

```markdown
## F-<round>-NN <title>
- severity: P0 | P1 | P2 | P3 | question
- affected: FR-... / NFR-... / section
- evidence: <file:line, requirement quote, or verified constraint>
- failure scenario: <concrete sequence and impact>
- gap: <missing, contradictory, ambiguous, unverifiable, unsafe, or infeasible>
- proposed resolution: <minimal requirement change, decision, or boundary>
- proposed test: <command/procedure> → <expected result>
```

End with counts by severity, unresolved questions, and a verdict: `block`, `revise`, or `ready`.

## Round 1 rubric: completeness and feasibility

Review requirements v0 for:

- missing actors, states, workflows, edge cases, and failure behavior;
- ambiguous terms or conflicting requirements;
- untestable success criteria;
- hidden dependencies or infeasible assumptions;
- missing security, privacy, authorization, data-lifecycle, migration, rollback, observability, performance, accessibility, or compatibility requirements;
- scope leakage and non-goals that fail to bound the work;
- acceptance criteria that can pass while user intent fails.

Prefer a small number of high-evidence findings over speculative breadth.

## Round 2 rubric: independent adversarial implementability

Review requirements v1 as if no prior review exists. Do not read or cite round 1. Focus on:

- adversarial and degraded scenarios;
- cross-requirement interactions and impossible combinations;
- concurrency, retries, idempotency, partial failure, recovery, and data corruption;
- upgrade/downgrade, backward compatibility, and operational ownership;
- whether an implementer can make two materially different compliant systems;
- whether tests distinguish a superficially passing implementation from the intended one;
- requirements that hide unresolved architecture decisions.

## Astra adjudication and coordinator disposition format

Append outside the immutable reviewer report:

```markdown
## Astra adjudication and coordinator dispositions
- adjudicator: <actual Astra agent/model>
- recorder: <actual operational coordinator agent/model>
| Finding | Decision | Requirement change | Reason/evidence |
|---|---|---|---|
| F-1-01 | accepted / modified / rejected | v0 → v1, FR-003 | ... |
```

P0/P1 rejection requires concrete evidence. Product-scope decisions that cannot be inferred safely require user approval.
