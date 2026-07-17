---
name: lake-review
description: Review a requirements definition through two independent Opus 4.8 CLI rounds with Codex GPT-5.6 Terra verification, revision, finding dispositions, and an approval gate. Use when requests invoke lake-review, /lake-review, two-pass Opus review, requirements hardening, specification gap analysis, or when the lake orchestration reaches its mandatory requirements-review phase.
---

# Lake Review

Harden one canonical requirements document through exactly two independent Opus reviews. Treat `$lake-review` as the formal Codex entrypoint and `/lake-review` as an informal request for this skill.

## Keep ownership clear

- Keep `gpt-5.6-terra` as specification owner and final arbiter.
- Invoke Opus 4.8 only through `claude` CLI using `scripts/invoke-lake-agent.ps1 -Mode review`.
- Keep reviewers read-only. They report findings; they never rewrite canonical requirements or implement code.
- Never resume or reuse the round-1 CLI session for round 2.
- Do not approve requirements with unresolved P0/P1 findings.

Read [model-contract.md](references/model-contract.md) before calling the CLI and [review-contract.md](references/review-contract.md) before preparing either prompt.

## Select the canonical input

Use the requirements file explicitly supplied by the user or Lake. If several candidates exist and none is authoritative, ask which one is canonical. Read applicable `AGENTS.md` plus only the source evidence necessary to test requirement claims.

Require stable requirement IDs. If absent, add IDs as a Terra-owned preparatory revision before round 1 and record the change.

## Round 1: completeness and feasibility

1. Create `tasks/runs/<slug>-opus-r1.prompt.md` containing only:
   - the absolute requirements path;
   - applicable `AGENTS.md` paths;
   - necessary evidence paths;
   - the round-1 rubric from `review-contract.md`;
   - a prohibition on edits and implementation.
2. Invoke a fresh CLI process:

```powershell
./scripts/invoke-lake-agent.ps1 `
  -Mode review `
  -Model <exact-opus-4.8-cli-id> `
  -ProjectRoot <absolute-root> `
  -PromptFile <absolute-r1-prompt> `
  -OutputFile <absolute-r1-json>
```

3. Preserve the raw JSON under `tasks/runs/`.
4. Save the reviewer result unchanged as `docs/reviews/<slug>-opus-r1.md`.
5. Require severity, evidence, affected IDs, failure scenario, proposed resolution, and proposed test for every finding.

## Terra revision 1

Verify each finding against source and constraints. Append a disposition table marking `accepted`, `modified`, or `rejected` with reason/evidence. Revise the canonical requirements to version 1. Do not accept plausible but unsupported findings.

P0/P1 rejection requires concrete evidence. A product decision that changes scope requires user authority.

## Round 2: independent adversarial review

1. Create a new prompt and new non-persistent Opus CLI process.
2. Provide requirements version 1, applicable rules, evidence paths, and the round-2 rubric only.
3. Explicitly prohibit reading `docs/reviews/<slug>-opus-r1.md` or any round-1 raw output.
4. Do not paste round-1 findings or dispositions into the prompt.
5. Save raw JSON and the unchanged report separately as round 2 artifacts.

Round 2 must test adversarial scenarios, requirement interactions, concurrency/retries, partial failure/recovery, compatibility, operational ownership, and whether superficially passing tests can miss user intent.

## Terra revision 2 and gate

Verify and disposition every round-2 finding. Revise the requirements to version 2. Set status to `requirements-approved` only when:

- both immutable review reports exist;
- both Terra disposition tables are complete;
- all P0/P1 findings are resolved or explicitly decided by the user;
- requirement-level AC remain executable and traceable;
- unresolved P2/P3 risks are recorded.

Otherwise return `review-blocked` with the exact findings and required decision. Do not proceed to design or implementation.

## Return the method result

Report canonical requirement path/version/status, both review artifact paths, counts and dispositions by severity, unresolved risks, user decisions, and whether Lake may enter design.
