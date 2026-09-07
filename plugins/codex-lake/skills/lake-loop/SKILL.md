---
name: lake-loop
description: Build and operate an evidence-led continuous verification loop with a deterministic probe, append-only case ledger, and concise learnings. Use when Codex must repeatedly explore quality risks such as rendering defects, performance regressions, data quality, reliability boundaries, or output validity; not for a one-off bug reproduction.
---

# Lake Loop

Use `$lake-loop` to make a recurring quality question measurable and cumulative. It extends Lake verification after implementation; it does not replace requirement acceptance checks or `$lake-review`.

## Capacity policy

Follow the shared [A1/A2 capacity policy](../lake/references/capacity-policy.md). In A1 use Astra/Codex for probe design and boundary diagnosis. In A2 let the light coordinator organize cases and local probe results, then invoke Astra only for unresolved judgments or required audits. Run deterministic probes locally without spending model calls per passing case; batch summaries and escalate only measured failures. Use bounded fresh Codex subagents for independent exploration when useful and permitted by the host. Claude Pro is reserved for a focused second opinion on persistent uncertainty, never a per-case reviewer. Follow the Lake model contract when using external models; this loop does not require Claude or Gemini. Honor existing authorization and do not enable extra billing on quota exhaustion.

## Establish the three durable artifacts

Create these artifacts in the target repository, using the project's conventions and only after reading applicable `AGENTS.md`:

| Artifact | Purpose |
|---|---|
| `scripts/<domain>_probe.*` | Deterministic probe: identical inputs produce identical measurements and verdicts. |
| `docs/<domain>/cases.jsonl` | One case per line: coverage, measurements, verdict, label, and artifact reference. |
| `docs/<domain>/LEARNINGS.md` | Human-readable symptom, cause, boundary, remedy, and next exploration target. |

Do not use subjective reports such as “looks wrong” as evidence. Convert the observation into a measurable predicate or record it as an unresolved hypothesis.

## Run the loop

1. Read `LEARNINGS.md` and ledger statistics first. Re-run known bad cases before exploring if code changed.
2. Validate the probe against at least one known-good and one known-bad case. Record the threshold evidence; do not explore with an untrusted probe.
3. Select cases in this order: neighbors of bad boundaries, uncovered cells, then the same condition on a different subject.
4. Parallelize only disjoint exploration cells. Require each worker to return failing cases with numeric evidence; summarize passing cases as counts.
5. Minimize each failure one axis at a time. Record the fixed values, variable, last-good value, and first-bad value.
6. Investigate each minimized boundary from more than one code perspective. Require a hypothesis, exact evidence location, fit to the measurement, and a falsification test.
7. Confirm each candidate failure once, label it in the ledger, calibrate the probe against labeled cases, and update `LEARNINGS.md`. Open implementation work separately; the loop's output is reproducible evidence, not an unreviewed fix.

## Ledger contract

Use JSONL. Include the code revision so results from different implementations are never conflated.

```json
{"ts":"...","code_rev":"...","subject":"...","params":{},"verdict":"OK|WARN|BAD|ERROR","metrics":{},"reasons":[],"artifact":"...","label":"auto|ok|bad","note":""}
```

Provide commands or scripts for `stats`, `next`, `calibrate`, `label`, and `regress`. Prefer adding a discriminating metric over merely moving a threshold when good and bad labeled cases overlap.

## Completion and safety

Report coverage, labeled false positives and false negatives, remaining untested boundaries, and the next proposed exploration cell. Commit the probe, ledger, and learnings when project policy allows; do not commit large generated artifacts or sensitive data. Changes to production systems, public output, billing, destructive operations, or the probe's acceptance threshold require the normal Lake approval gate.
