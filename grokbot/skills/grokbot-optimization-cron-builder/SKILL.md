---
name: grokbot-optimization-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Iterative optimization by benchmark, design research, open self-grill, NGP-Boost zoo, weighted rubric or deferred blind review. 性能优化、架构、自检、加权评分、盲审。
---

# Optimization (grokbot)

## Grokbot Gate

Grokbot build of `optimization-cron-builder`, b3ehive 3.3.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-optimization-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `optimization-cron-builder` instead.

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

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Decide mode first; log ambiguity. Freeze oracle/protocol and round cap. Read the chosen sections:

- `measured` benchmark → `references/measured-mode.md`. Serial ABBA/BAAB, interval clears minimum effect. Lanes only for one independent comparison.
- `design` philosophy → `references/design-mode.md`. One `Docs/Stage_*_AR_Blueprint.md`, ≤100 items, keep/rebuild by layer; one research doc each, no product edits.
- `open` 1 → `references/open-and-blind-mode.md` §1. Clean round_0 → self-grill → minor append → isolated fix → verify. `open_rounds.tsv`.
- `ngp-boost` 1.X → open §1 + `references/ngp-boost-mode.md`. Disjoint scouts, 3 good / 1 bad / 1 weird. Zoo ≤Z; full fresh final.
- `rubric` 2 → `references/rubric-mode.md`. Master pins `--expected-sha`. Grade all; missing evidence → poor; poor veto blocks. Log even on revert.
- `blind-review` 3 → both sections of `references/open-and-blind-mode.md`. Seal snapshots including baseline. No reviewers until open ends; anonymize, discard self-votes, rerun winner.

Helpers: `scripts/optimization_modes.py --help`. Cron/runners: `references/substrate-cron.md`. History: `references/lessons.md`.
