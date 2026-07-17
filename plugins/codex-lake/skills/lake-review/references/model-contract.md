# Model and CLI contract

## Non-negotiable topology

| Role | Required model | Invocation | Access |
|---|---|---|---|
| Coordinator | `gpt-5.6-terra` | Current Codex root thread | Parent permissions |
| Reviewer | Opus 4.8 | Fresh `claude -p` process | Read-only tools |
| Judgment-heavy worker | Opus 4.8 | Fresh `claude -p` process | Edit and shell tools |
| Mechanically closed worker | Sonnet 5 | Fresh `claude -p` process | Edit and shell tools |

Never configure Opus or Sonnet as a Codex `model_provider` for Lake. All external-provider calls must cross the Claude CLI boundary.

## CLI model IDs

Claude CLI accepts aliases such as `opus` and `sonnet`, or full provider model IDs. Aliases mean “latest” and do not by themselves prove an exact numbered model. Use the full IDs configured by the user when exact Opus 4.8 and Sonnet 5 pinning is required. Do not invent IDs.

Keep model IDs outside source control when they reveal private gateway naming. Pass them as `-Model` arguments or load them from local environment/configuration. Never store credentials in Lake artifacts.

## Preflight

Before phase 1:

1. Confirm the Codex root model is `gpt-5.6-terra`.
2. Run `claude --version` without making a model call.
3. Resolve the user-configured Opus 4.8 and Sonnet 5 CLI arguments.
4. Confirm whether CLI use consumes metered API credit or subscription quota; obtain approval when billing is consequential.
5. Confirm no implementation worker paths overlap.

Do not make a paid no-op call merely to inspect model identity. On the first real call, retain the JSON envelope and verify model/usage metadata when the CLI returns it. If the returned model conflicts with the required model, stop as `blocked(model-contract)`.

## Controlled invocation

Use `scripts/invoke-lake-agent.ps1` from the `lake-review` skill root:

```powershell
./scripts/invoke-lake-agent.ps1 `
  -Mode review `
  -Model <exact-opus-4.8-cli-id> `
  -ProjectRoot C:\path\to\repo `
  -PromptFile C:\path\to\repo\tasks\runs\feature-opus-r1.prompt.md `
  -OutputFile C:\path\to\repo\tasks\runs\feature-opus-r1.json
```

For implementation, use `-Mode implement` with the exact Opus or Sonnet model ID and a prompt that points to one absolute task file. The wrapper uses print mode, JSON output, a new non-persistent session, and mode-specific tools. It never uses `--resume`, `--continue`, or permission bypass.

Use `-DryRun` to inspect the command without calling the external model.

## Isolation and handoff

- Create a new prompt file and CLI process per review round and task.
- In review mode, allow only `Read`, `Glob`, and `Grep`.
- In implementation mode, permit normal edit and shell tools but preserve the parent's approval boundary; do not bypass permissions.
- Put canonical instructions in the prompt/task file, not shell arguments.
- Keep raw CLI JSON under `tasks/runs/`; save the distilled canonical review under `docs/reviews/`.
- For round 2, omit round-1 paths and explicitly forbid reading round-1 reports.

## Invocation compatibility

Official Codex skill invocation is `$lake-review` or selection through `/skills`. Current Codex custom prompts appear under `/prompts:<name>` and do not create a direct `/lake-review` command. Treat a literal `/lake-review` typed by the user as an informal Lake Review request when the skill is available.
