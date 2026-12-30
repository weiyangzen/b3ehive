---
name: compete-cron-builder
description: Runs bounded proposal competitions with oracle or independent review. One-round parallel selection, repairs, synthesis or union of findings. 方案竞争、择优、修复、覆盖审计。
---

# Compete

First `references/core.md` (core v2) + `references/loop.md` (loop v2). One `lanes` comparison, not serial optimization. Freeze question, oracle and lease. Log type, count, selection and routes. Diversify mechanisms and available families. Separate candidate directories/receipts. Drop stage failures; none left → fail.

- `coverage|audit`: union all valid `FINDING: <location> | <claim> | <reproduction> | <severity>`. Require repro; dedupe location+claim. Sort audits by severity.
- Starting proposals→picks: `precision` ≤4→1, `repair` ≤4→1+fallback, `blueprint` ≤5→2–3 then synthesize, `execution_choice` ≤3→1.
- Rank: all runs pass, worst `SCORE:` (`--oracle-runs`, fresh seeds; `lean:*` via verify-lean oracle + leanchecker/standard axioms) → blind read-only non-author review without scores, prefer another family → round-two non-self votes → stable ID. `REGRESSED:` fails; `OBSERVED_ONLY` never ranks. `SUSPECT:` log only; require two channels plus independent confirmation of access AND use. Hide analyst output, holdout and peer scores.
- Prompt/policy/validator: shadow on frozen gold; recommend only under quality, token and latency limits. Master applies.

Run `scripts/compete_cron_builder.py --help` for flags; `--runner mock` dry. Templates: `{candidate_id}`, `{stage}`, `{prompt_file}`, `{output_file}`, `{candidate_dir}`, `{result_file}`, `{competition_id}`, `{question_type}`, `{run_index}`; oracle `B3_ORACLE_RUN`, `B3_ORACLE_SEED`.
Hand off `[_]` picks, rejects, repairs, checks, `decisions.log`, `selection_evidence.json` or `findings.json`. Execution opens `[ ]` children from accepted findings. Nested loop: `--handoff-mode looper_attempt --parent-lease-ref`.
Legacy layout: `references/three-way-layout.md`. Runners: `references/substrate-cron.md`. Harbor: `references/harbor.md` (default on; ask local/cf/ssh/off per task). Exact early-stop screen: `b3ehive optimize rsi-screen`. History: `references/lessons.md`.
