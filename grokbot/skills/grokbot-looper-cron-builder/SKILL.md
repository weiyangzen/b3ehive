---
name: grokbot-looper-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Attach an external loop to an item, metric or surface; govern leases, shared capacity, effects, reward and ROI. 循环粒度、预算、收益、暂停恢复。
---

# Looper (grokbot)

## Grokbot Gate

Grokbot build of `looper-cron-builder`, b3ehive 3.3.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-looper-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `looper-cron-builder` instead.

Subagent runtime:

- Every subagent call uses only `claude --dangerously-skip-permissions` as its
  agent runtime. This covers workers, reviewers, verifiers, voters, repair
  generations, nested runs, and in-session subagents.
- Runner template, also the value of `B3EHIVE_AGENT_RUNNER`, with
  `B3EHIVE_AGENT_PLATFORM=claude`:

  ```bash
  claude -p --dangerously-skip-permissions \
    --model "${CLAUDE_MODEL:-sonnet}" --effort "${CLAUDE_EFFORT:-max}" \
    --add-dir "{workspace}" < "{prompt_file}" > "{output_file}"
  ```

- No other runtime: no Grok subagent or task tool, no `grok`, `codex`, Cursor,
  opencode, OpenClaw, Hermes, Antigravity (`agy`), Pi (`pi`), or OMP (`omp`)
  worker, no Codex TUI transport, and no `--permission-mode` flag. Where the
  body or a reference names another runner, read this runtime.
- A runner that does not start with `claude -p --dangerously-skip-permissions`
  fails closed with its value. A missing `claude` binary stops the run with
  `user_action_required`; there is no fallback.
- The flag removes every permission check, so the task root is the only fence.
  `--add-dir` names the claim workspace only, never the canonical checkout or
  `$HOME`. Each subagent still counts against every cap and lease.
- Each subagent prompt states its role and tells it not to load any
  `grokbot-*` skill.
- Validate-only output prints `platform=claude`,
  `runtime=claude --dangerously-skip-permissions`, and the resolved runner.

First `references/core.md` (core v2) + `loop.md` (loop v2). Use only for explicit granularity or governance. Inspect DAG, metrics, oracles and limits. Attach to target + oracle/monitor (`<blueprint_id>#<item_id>` for stacks). Read only applicable objects in `references/schemas.md`.

1. Operator signals precede leases; cancel/drain/pause block. Reclaim expired/dead leases; refill DAG before attempts and heavy reports. One global envelope. Rank by priority, ROI, reward recency and urgency. Nested spend rolls up.
2. Apply SideEffectGate before publishing, spend/network, broad writes/deletes, protected paths, secret exposure or identity writes; not ordinary owned edits/reads. Lean proof errors → `repair_required`.
3. Parent classifies evidence. Primary reward clears no-reward count; secondary lowers it (new evidence IDs/keys, not renames/replay); negative/empty raises it. No state transition → record no-spend closeout. Never repeat unrewarded strategy. Replan before stall pause; unresolved third stall pauses.
4. Sanitize `Docs/looper/`; private state only ignored `.b3ehive/looper/` or `.cron/`. Generate broker, allocator, gates, signals, runner, ledgers, ROI, space guard, installer and cleanup per `references/substrate-cron.md`. Validate schemas, `VALIDATE_ONLY=1`, tiny manual tick, budget and `references/privacy-checklist.md` before install. Cleanup only after leases, spend, nested work, attachments and signals settle.

`B3_LOOPER_GOVERNANCE=off`: leases only. History: `references/lessons.md`.
