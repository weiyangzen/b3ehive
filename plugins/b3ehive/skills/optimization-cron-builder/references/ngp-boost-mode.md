# NGP-Boost Mode (Mode 1.X: Non-Greedy Probing Boost)

On-demand detail for Mode 1.X (`ngp-boost`), which extends Mode 1 (`open`) with
Non-Greedy Probing (`NGP`: multi-trajectory Weight-Zoo / Boost probing) and a
bounded candidate pool (`zoo`) of size `Z`. Follows `core v2` and `loop v2`.

## Core Idea

Single-track greedy optimization traps agents in local optima: early promising
patches receive too little follow-through, failed ideas repeat under slightly
different prose, and unconventional structural refactors get discarded after
one noisy round.

`ngp-boost` replaces greedy single-track selection with a **5-slot NGP probing
portfolio (`3 good / 1 bad / 1 weird`)** operating over a bounded candidate
**pool / zoo of size `Z`** across `N` rounds:

```text
round r = 1..N:
  self-grill (leader + zoo survivors)
    -> NGP probing portfolio (3 good [3x accelerate] / 1 bad [inhibit] / 1 weird [trial + grace])
    -> disjoint scout oracle eval + group-relative advantage A_m
    -> zoo prune & re-anchor (keep <= Z with elitism + weird/diversity grace + inhibition ledger)
    -> patch blueprint (minor-append) -> fix -> master verify
```

## Probing Policy: `3 Good / 1 Bad / 1 Weird`

Every probing round classifies candidate directions into three explicit roles
(default ratio `3:1:1`, scaled cleanly when a custom probe batch size is set):

| Role | Default Slots | Treatment | NGP Mechanism |
|---|---|---|---|
| `good` | `3` | **3× Accelerate** (`step_mult = 3.0`) | Positive-advantage winners (`A > 0`) receive accelerated exploitation: deeper multi-step push (`~3x` step/horizon within the round lease), winner recombination (advantage-weighted soup), and contrastive extrapolation along `winners - losers`. |
| `bad` | `1` | **Inhibit / Suppress** (`step_mult <= 0.35`, weight clamped) | Known-weak, overshooting, or regression-prone direction (`A < 0` or negative boundary control). Logged in the inhibition ledger, damped from further sampling unless new evidence arrives, and used as the contrastive negative anchor (`winners - losers`) so later probes move away from its failure mode. |
| `weird` | `1` | **Bounded Trial + Grace** (`grace_rounds >= 1`) | Unconventional, high-mechanism-distance, or initially subprime hypothesis that greedy search would kill on sight. Receives a bounded trial lease and `grace_left` immunity from greedy eviction while within `subprime_tol` and free of catastrophic failure. |

### Subprime Overtake Promotion

When a `weird` candidate (or its descendant) beats the incumbent leader on the
disjoint scout oracle (`subprime_overtake = true`), promote its lineage to the
`good` tier and allow the pool to expand toward `Z` around that breakthrough.

## Bounded Candidate Pool / Zoo (Size `Z`)

Maintain at most `Z` live candidate entries in `ngp_zoo_state.json` (each
mapped to an isolated workspace or clean patch/delta off the base anchor SHA):

1. **Hard cap (`len(pool) <= Z`).** Never retain more than `Z` active
   candidates.
2. **Elitism.** Always retain the verified best leader on the disjoint scout
   oracle.
3. **Grace and max-min diversity protection.** Reserve at least one survivor
   slot (when `Z >= 3`) for a non-catastrophic `weird` or max-min
   mechanism-distant candidate whose `grace_left > 0` or score stays within
   `subprime_tol` of the leader. Hard-evict immediately if a candidate triggers
   catastrophic failure (`oracle_catastrophe=true` or loss worse than
   `catastrophe_tol`).
4. **Inhibition ledger.** Record every suppressed `bad` lineage (fingerprint,
   failure signature, round suppressed) in `ngp_zoo_state.json` and
   `ngp_inhibited.tsv`. The planner blocks repeating an inhibited lineage
   unless `new_evidence` explicitly clears it.
5. **Elastic sizing (optional).** Within `[min_zoo, Z]`, expand active branch
   count on plateau or `subprime_overtake`; contract on steady greedy descent.

## Disjoint Scout Evaluation & Contrastive Direction

- Evaluate probing candidates on a **disjoint scout slice** (`oracle.fast` or
  held-out scout cases), never on the exact data used to choose the patch, to
  eliminate in-sample optimism.
