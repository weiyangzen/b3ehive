# Cross-Board DAG, `CatCore` Compression & Unified Slot-Pool Scheduling

This reference governs Phase 1 and Phase 2 of `b3e-math-macro`. Every scheduling rule preserves `b3ehive` `core v2` (single blueprint/registry authority, strict concurrency accounting, master-only acceptance) and `loop v2` (evidence-gated progress, stall tracking, ratchet).

## 1. Global Cross-Board Registry & Orthogonal Tagging

Place every open theorem or conjecture across all $N$ leaderboards or repository modules into **one unified global registry** before wave 1, tagged on four signals:

### Axis A — Mathematical Direction Tree (`T1–T7`)

| Branch | Mathematical Scope |
|---|---|
| `T1_Combinatorics_Graph` | Extremal/probabilistic combinatorics, Ramsey/Turán, hypergraphs, sunflower/thresholds, board games, bijections |
| `T2_Abstract_Commutative_Algebra` | Groups/Sylow/Galois, PID/UFD/Noetherian/Krull dim, homological algebra, Lie/representation theory, group rings |
| `T3_NumberTheory_Arithmetic` | Primes, sieve/Dirichlet/L-functions, Diophantine/elliptic curves, quadratic reciprocity, $p$-adic/continued fractions |
| `T4_Analysis_Measure_PDE` | Real/complex/harmonic analysis, Fourier/ergodic theory, measure/probability, inequalities, PDE/dynamics |
| `T5_Geometry_Topology` | Synthetic/Euclidean/convex geometry, Riemannian/metric geometry, knots/low-dim topology, algebraic topology |
| `T6_Linear_Spectral_Functional` | Matrices, spectral/eigenvalue bounds, lattices/geometry of numbers, Banach/Hilbert spaces, operator algebras |
| `T7_Logic_SoftwareVerification` | Type theory/PL metatheory, quantifier elimination, decidability, SAT/SMT, complexity/algorithms |

### Axis B — `CatCore` Morphism-Equivalence Compression & Lemma Foundation Degree

For large repositories (hundreds to thousands of theorems and conjectures), parse Lean AST signatures and dependencies rather than relying on prose titles:

1. **`CatCore` Equivalence Clustering**: group theorems sharing the same mathematical objects, algebraic structures, or morphism patterns into reusable family clusters, and deduplicate exact $\alpha$-equivalent statements before dispatch.
2. **Lemma Foundation-Degree Ordering**: rank foundational API/structural lemmas ahead of downstream composite theorems or open conjectures within each cluster so verified lemmas immediately feed later targets.
3. **In-Family Lemma Injection**: when dispatching a problem from an active cluster, automatically inject verified lemma signatures and short proofs from the same cluster into the worker's prompt context.

### Axis C — True Empirical Tractability Grade (`D0–D4`, Board-Agnostic)

Grade every theorem by **actual formalization complexity**, never by benchmark prestige:

| Grade | Cost / Latency Profile | Typical Proof Structure & Action |
|---|---|---|
| `D0_Trivial_Tactic` | `\$0`, `<30s` | Deterministic tactic chain (`grind \| simp \| omega \| linarith \| nlinarith \| norm_num \| ring \| decide \| aesop \| positivity`) |
| `D1_Fast_REPL` | Low cost, `1–3 min` | Short textbook/olympiad/algebra proofs via high-fanout fast prover + NGP `3+1+1` |
| `D2_Compact_MicroTheory` | `5–25 min`, 1 focused pass | Self-contained proof (`<= 600–1,500` LOC) via concrete micro-theory or finite witness (including compact frontier gems) |
| `D3_Deep_Architecture` | `25–90 min`, 1-problem shard | Multi-module theorem (`1,500–6,000+` LOC); invoke `b3e-math-micro` |
| `D4_Frontier_TwoStage` | Multi-stage / Prove-or-Disprove | Conjecture-adjacent, global 0-solve, or `6,000–150,000+` LOC research theorems; strictly time-box empirical triage and hand off clean `0-error` `SKELETON_OK` contracts so `D1–D3` throughput never stalls |

**Automated Phase-1 Tractability Signals**:
- Statement / `ChallengeDeps` LOC and custom typeclass depth (low boilerplate + elementary statement favors compact micro-theories).
- Known mathematical proof length/structure and public leaderboard solve-count metadata (when publicly published without answer leakage).
- Fast `R0` deterministic sweep plus 1-turn probe pass to strip `D0/D1` before allocating premium reasoning slots.

**Iron Anti-False-Negative Gate**: never mark an empirically solvable theorem (backed by a known proof or solved on a public leaderboard) as `Blocked_MissingMathlib` or `SKIP`. Route missing general Mathlib theories to `b3e-math-micro`'s minimal concrete micro-theory + multi-file recursive tree.

## 2. Single Unified Slot Pool (`M`) & Strict Concurrency Accounting

1. **One Global Cap (`M`)**: enforce `active_total <= M` across all active prover lanes combined.
2. **No Per-Model Partitions**: never reserve static sub-quotas by model tier (for example, never lock "8 fast + 4 frontier") and never auto-refill a finished frontier lane with another frontier job. Every freed slot returns to the single pool `M` and draws the top ready job from the active `priority_sequence`.
3. **No Hidden Child Capacity**: prohibit nested worker subagents unless explicitly admitted and counted against `M`.

