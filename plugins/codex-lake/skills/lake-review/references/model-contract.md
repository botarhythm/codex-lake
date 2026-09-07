# Model and capacity contract

Read [A1/A2 capacity policy](../../lake/references/capacity-policy.md) for phase state, thresholds, transition, packets, and offline helpers.

## User configuration

Policy updated 2026-09-07 for Codex Pro and Claude Pro (previously Claude Max). These are user-supplied plan choices, not a guarantee of current quota. Do not hard-code plan message counts, reset intervals, unlimited access, or API credits.

| Role | Default | Reasoning / use |
|---|---|---|
| A1 coordinator / architecture | `gpt-6-astra` | high for judgments; medium for routine implementation |
| A2 operational coordinator | `gpt-5.6-sol` or explicitly selected available Terra | medium; invoke Astra for important judgments |
| Difficult judgments in either phase | `gpt-6-astra` | high; xhigh for unresolved difficult reasoning |
| Requirements reviewers and elevated auditors | Fresh `gpt-6-astra` agents | high; independent context for every round |
| Routine implementation / bounded exploration | GPT-6 medium, or available `gpt-5.6-sol` / `gpt-5.6-terra` | medium; smaller model only when AC makes failure detectable |
| Very small mechanically checkable task | Available `gpt-5.6-luna` | medium; optional, not a required extra handoff |
| Cross-model second opinion | Claude CLI `opus` | high, focused review only by default |
| Claude-specific implementation | Claude CLI `sonnet` or user-selected exact ID | only when explicitly requested or repository tooling requires it |
| Optional overflow / suitable existing workflow | Configured Gemini through `agy` | only with known available capacity and bounded AC |

The GPT-6 identifier is `gpt-6-astra`; confirm availability from the host's model list. Skill text does not switch the running root model. In A1 the expected root is Astra; in A2 it is Sol or explicitly selected Terra. If the actual root differs from the requested phase, checkpoint and record `transition-pending` using the capacity policy; do not claim the model changed. Do not silently replace an explicitly requested model. Only use reasoning levels supported by the host; `max`/`ultra` are not routine defaults.

## Codex delegation

Use native subagents when available. For a fresh reviewer use `fork_turns="none"`, `model="gpt-6-astra"`, and `reasoning_effort="high"`, with a self-contained prompt giving exact paths, scope, rubric, and read-only constraints. Never inherit the coordinator conversation or reuse round 1 for round 2. Provide the current requirements body without prior review findings, dispositions, or review history; preserve the full canonical document separately. Avoid embedding previous findings in shared instructions visible to the new reviewer.

Assign independent implementation tasks only when useful local work can proceed alongside them. Wait for results before integration. Record actual model and agent ID plus unchanged report; do not invent CLI JSON for native agents. Keep reports and coordinator dispositions separate. Fresh-context independence is not cross-model diversity.

If native delegation is unavailable, a fresh Codex CLI process may be used only after checking its local help, model availability, subscription authentication, and read-only permissions for review. Never use resume/continue or permission bypass. If no isolated review path is available, report `review-blocked`; do not label coordinator self-review independent.

## Claude Pro conservation

Default external Claude calls: zero. Use at most one focused Opus second opinion per requirement set when a security, irreversible migration, architecture disagreement, or persistent reasoning uncertainty makes a different model useful. State the reason and send only the relevant requirements and primary evidence paths. Keep both standard Codex review rounds. Additional Claude calls require explicit user direction or a new documented need within known subscription capacity; never run blanket parallel Claude sweeps.

Before invoking Claude, check CLI version/help, selected model or alias, and whether authentication uses the intended subscription. `opus` / `sonnet` are floating aliases, not proof of a numbered model. Retain actual model metadata when returned. Do not use a paid no-op to inspect identity.

Use the calling skill's `scripts/invoke-lake-agent.ps1` with `-Mode review -Model opus -Effort high -MaxTurns 12`, absolute project/prompt/output paths, and optionally `-DryRun` first. Review tools are Read/Glob/Grep only. The wrapper uses a fresh non-persistent session; it must not resume sessions or bypass permissions. MaxTurns is a work bound, not a subscription quota guarantee. MaxBudgetUsd is not a reliable subscription-capacity meter.

For an authorized Claude implementation exception, use `-Mode implement` with one task contract and bounded turns. External Claude calls cross the Claude CLI boundary, not a custom Codex provider. Gemini calls use the Lake `scripts/invoke-lake-antigravity.ps1` wrapper, a configured model ID, and its project isolation; check `agy --version` >= 1.1.13 and `/quota` only when relevant.

## Limits and billing

Use available Codex usage tools when planning unusually large parallel work or when a limit is reported; do not query quota on every task. If Claude quota is exhausted, stop Claude retries and continue eligible work in Codex. If Codex is constrained, reduce parallelism, checkpoint, or use an already authorized available route; do not dump bulk work into Claude Pro. An optional Claude review may be omitted with its risk documented; an explicitly required Claude review remains blocked until available or changed by the user.

Never automatically enable extra usage, purchase credits, consume reset credits, change authentication, or fall back to metered API billing. Obtain authorization for a new billing boundary, not repeatedly for ordinary work already covered. Never log secrets in review artifacts.
