---
name: grokbot-compete-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Runs bounded proposal competitions with oracle or independent review. One-round parallel selection, repairs, synthesis or union of findings. 方案竞争、择优、修复、覆盖审计。
---

# Compete (grokbot)

## Grokbot Gate

Grokbot build of `compete-cron-builder`, b3ehive 3.3.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-compete-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `compete-cron-builder` instead.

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

First `references/core.md` (core v2) + `references/loop.md` (loop v2). One `lanes` comparison, not serial optimization. Freeze question, oracle and lease. Log type, count, selection and routes. Diversify mechanisms and available families. Separate candidate directories/receipts. Drop stage failures; none left → fail.

- `coverage|audit`: union all valid `FINDING: <location> | <claim> | <reproduction> | <severity>`. Require repro; dedupe location+claim. Sort audits by severity.
- Starting proposals→picks: `precision` ≤4→1, `repair` ≤4→1+fallback, `blueprint` ≤5→2–3 then synthesize, `execution_choice` ≤3→1.
- Rank: all runs pass, worst `SCORE:` (`--oracle-runs`, fresh seeds; `lean:*` via verify-lean oracle + leanchecker/standard axioms) → blind read-only non-author review without scores, prefer another family → round-two non-self votes → stable ID. `REGRESSED:` fails; `OBSERVED_ONLY` never ranks. `SUSPECT:` log only; require two channels plus independent confirmation of access AND use. Hide analyst output, holdout and peer scores.
- Prompt/policy/validator: shadow on frozen gold; recommend only under quality, token and latency limits. Master applies.

Run `scripts/compete_cron_builder.py --help` for flags; `--runner mock` dry. Templates: `{candidate_id}`, `{stage}`, `{prompt_file}`, `{output_file}`, `{candidate_dir}`, `{result_file}`, `{competition_id}`, `{question_type}`, `{run_index}`; oracle `B3_ORACLE_RUN`, `B3_ORACLE_SEED`.
Hand off `[_]` picks, rejects, repairs, checks, `decisions.log`, `selection_evidence.json` or `findings.json`. Execution opens `[ ]` children from accepted findings. Nested loop: `--handoff-mode looper_attempt --parent-lease-ref`.
Legacy layout: `references/three-way-layout.md`. Runners: `references/substrate-cron.md`. History: `references/lessons.md`.