## 3. Continuous Escalation Ladder vs. KV-Cache-Preserving Policy

### Option A — Progressive Cost-Controlled Ladder (`Tier 0 → 1a → 1b → 2 → 3`)

Every problem's model tier follows its own lifecycle state:

- **`Tier 0` (`\$0` / Local)**: `R0` deterministic tactic chain, official allowed-library bridges (`CFSG`, `LeanPool`), or mechanical fixes of `0-sorry` drafts with `1–5` compile/heartbeat errors.
- **`Tier 1a` (Fast Architect & Scout, `5–10 min`)**: run on unseen hard-board problems first to (i) audit allowed dependencies and compliant OSS reuse, (ii) run Python/`C++ -O3` small-case checks for counterexamples or formalization bugs, and (iii) one-shot compact `D2` gems (`<= 2,000` LOC) or emit a `0-error` Multi-File Contract DAG (`Submission/Spec.lean` + `Mod01..ModK`).
- **`Tier 1b` (Default Workhorse Prover)**: default lifter for `D1/D2`, standard `D3` (`<= 4,000` LOC), and fresh-context `0-sorry` compile/heartbeat closers.
- **`Tier 2` (Deep Architecture Lifter)**: escalate only after `Tier 1a/1b` confirms feasibility and either a deep multi-module architecture (`4,000–16,000+` LOC) is needed or `Tier 1b` stalls on a core lemma.
- **`Tier 3` (Frontier Escalation + NGP `3+1+1` Surgical Closer — Strict Escalation Gate)**: never dispatch cold on an untouched problem. Eligible **only** when (1) a prior `Tier 1b/2` pass genuinely stalled, AND (2) it left a verified `0-error`, `1–2` leaf `SKELETON_OK` (or single atomic bottleneck) handoff.

### Option B — Single-Tier High-Effort Direct Mode (KV-Cache-Preserving)

If switching effort tiers across handoffs breaks prompt KV-cache hits on the serving backend and budget is ample, explicitly record a `DECIDE` entry to pin persistent workers on a single high-effort tier (`Option B`) while preserving `Option A` for cost-constrained runs.

## 4. Configurable Priority Sequences (`priority_sequence`)

Bind an explicit ordered list `[Q_1, ..., Q_k]` over the unified pool `M`. Whenever `active_total < M`, scan `Q_1 → Q_k` in order and launch the highest-priority ready job on its current lifecycle tier:

### Preset 1: `cost-first` (Recommended Default)
1. `P0_ZeroCost_Close`: `0-sorry` compile/heartbeat fixes and `\$0` official library bridges (`Tier 0` / `Tier 1b`).
2. `P1_Cheap_Sweep`: untouched `D1/D2` tractable shards and conjecture triage (`Tier 1b`, interleaved across all active boards).
3. `P2_Deep_Lifter`: untouched `D2/D3` high-value theorems and attemptable 1-leaf drafts (`Tier 2`).
4. `P3_Frontier_Escalate`: stalled `0-error` `1–2` leaf `SKELETON_OK` bottlenecks (`Tier 3` + NGP `3+1+1`), dispatched only when higher queues are drained or explicitly promoted.

### Preset 2: `harvest-first` (Fastest Proof-Conversion Pipeline)
1. `P0_ZeroCost_Close` (`Tier 0` / `Tier 1b`)
2. `P1_Close_Drafts`: existing 1-sorry drafts not yet stalled at `Tier 2`
3. `P2_Cheap_Sweep`: fast `D1/D2` sweep (`Tier 1b`)
4. `P3_Frontier_Escalate`: stalled `0-error` `1–2` leaf `SKELETON_OK` bottlenecks (`Tier 3`)
5. `P4_Fresh_Deep`: untouched `D3/D4` theorems (`Tier 2`)

### Preset 3: `sota-rank1` (Leaderboard Capture — `unique` + `draft` + `total`)
1. `P0_Linux_InstantStage`: immediately verify and stage any existing `0-sorry` multi-file or `CFSG` proofs on a high-RAM Linux x86_64 verifier (`lake comparator --paranoid`).
2. `P1_Global_Unique_Attack`: target global `0-solve` theorems (official allowed dependency channels first) to maximize unique solves.
3. `P2_Compliant_OSS_Port`: adapt rule-compliant Apache-2.0/MIT open-source Lean 4 formalizations with full `LICENSE`/`NOTICE`/`THIRD_PARTY` attribution and truthful metadata disclosure.
4. `P3_Empirical_HighSolve_Sweep`: sweep remaining empirically feasible targets sorted descending by public solver count via `b3e-math-micro` multi-file trees.
5. `P4_Competitor_Unique_Snipe`: target rival `1-solver` theorems (`+1` total and `-1` rival unique per solve).

## 5. Anti-Starvation Floor & Shard Sizing

- **Multi-Board Anti-Starvation**: within each priority class `Q_i`, round-robin across active boards so no board drops to zero throughput while tractable items remain.
- **Within-Branch Ordering**: within each direction branch `T1–T7`, always schedule `D1 → D2 → D3 → D4` and foundational lemmas before composite theorems so distilled lemmas cross-pollinate across boards.
- **Shard Sizing**:
  - `D1/D2` standard problems: **3–4 problems per shard** (same board + same direction branch).
  - `D2/D3/D4` research theorems: **1 problem per focused shard** (prevents context exhaustion and keeps compile latency crisp).
