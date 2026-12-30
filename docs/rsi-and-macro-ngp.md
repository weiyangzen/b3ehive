# Unified Multi-Round RSI & Macro-NGP (`6:3:1`) + PERFITRSI + RaisinLang

[中文](rsi-and-macro-ngp.zh-CN.md)

`b3ehive v3.5.0` unifies `ngp-boost` and recursive self-improvement (`rsi`)
into one switchable optimization engine powered by **Macro-NGP (`6:3:1`)**,
**PERFITRSI v0.13.0** statistical guarantees, and a Ring-0 **RaisinLang (`.rsn`)**
native kernel (`formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn`).

## 1. Why RSI and NGP Merge Cleanly

Previously, `ngp-boost` ran single-loop `3:1:1` candidate-zoo probing with a raw
z-score, while RSI lived only as a prose prompt (`examples/rsi-prompt.md`). In
`v3.5.0`, both share the exact same state machine:

```text
One Macro-NGP round  = 6-Good / 3-Bad / 1-Weird zoo probe + MAD-robust advantage
Multi-Round RSI      = Repeated Macro-NGP rounds
                     + PERFITRSI exact review-gate & alpha/(i*(i+1)) spending
                     + Exact zero-loss (required, control) early stopping
                     + Single-unblind holdout confirmation lock
                     + Law-7 instrument-loop cadence (every K accepted object rounds)
```

Every feature is independently switchable so single-loop `ngp-boost`, micro
`3:1:1` ablations, pure Python runs, and full industrial RSI runs coexist cleanly.

## 2. Switch Matrix

| Knob | Values | Default (`rsi`) | Default (`ngp-boost`) | Purpose |
|---|---|---|---|---|
| `B3_MACRO_NGP` / `--macro-ngp` | `on` \| `off` | `on` (`6:3:1`) | `off` (`3:1:1`) | Macro-NGP `6:3:1` portfolio + MAD-guarded Huberized advantage (`[-3.5, +3.5]`) + 3 orthogonal repulsion anchors |
| `B3_RSI_GATE` / `--rsi-gate` | `on` \| `off` | `on` | `off` | PERFITRSI statistical review gate + telescoping $\alpha/(i(i+1))$ + Clopper-Pearson / Hoeffding CI + group/cost/latency guards |
| `B3_EXACT_EARLY_STOP` / `--early-stop` | `on` \| `off` | `on` | `off` | Zero-loss `(required, control)` panel screen with cross-round `SessionHistory` cache |
| `B3_RAISIN_ENGINE` / `--engine` | `auto` \| `raisin` \| `python` \| `off` | `auto` | `auto` | Ring-0 native RaisinLang Mach-O/ELF kernel vs bit-equivalent Python stdlib mirror (`< 1e-11` verified diff) |
| `--instrument-cadence` | integer `K >= 0` | `3` | `0` | Opens a Law-7 `instrument` round after every `K` accepted object rounds |

## 3. Macro-NGP (`6 Good / 3 Bad / 1 Weird`) Robustness

1. **6 Good (`60%`)**: balances leader exploitation, runner-up orthogonal
   exploitation, multi-winner soup recombination, `winners - 3bad` contrastive
   extrapolation, bottleneck refinement, and robustness hardening.
2. **3 Bad (`30%`)**: maintains three distinct negative anchors (`primary
   boundary`, `overfit/group-regression sentinel`, `orthogonal repulsion anchor`),
   preventing multi-round RSI from oscillating back into adjacent failure modes.
3. **1 Weird (`10%`)**: preserves bounded non-greedy basin jumps with
   `grace_rounds` protection and automatic promotion on `subprime_overtake`.
4. **MAD-Guarded Huberized Advantage**: replaces fragile mean/std z-scores with
   median + `1.4826 * MAD` clipped to `[-3.5, +3.5]`. A single corrupted `+1e6`
   metric spike on a bad probe cannot flip real winners' advantages negative.

## 4. Ring-0 RaisinLang Kernel & PERFITRSI Integration

`formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn` is zero-import, zero-libc, and
zero-syscall (`0 svc #0`):

- Proves **12 embedded `RaisinTT` theorems** (`raisin prove`, exportable 1:1 to Lean 4).
- Compiles natively via `raisin-arm64` (Apple Silicon Mach-O `.dylib`) or `raisin`
  (Linux x86-64 ELF `.so`) and matches the Python stdlib mirror to `< 1e-11`
  (verified `1.39e-17` max absolute difference on Apple Silicon).
- Implements exact PERFITRSI v0.13.0 math (see upstream research dossier
  [`docs/research/perfitrsi_runtime_and_statistical_gate_research.md`](research/perfitrsi_runtime_and_statistical_gate_research.md)):
  - Mode-scaled binomial upper tail & Clopper-Pearson Bonferroni 95% paired CI (exact match to SciPy beta quantiles within `2e-12`).
  - Paired Hoeffding upper bound for repeated graded `[0,1]` judge panels.
  - Telescoping alpha-spending $\alpha_i = \frac{\alpha}{i(i+1)}$ across unbounded RSI attempts.
  - Exact zero-loss `(required, control)` early-stopping batch calculation (`rsi-screen`).

## 5. End-to-End CLI Walkthrough

```bash
# Verify Ring-0 RaisinLang kernel & differential parity
bin/b3ehive verify-raisin

# Initialize unified multi-round RSI (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang)
bin/b3ehive optimize rsi-init --zoo-size 8 --instrument-cadence 3 --out rsi_state.json

# Plan round 1 (returns 6 good / 3 bad / 1 weird, loop_track, alpha_allocated)
bin/b3ehive optimize rsi-plan --state rsi_state.json --round 1 --out r1_plan.json

# Exact zero-loss candidate panel screening with cross-round cache
bin/b3ehive optimize rsi-screen --panel panel.json --session-cache cache.json --verify-exact

# Step round with MAD-robust zoo update + PERFITRSI statistical gate
bin/b3ehive optimize rsi-step --state rsi_state.json --results r1_results.json --paired-eval r1_pairs.json

# Lock confirmation holdout against repeated unblinding
bin/b3ehive optimize rsi-study-lock --registry study.json --action register --study-id s1 --cases-file holdout.json
bin/b3ehive optimize rsi-study-lock --registry study.json --action unblind --study-id s1
```
