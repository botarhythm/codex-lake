# Provenance

Codex Lake adapts the methodology in [botarhythm/fable-ocean](https://github.com/botarhythm/fable-ocean) at commit `807445df5054bcf0db8723e9b035a512627e7230` (2026-07-09).

Transferred concepts:

- model routing by ambiguity, detectability, and blast radius;
- one task per handoff file;
- command-plus-expected-result acceptance criteria;
- two same-model correction attempts before escalation;
- `returned` reasons for failure, AC dispute, and blocked scope;
- `KNOWLEDGE.md`, ADR, and task files as durable shared state;
- selective audit with mandatory escalation conditions;
- top coordinator ownership of AC design, returned-task diagnosis, and intent-gap audit.

Codex-specific changes:

- replace `CLAUDE.md` authority with applicable `AGENTS.md` files;
- replace Fable as coordinator with `gpt-5.6-terra` per the user's requested topology;
- add two independent Opus requirements reviews with Terra revision and disposition between them;
- use fresh Claude CLI processes as external-model subagents, with explicit tool boundaries and document handoffs;
- remove Claude session JSONL, cache-pricing, `/model`, F1/F2, and fixed-hub assumptions;
- expose `$lake` for orchestration and `$lake-review` for the two-pass review method; `/lake` and `/lake-review` remain informal aliases rather than custom Codex slash commands.

Upstream did not define the two-pass Opus requirements-review gate; that is a Codex Lake addition.

## 2026-09-07 capacity revision

The original Terra/mandatory-Opus topology above is historical. Active policy now uses GPT-6 Astra as coordinator and primary implementation model, with two fresh Codex requirement reviewers. Codex Pro is the primary capacity pool; Claude Pro is reserved for selective cross-model review. Gemini remains optional. The model contracts and skill entrypoints define current behavior.

## A1/A2 implementation

Ocean F1/F2 (local ocean skill, templates 01/03, ADR 0006) now maps to A1 Astra-led and A2 light-coordinator operation. Preserve three-axis routing, AC design/returned diagnosis/audits, user-declared phases, and raw primary evidence. Do not import Claude cache multipliers, cost estimates, fixed context thresholds, or transcript parsers. Capacity advice does not change the actual root. See capacity-policy.md for current behavior.