- Compute scale-invariant group-relative advantage across finite scores
  (higher is better; negate loss before passing):

  `A_m = (score_m - mean(scores)) / (std(scores) + eps)`

- Synthesize optional contrastive recombination hints from positive-advantage
  winners minus negative-advantage inhibited losers (`d_NGP = winners - losers`)
  and gate any promoted change strictly on oracle re-measurement.

## Macro-NGP (`6 Good / 3 Bad / 1 Weird`) & RaisinLang Switch (v3.5.0)

`ngp-boost` shares one unified engine with Mode 4 (`rsi`, `references/rsi-mode.md`):

- **Switchable Macro-NGP (`--macro-ngp on` / `--profile macro-6-3-1`)**:
  scales the portfolio to **`6 good / 3 bad / 1 weird`** (`10` slots: `6`
  orthogonal exploit/recombination/refinement/hardening lanes, `3` distinct
  negative-boundary/regression-sentinel/repulsion anchors, `1` protected weird
  moonshot), switches advantage scoring to **MAD-guarded Huberized clipping
  (`[-3.5, +3.5]`)** so a single extreme outlier cannot distort the zoo, and
  retains up to 3 orthogonal repulsion anchors in `contrastive_hint`.
- **Legacy Micro-NGP (`--macro-ngp off` / `--profile micro-3-1-1`)**: keeps the
  exact v3.3 `3:1:1` (`5`-slot) behavior for backward compatibility.
- **Ring-0 RaisinLang Kernel (`--engine auto|raisin|python|off`, `B3_RAISIN_ENGINE`)**:
  executes slot allocation, robust advantage, and optional PERFITRSI gates in
  the verified Ring-0 `.rsn` kernel (`formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn`)
  with a bit-equivalent Python stdlib fallback (`< 1e-11` verified parity).
- **Optional PERFITRSI Gate (`--rsi-gate on|off`)**: turn on statistical
  admission (`rsi-gate`), telescoping $\alpha/(i(i+1))$, and exact early
  stopping (`rsi-screen`) directly inside `ngp-init` / `ngp-update`, or use
  `rsi-init` / `rsi-plan` / `rsi-step` for multi-round RSI with Law-7
  instrument-loop cadence.

## Mechanical CLI

Use the bundled helper (exposed via `bin/b3ehive optimize`):

Each results candidate needs a finite numeric `score` and an explicit boolean
`oracle_passed`. Invalid batches do not update state. Either `catastrophe` or
`oracle_catastrophe` marks a hard failure. Below the leader's catastrophe
floor even a passing probe loses its survivor slot.

```bash
# 1. Initialize bounded zoo (Micro 3:1:1 legacy or Macro 6:3:1 with RaisinLang)
bin/b3ehive optimize ngp-init --zoo-size 6 --grace-rounds 2 --macro-ngp on --engine auto --out ngp_zoo_state.json

# 2. Plan next round's probing slots (6:3:1 macro or 3:1:1 micro)
bin/b3ehive optimize ngp-plan --state ngp_zoo_state.json --round 1 --out round1_plan.json

# 3. Update zoo after disjoint scout oracle evaluation (optional --paired-eval for PERFITRSI gate)
bin/b3ehive optimize ngp-update \
  --state ngp_zoo_state.json \
  --results round1_results.json \
  --ledger ngp_zoo_ledger.tsv
```

## Blueprint Patch, Finalize, And Acceptance

1. After each round's `ngp-update`, minor-append the round's winning mechanism
   (and any boundary guardrails learned from inhibited `bad` probes) to the
   authoritative blueprint, implement the fix cleanly, and verify gates.
2. Experimental zoo candidates remain isolated in candidate workspaces or
   patch deltas; they never touch the canonical branch directly.
3. After round `N` (or stop condition), finalize by re-running `oracle.full`
   on fresh held-out inputs across the top surviving zoo leaders. The master
   accepts `[x]` only for the fresh-verified winner.

## Ledgers

- `ngp_zoo_state.json`: live pool (`<= Z`), anchor SHA, leader, `grace_left`,
  `step_mult`, and inhibited lineage table.
- `ngp_zoo_ledger.tsv`: per-round summary (`round`, `pool_size`, `leader_id`,
  `leader_score`, `good_accel_ids`, `bad_inhibited_ids`, `weird_trial_ids`,
  `subprime_overtake`, `contrastive_hint`).
- `ngp_inhibited.tsv`: suppressed lineages (`lineage`, `round`, `reason`,
  `score`, `advantage`).
