---
name: lake
description: Orchestrate requirements-first software delivery with GPT-6 Astra, two independent Codex requirements reviews, executable acceptance checks, and selective Claude second opinions. Use for substantial features, refactors, end-to-end implementation, or requests invoking lake or /lake.
---

# Lake

Coordinate delivery under A1 (Astra-led) or A2 (Sol-led, focused Astra judgments). Astra owns important requirement/AC/design adjudication in both phases. Use `$lake` as the entrypoint; `/lake` in user text is an informal invocation.

## Model and capacity policy

Read [capacity-policy.md](references/capacity-policy.md) and [model-contract.md](references/model-contract.md) before dispatch. Honor the requested A1/A2 phase and record it with the actual root model in `KNOWLEDGE.md`. A1 is the default; quota recommendations never switch the root automatically. The user's configuration is Codex Pro plus Claude Pro: prioritize Codex subscription capacity and conserve Claude for focused second opinions. GPT-6 owns difficult work; routine bounded tasks may use an available smaller Codex model. Gemini/Antigravity remains optional, not a prerequisite.

This skill authorizes fresh Codex subagents for the two independent requirements reviews and for useful, bounded implementation or audit tasks. Respect host restrictions and available slots. Do not create user-visible Codex tasks unless the user requests them. Do not delegate work solely to keep agents busy.

## Repository authority

Read applicable `AGENTS.md`. Preserve user changes and avoid overlapping write paths. User authorization persists across phases; a requirements quality gate does not imply a new permission request for already authorized implementation.

## Lifecycle

Read [lifecycle.md](references/lifecycle.md). Maintain:

`brief → requirements-draft → lake-review → requirements-approved → design → tasks → implementation → verification → audit → done`

1. Establish scope from applicable rules and relevant source evidence. For exploratory work, create `docs/briefs/<slug>.md` with objective, constraints, non-goals, and open questions. Avoid unrelated bulk reading.
2. Draft `docs/requirements/<slug>.md` v0 with stable requirement IDs, scope, constraints, failure behavior, dependencies, security/privacy, migration/rollback, observability, assumptions, and executable acceptance criteria (AC). Ask only about decisions that materially change the work and cannot safely remain unresolved.
3. Use `$lake-review`: fresh GPT-6 round 1, Astra verification and v1 revision, fresh independent GPT-6 round 2, then Astra verification and v2 dispositions (recorded by the operational coordinator in A2). Never proceed with unresolved P0/P1 findings. Claude is an optional targeted cross-model review, not a mandatory pair of calls.
4. After `requirements-approved`, record material design decisions in ADRs, create executable tasks using [task-contract.md](references/task-contract.md), and maintain `KNOWLEDGE.md` as the current-state board. Scale artifacts to the work; baseline global checks before assigning them as AC.
5. In A1 implement directly with Astra when appropriate; in A2 use Sol/Terra for bounded work and invoke Astra for judgment, returned diagnosis, or audit. Dispatch useful independent tasks to Codex workers. Use fresh agents with explicit allowed paths and one task contract each. Keep requirements ownership, shared schemas, integration, and overlapping writes serial. Use CLI alternatives only according to the model contract.
6. Run task and integration AC, preserve raw evidence, and classify returns as `ac-dispute`, `blocked`, or `failed`. Allow at most two correction cycles before Astra adjudicates AC repair, task decomposition, diagnosis, or reasoning escalation. The operational coordinator applies that decision. Do not automatically send failures to Claude.
7. Audit every security/irreversible task, a worker's first repository result, work without mechanical AC, and self-corrected tasks; sample about one ordinary task in five. Use a fresh Astra reviewer for elevated audits; an implementer's self-check does not count as independent review. Invoke `$lake-loop` for recurring quality risks.

Finish when tasks and integration AC pass, required audits are complete, and current state and material decisions are recorded. Report review dispositions, models actually used, validation, and unresolved risks.

## Authorization

Honor existing authorization. Request a decision only for an unapproved destructive/irreversible action, production change, publication, new billing boundary, or material scope expansion. Do all safe preparation first. Never treat a subscription as authorization for extra API charges.

## Provenance

Read [provenance.md](references/provenance.md) when changing or comparing the methodology.
