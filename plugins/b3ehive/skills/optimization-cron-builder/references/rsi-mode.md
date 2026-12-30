# Unified RSI Mode (Mode 4: Multi-Round Macro-NGP + PERFITRSI + RaisinLang)

On-demand detail for Mode 4 (`rsi`), which cleanly merges **NGP-Boost** and
**Recursive Self-Improvement (RSI)** into one unified multi-round engine:

> **Unified Duality:** One round of Macro-NGP is a non-greedy exploration cycle
> over a bounded zoo (`Z`). **RSI = Multi-Round Macro-NGP (`6:3:1`) + PERFITRSI
> v0.13.0 exact statistical admission & early stopping + Ring-0 RaisinLang
> kernel + Law-7 Instrument Loop.**

Every subsystem is independently switchable so ablations and backward-compatible
runs stay exact.

## Switches (`config.yaml` / env / CLI)

| Switch | Default in `rsi` | Default in `ngp-boost` | Effect |
|---|---|---|---|
| `B3_MACRO_NGP` / `--macro-ngp` | `on` (`6:3:1`) | `off` (`3:1:1`) | Macro `6 good / 3 bad / 1 weird` + MAD-guarded Huberized robust advantage + 3-anchor contrastive repulsion vs Micro `3:1:1`. |
| `B3_RSI_GATE` / `--rsi-gate` | `on` | `off` | PERFITRSI v0.13.0 exact review gate (Clopper-Pearson Bonferroni paired CI, Hoeffding bound, telescoping $\alpha/(i(i+1))$, group/cost/latency guards). |
| `B3_EXACT_EARLY_STOP` / `--early-stop` | `on` | `off` | Zero-loss `(required, control)` panel early stopping with cross-round `SessionHistory` cache (`rsi-screen`). |
| `B3_RAISIN_ENGINE` / `--engine` | `auto` | `auto` | `auto` (compiled Ring-0 `.rsn` Mach-O/ELF native kernel with Python fallback), `raisin` (strict native), `python` / `off` (pure stdlib mirror). |
| `--instrument-cadence K` | `3` | `0` | After every `K` accepted object-loop rounds, switch `loop_track` to `"instrument"` (Law 7) under shadow-mode `rsi-gate`. |

## Macro-NGP (`6 Good / 3 Bad / 1 Weird`) Robustness Architecture

Scaling from `3:1:1` to Macro-NGP **`6:3:1`** (`10` default probe slots) fixes
multi-round RSI fragility:

- **6 Good (`60%`, `3×` accelerate)**: `leader_exploit_3x`,
  `runnerup_orthogonal_exploit_3x`, `soup_recombination_multi_winner`,
  `contrastive_extrapolation_winners_minus_3bad`, `precision_bottleneck_refinement`,
  `robustness_and_anti_regression_hardening`.
- **3 Bad (`30%`, inhibit & multi-axis repulsion)**:
  `inhibit_primary_negative_boundary_control`,
  `overfit_and_group_regression_sentinel`,
  `orthogonal_contrastive_repulsion_anchor` (maintains up to 3 orthogonal
  repulsion anchors so RSI never oscillates back into adjacent failure basins).
- **1 Weird (`10%`, bounded trial + grace)**:
  `high_distance_moonshot_grace`, protected by `grace_rounds` and promoted on
  `subprime_overtake`.
- **MAD-Guarded Huberized Advantage**: computed in the Ring-0 RaisinLang kernel
  (`b3e_rsn_robust_ngp_advantage`), using median + `1.4826 * MAD` and clipping
  to `[-3.5, +3.5]` so a single corrupted or outlier probe cannot distort the
  rest of the zoo.

## PERFITRSI v0.13.0 Statistical Guarantees

1. **Telescoping Alpha-Spending (`rsi-gate`)**: shadow attempt `i` (`i >= 1`)
   receives $\alpha_i = \frac{\alpha}{i(i+1)}$. Because $\sum_{i \ge 1} \frac{1}{i(i+1)} = 1$,
   total false-positive error across unbounded RSI rounds stays $\le \alpha$.
2. **Exact Paired Tests & CIs**: binary panels use exact mode-scaled one-sided
   binomial upper tail + **Clopper-Pearson Bonferroni 95% paired difference CI**;
   graded repeated `[0,1]` panels (`repeats >= 1`) use one-sided paired
   **Hoeffding bounds**.
3. **Group, Cost & Latency Guards**: rejects candidates that regress any
   protected group beyond `max_group_loss_bps`, exceed `cost_bps`, or breach
   `p95`/`p99` latency caps.
4. **Zero-Loss Exact Early Stopping (`rsi-screen`)**: sorts `(required, control)`
   tasks by exact cross-multiplied failure rates (no float rounding) and stops
   the instant `successes >= target` or `successes + remaining < target`, with
   batch prefetch `min(until_pass, until_fail, width)` — 100% decision-identical
   to full evaluation while cutting oracle calls by 70–86%.
5. **Single-Unblind Holdout Lock (`rsi-study-lock`)**: pins
   `confirmation_cases_sha256` and fails closed on any second unblind or
   cross-study holdout reuse.

## Mechanical CLI

```bash
# 1. Initialize unified multi-round RSI (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang)
bin/b3ehive optimize rsi-init --zoo-size 8 --instrument-cadence 3 --out rsi_state.json

# 2. Plan next round (object or instrument track + allocated alpha_i)
bin/b3ehive optimize rsi-plan --state rsi_state.json --round 1 --out r1_plan.json

# 3. Optional zero-loss panel screen across candidates
bin/b3ehive optimize rsi-screen --panel panel.json --session-cache screen_cache.json --verify-exact

# 4. Step round: MAD-robust zoo update + PERFITRSI review-gate admission
bin/b3ehive optimize rsi-step --state rsi_state.json --results r1_results.json --paired-eval r1_pairs.json --ledger rsi_ledger.tsv

# 5. Standalone PERFITRSI statistical gate (exit 0 = ready_for_human_review, exit 1 = blocked)
bin/b3ehive optimize rsi-gate --input pairs.json --policy templates/perfitrsi-policy.json --attempt 1

# 6. Single-unblind confirmation holdout lock
bin/b3ehive optimize rsi-study-lock --registry study_reg.json --action register --study-id s1 --cases-file holdout.json
bin/b3ehive optimize rsi-study-lock --registry study_reg.json --action unblind --study-id s1
```

Optional external Rust PERFITRSI cross-check: pass `--perfitrsi-bin /path/to/rsi`
(or set `B3_RSI_BIN`). Only the master promotes `ready_for_human_review` to `[x]`.
