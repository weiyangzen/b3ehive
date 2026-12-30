---
name: b3e-math-macro
description: Bundled Lean 4 formal-math campaign orchestrator compatible with b3ehive core v2 and loop v2. Runs cross-board T1-T7 clustering, CatCore compression, unified M-slot DAG scheduling, continuous escalation, lemma distillation, and master S+ audit. 多榜数学形式化编排、统一槽池与DAG调度。
---

# `b3e-math-macro` — Multi-Leaderboard & Large-Repo Formal-Math Orchestrator

Bundled formal-math companion skill fully compatible with `b3ehive` (`references/core.md` **core v2**, `references/loop.md` **loop v2**, `references/substrate-cron.md`). Combines `execution` DAG scheduling, `looper` unified lease governance, and `learn` canon distillation for $N$-leaderboard or Mathlib-scale Lean 4 campaigns; delegate individual `D3`/`D4` theorems (`1,000–150,000+` LOC) to `b3e-math-micro`.

## Iron Law

Never schedule a multi-leaderboard campaign board-by-board or grade difficulty by benchmark name. Before dispatching wave 1, cluster every open theorem across all $N$ boards by **mathematical direction (`T1–T7`) × `CatCore` morphism-equivalence × lemma foundation degree × empirical tractability (`D0–D4`)**, and dispatch from **one unified concurrency cap `M`** with anti-starvation board floors.

## Workflow (Phases 0–3)

1. **Phase 0 — Corpus Isolation, Answer-Free Hygiene & Toolchain Warmup** (`references/corpus-and-ecosystem.md`):
   - Freeze unmodified upstream checkouts under `sources/` and isolate exact per-board submission contracts under `submissions/<board>/`.
   - Strip hints, informal proofs, and answer keys before problem registration (`with_boolean_answer` zero-contamination mode).
   - Warm Mathlib caches sequentially, confirm smoke builds, build a local `<50ms` declaration regex index, and index allowed dependencies (`CFSG`, `LeanPool`, `Stacks`, compliant Apache-2.0/MIT libraries).
2. **Phase 1 — Global Cross-Board Clustering, `CatCore` Compression & Tractability DAG** (`references/dag-and-priority.md`):
   - Place all open theorems and conjectures into one global DAG registry tagged on **Direction (`T1–T7`)**, **`CatCore` equivalence cluster**, **lemma foundation degree** (foundational lemmas precede downstream theorems), and **Empirical Tractability (`D0–D4`)**.
   - **Anti-False-Negative Gate**: never mark an empirically solvable theorem as `Blocked_MissingMathlib` or `SKIP`; route missing general theories to `b3e-math-micro` concrete micro-theories.
3. **Phase 2 — Single Unified Slot Pool (`M`), Escalation Ladder & Priority Sequence** (`references/dag-and-priority.md`):
   - Maintain one global concurrency cap `M` (`active_total <= M`); forbid nested worker subagents unless explicitly budgeted under `M`. Never reserve separate per-model slot partitions.
   - Bind an ordered `priority_sequence` (`cost-first`, `harvest-first`, `sota-rank1`, or custom DAG queue) and enforce round-robin anti-starvation across active boards.
   - Escalate strictly by problem lifecycle (`Tier 0 $0/R0 → Tier 1a fast DAG/scout → Tier 1b workhorse prover → Tier 2 deep architecture → Tier 3 frontier closer + NGP 3+1+1`), or select single-tier KV-cache-preserving high-effort mode when budget permits and cross-tier handoff breaks cache hits.
   - Size shards by tier: `3–4` same-board same-branch problems for `D1/D2`; `1` problem per focused shard for `D2/D3` frontier theorems.
4. **Phase 3 — Live Lemma Distillation, Bug Quarantine & Master S+ Audit** (`references/corpus-and-ecosystem.md`):
   - Continuously distill newly verified lemmas into `lemma_bank/<branch>.md` and `domain_cards/` as pinned canon, injecting same-family lemmas into downstream prompts.
   - Quarantine formalization bugs only with independently compiling `.lean` disproofs under standard axioms (`K / K` complete coverage) and structured bug registry entries.
   - Harvest stalled drafts (`SKELETON_OK`, `LOW_ERR_0_SORRY`) into fresh-context `b3e-math-micro` surgical closers, and re-verify CPU-contended timeouts under low load.
   - Only the master promotes `[_]` submissions to `[x]` after full **S+ independent verification** (official board verifier + dual-file kernel `defeq` comparator + `0 set_option` + standard axioms + `K / K` bug disproofs + clean cold export) and reports results in one unified Grand Table.

## References

- `references/core.md` — b3ehive Seven Laws and authority verb lexicon (`core v2`)
- `references/loop.md` — shared attempt loop, ratchet, and stall governance (`loop v2`)
- `references/substrate-cron.md` — portable runners, tmux/cron transport, and space guards
- `references/harbor.md` — optional Harbor recording (default on; ask local/cf/ssh/off per campaign; audit and reconstruct cross-board lemma DAG holes)
- `references/dag-and-priority.md` — `T1–T7` clustering, `CatCore` compression, `D0–D4` grading, unified `M`-slot scheduler, escalation ladder, and priority presets
- `references/corpus-and-ecosystem.md` — Phase-0 zero-contamination contracts, allowed OSS ecosystem, lemma-bank distillation, bug quarantine, and final S+ export
- `references/lessons.md` — empirical campaign lessons and anti-patterns
