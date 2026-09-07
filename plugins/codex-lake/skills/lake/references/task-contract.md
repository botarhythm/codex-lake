# Executable task contract

Create one file per task at `tasks/T-YYYYMMDD-nn_<slug>.md`. Pass its absolute path to exactly one worker.

```markdown
# T-YYYYMMDD-nn <task>

- status: ready
- issuer: <actual operational coordinator>
- adjudicator: gpt-6-astra
- phase: A1 | A2
- effort: medium | high | xhigh
- routing-reason: <ambiguity / detectability / impact>
- astra-return-condition: <two corrections / AC dispute / scope decision>
- routing-evidence: tasks/runs/<task>-routing.json
- executor: codex-gpt-6-astra | codex-<available-model> | authorized-cli-exception
- project: <absolute repository root>
- requirements: FR-..., NFR-...
- created: YYYY-MM-DD
- attempts: 0

## Goal
## Minimal context
## Scope
### Allowed paths
### Forbidden paths and non-goals
## Constraints
## Acceptance criteria
- [ ] AC-1: `<command>` → <expected output or exit 0>
- [ ] AC-2: `<command>` → <expected result>
- [ ] AC-3: <specific manual procedure> → <observable pass condition>
## Self-verification
1. Run AC in order.
2. On failure, fix and increment attempts; stop after two attempts.
3. Never edit AC. Return `ac-dispute` if it is invalid.
## Definition of done

---
## Execution report
- result: done | returned
- reason: failed | ac-dispute | blocked | none
- AC results: AC-1 ...
- changed files: ...
- raw verification output: ...
- self-corrections: ...
- deviations and discoveries: ...
- failure evidence: phenomenon / attempts / hypothesis
```

## Routing

Follow [capacity-policy.md](capacity-policy.md). A1 permits direct Astra implementation; A2 defaults to Sol/Terra for mechanically closed tasks. In either phase a smaller Codex model is suitable only when AC fully specifies the result, failure is detectable, impact is bounded, and no architecture/product decision remains. Claude and Gemini are exceptions governed by `model-contract.md`. Irreversible work needs existing user authority and an independent audit.

## Baseline discipline

Run repository-wide AC before dispatch. If it already fails, record the exact baseline and use a no-new-failures comparison, narrow the command to task paths, or create a prerequisite repair task. Never demand both “do not touch unrelated files” and “make the pre-existing global failure green.”

## Two-failure rule

`attempts` counts self-correction cycles, not command reruns. After two failed cycles, return raw evidence. Astra then adjudicates and the operational coordinator records/applies one of: repair AC, split task, escalate a smaller Codex model to GPT-6 or raise supported reasoning effort, revise approved requirements through a recorded amendment, or request user authority.

## Hardware and environment-dependent work

Desktop tests do not prove real-device behavior. Add a user-run or environment-run acceptance procedure, change one variable at a time, observe before hypothesizing, and record differences between deployed state and repository state.
