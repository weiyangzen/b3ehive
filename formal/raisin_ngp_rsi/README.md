# `formal/raisin_ngp_rsi` — Ring-0 RaisinLang Kernel for Macro-NGP (`6:3:1`) & PERFITRSI

Self-contained, zero-import, zero-libc **RaisinLang (`.rsn`)** mathematical kernel and embedded `RaisinTT` proof suite powering `b3ehive v3.5.0`'s unified **Macro-NGP + PERFITRSI RSI engine**.

## What Is Proved & Computed

- **12 Embedded `RaisinTT` Theorems** (`raisin prove` / `raisin prove --export-lean`):
  - Macro-NGP `6 + 3 + 1 == 10` (`6000 + 3000 + 1000 == 10000` bps) and Micro-NGP `3 + 1 + 1 == 5` conservation.
  - PERFITRSI telescoping alpha-spending denominators (`1*2=2`, `2*3=6`) and strict budget conservation (`5000 + 1666 + 833 == 7499 < 10000` bps).
  - Bitvector involution (`bv_norm`) and Difference-Bound Matrix (`dbm_decide`) monotonicity for zoo budget caps and exact early stopping.
- **8 Exported Zero-Syscall Ring-0 Native Functions** (`@export`, C-ABI):
  - `b3e_rsn_macro_ngp_allocate`: exact Macro `6:3:1` / Micro `3:1:1` slot allocator with conservation for all budgets.
  - `b3e_rsn_alpha_spend`: PERFITRSI multi-round alpha-spending $\alpha_i = \frac{\alpha}{i(i+1)}$.
  - `b3e_rsn_binomial_upper_tail`: mode-scaled exact binomial upper tail (overflow/underflow safe).
  - `b3e_rsn_cp_lower` & `b3e_rsn_paired_cp_interval`: Clopper-Pearson Bonferroni 95% paired difference CI (matches SciPy beta quantiles to `< 2e-12`).
  - `b3e_rsn_hoeffding_upper`: paired Hoeffding one-sided p-value bound for graded `[0,1]` metrics.
  - `b3e_rsn_perfit_review_gate`: full statistical admission gate (min pairs, exact integer gain bps, alpha-spent significance, guard/cost/group veto).
  - `b3e_rsn_exact_early_stop`: PERFITRSI zero-loss `(required, control)` early-stopping step & optimal batch prefetch width.
  - `b3e_rsn_robust_ngp_advantage`: Macro-NGP MAD-guarded Huberized robust advantage (immune to extreme single-probe outliers) + legacy Micro-NGP z-score parity mode.

## Engine Toggle (`B3_RAISIN_ENGINE`)

- `auto` (default): compiles and executes the native Raisin Mach-O `.dylib` (Apple Silicon) or ELF `.so` (Linux x86-64) when `raisin-arm64` / `raisin` is present; falls back transparently to the bit-equivalent Python stdlib implementation otherwise.
- `raisin`: strictly requires the native Raisin kernel (fails closed if compiler is absent).
- `python`: runs the pure Python stdlib mirror (for ablation and differential parity checks).
- `off`: disables Raisin acceleration and uses pure Python.

## Verify Locally

```bash
scripts/verify_raisin.sh
bin/b3ehive verify-raisin
```
