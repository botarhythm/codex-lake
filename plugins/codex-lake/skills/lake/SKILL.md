---
name: lake
description: Orchestrate requirements-first software delivery with Codex GPT-5.6 Terra as coordinator, the lake-review two-pass Opus requirements method, and CLI-routed Opus 4.8 or Sonnet 5 implementation with executable acceptance checks. Use for new features, substantial refactors, end-to-end implementation, multi-model delivery, or requests invoking lake, /lake, Lake orchestration, or requirements-to-implementation workflows.
---

# Lake

Own requirements, decisions, routing, integration, and final audit in the Terra root thread. Treat `$lake` as the formal Codex entrypoint. Treat a user writing `/lake` as an informal request for this skill; do not claim Codex supports arbitrary top-level slash commands.

## Enforce the topology

- Run the root coordinator on `gpt-5.6-terra`.
- Invoke Opus 4.8 and Sonnet 5 only through `claude` CLI using `scripts/invoke-lake-agent.ps1`.
- Use `$lake-review` for the mandatory two-round requirements review method.
- Never silently substitute models, skip a review round, or begin implementation before approval.

Read [model-contract.md](references/model-contract.md) before the first external call. Verify the Terra root, `claude --version`, exact configured CLI model IDs, billing boundary, and worker path isolation.

## Respect repository authority

Read applicable `AGENTS.md` files first. They own technical, security, deployment, and placement rules. Lake owns orchestration and artifacts. Preserve user changes; never stash, reset, discard, or overwrite unrelated work. Do not parallelize writes to overlapping paths.

## Run the lifecycle

Read [lifecycle.md](references/lifecycle.md). Maintain:

`brief → requirements-draft → lake-review → requirements-approved → design → tasks → implementation → verification → audit → done`

### 1. Establish state

Read only applicable `AGENTS.md`, `KNOWLEDGE.md` when present, and the assigned requirement, review, ADR, or task. Do not bulk-read unrelated tasks or ADRs.

### 2. Draft requirements

As Terra, create `docs/requirements/<slug>.md` version 0 with stable requirement IDs, scope, non-goals, constraints, dependencies, failure behavior, security/privacy, migration/rollback, observability, assumptions, unresolved questions, and requirement-level acceptance criteria.

Represent safe uncertainty explicitly. Ask the user only when a missing decision materially changes scope and cannot safely remain unresolved.

### 3. Invoke Lake Review

Use `$lake-review` on the canonical requirements file. Lake Review must perform:

1. Fresh Opus review round 1.
2. Terra verification and requirements revision.
3. A new independent Opus review round 2 that does not read round 1.
4. Terra verification, dispositions, revision, and approval decision.

Do not design or implement while Lake Review reports an unresolved P0/P1 finding. Terra remains specification owner.

### 4. Design and decompose

After status becomes `requirements-approved`, create or update:

- `docs/adr/NNNN-<slug>.md` for material decisions;
- a compact architecture/data-flow description when interactions need it;
- `tasks/T-YYYYMMDD-nn_<slug>.md`, one executable contract per worker;
- `KNOWLEDGE.md` as the sole current-state board.

Use [task-contract.md](references/task-contract.md). Baseline global checks before using them as AC. If the baseline is red, use a baseline-diff AC or create a prerequisite task.

### 5. Route implementation

- Use Sonnet 5 CLI when AC fully specifies the result, failure is mechanically detectable, and the blast radius stays inside listed paths.
- Use Opus 4.8 CLI when cross-file reasoning, architecture fit, or small specification gaps remain.
- Keep Terra on AC design, returned-task diagnosis, irreversible-action gates, integration, and audits.

Create a prompt file under `tasks/runs/`, point it to one absolute task file, and invoke `scripts/invoke-lake-agent.ps1 -Mode implement -Model <exact-id>`. Use a new non-persistent CLI process per task. Parallelize only independent paths and wait for all workers before integration.

### 6. Verify and escalate

Workers must run AC in order, append raw results, and never rewrite AC.

- All pass: `done`.
- Invalid AC: `returned(ac-dispute)`.
- Out-of-scope need: `returned(blocked)`.
- Failure after attempts: `returned(failed)` with raw output, attempts, and hypothesis.

Allow at most two same-model correction attempts. Terra then repairs AC, splits the task, escalates Sonnet to Opus, records a requirements amendment, or requests user authority.

### 7. Audit and finish

Audit about one ordinary task in five. Audit every irreversible/security task, a worker's first repository result, a task without mechanical AC, and any task with self-correction. Look for intent gaps that pass written AC but violate approved requirements.

Finish only when all tasks and integration AC pass, mandatory audits are complete, `KNOWLEDGE.md` states current truth, and material decisions are in ADRs. Summarize Lake Review results, dispositions, routing, verification evidence, remaining risks, and user-only checks.

## Require approval

Stop before destructive or irreversible actions, production changes, deployments, publication, billing outside the accepted boundary, broad permission changes, or scope expansion beyond approved requirements.

## Preserve provenance

Read [provenance.md](references/provenance.md) only when changing the methodology or comparing it with upstream `fable-ocean`.
