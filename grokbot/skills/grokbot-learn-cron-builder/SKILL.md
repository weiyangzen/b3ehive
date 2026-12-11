---
name: grokbot-learn-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Learn a frozen source set at what/how/why depth, transform code, translate documents or pin a canon. 学习代码库、动机、迁移、翻译、规范子集、经验。
---

# Learn (grokbot)

## Grokbot Gate

Grokbot build of `learn-cron-builder`, b3ehive 3.3.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-learn-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `learn-cron-builder` instead.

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

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Before claims lock scope, explicit or fuzzy subset and `Docs/learn/source_manifest.tsv` per `references/coverage-contract.md`. No credit without a row. Freeze target contract. Log `learn_depth` (default what; optional glob `depth_map`) and route in `route_decision.md` per `references/depth.md` and `references/route-policy.md`. Why requires high reasoning and independent review; unsupported V → I or reject.

- `understand`: mirror `files/<source_path>_learn.md` per file. Folder notes = subfolders + 1 mandatory root note. If even one file note is missing, leave its row `[ ]` and refuse cleanup. Neither a group summary nor a passing folder index replaces it. Empirical shards: `source_files * min_loc_per_learn_file <= est_loc <= budget`.
- `transform`: preserve source, trace mappings. `translate`: preserve structure, glossary and meaning. Both use mirrored rationale. Read `references/transform-contract.md` by mode for these three; include runtime/repair as needed.
- `canon`: `references/canon.md`. Pin MCP snapshots, licenses, shared contracts and `lean-toolchain` when applicable. Search `scripts/find_lesson.py` before acting; validate before adding, activate by recall. Record applied and helpful separately.

Keep `learn_checklist.md`, `todos_YYYYMMDD.md`, `file_learn_index.tsv`, `folder_learn_index.tsv`. Cleanup only after all `[x]`, exact coverage, indexes, mode checks and `scripts/check_depth.py --depth <level> [--map depth_map.tsv] <dir>` pass. Cron: `references/substrate-cron.md`. History: `references/lessons.md`.
