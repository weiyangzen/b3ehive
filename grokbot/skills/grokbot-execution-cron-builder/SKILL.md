---
name: grokbot-execution-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Execute a blueprint DAG or multi-layer stack with isolated workers, oracle gates, Lean 4, master integration and cleanup. 蓝图执行、常驻池、反笛卡尔拆解、并行验收。
---

# Execution (grokbot)

## Grokbot Gate

Grokbot build of `execution-cron-builder`, b3ehive 3.3.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-execution-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `execution-cron-builder` instead.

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

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Controller protocol, not CLI. Default `single`; weak oracle or stalls → review/relay. Use `references/execution-pattern.md` by phase and `references/gate-rules.md` for generated validation.

1. §1–2: preserve dirty state; freeze local versioned spec + digest, block consequential unknowns. Validate explicit DAG. Each ID: `depends_on`, `owned_paths`, `oracle`, tier, budget, canon. Refresh read-only same-name Gantt every tick.
2. Prefer flat. Empirical `est_loc` + `estimate_basis`, stacks or Lean → `references/stack-and-factoring.md` before claims. `other#ID` blocks acceptance, not work. Single platform writer. Run `scripts/validate_blueprint_stack.py` stack/boundaries/export-ir; where justified `scripts/verify_lean.py` stack/`lean:*`.
3. §3–6: check pinned revision at each admission. Recheck card/paths/inodes at harvest. Fingerprint committed, staged, unstaged and untracked. Harvest before prune. Atomic lease per request, ≤1 outstanding/execution. Nested defaults off; authorized children count against all caps. `persistent_pool`: verify exact identity and death before replacing. Restore the target with one fresh `/goal` per vacancy. Never overlap generations or exceed the cap, even briefly. Storm/unauthorized continuation → breaker until audited reset.
4. §7–10: unlock before launch/slow work. Pure rules, one executor. Journal intent; retry only proved-absent transient effects with capped backoff. Keep session unless schema/history lost. No policy/budget/schema retries.
5. Refuse checkbox/oracle edits at harvest. Require master evidence commit in CI. Rerun integrated full tier, refresh all surfaces. Repair in fresh non-overlapping generation, switch family if possible. Three failures → block and replan/compete. Cleanup needs all `[x]`, passing gates and empty queues; `persistent_pool` also needs frozen/operator stop.

Choose in-session, cron+tmux or flow.
Workers run under the grokbot runtime in the gate above and follow
`references/substrate-cron.md`.

- `references/lessons.md`: history
