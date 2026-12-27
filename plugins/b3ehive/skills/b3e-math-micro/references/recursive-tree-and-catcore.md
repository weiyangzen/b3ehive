# Multi-File Incremental Recursive Tree & `CatCore` Micro-Theories

This reference governs Step 2 of `b3e-math-micro`. It aligns directly with `b3ehive`'s Occam factoring (`core v2`) by capping each module at `800–3,500` LOC with frozen interfaces and incremental `.olean` persistence.

## 1. Contract-First Multi-File DAG Layout (`Submission/Mod*.lean`)

Do not place `10,000–150,000` LOC in a single monolithic `Submission.lean`. Monolithic files inflate compile latency, exhaust context windows, and trip default `maxHeartbeats = 200000`. Multi-file Lean projects (including `lean-eval` `Submission/` trees) support arbitrary local modules cleanly.

### Required Three-Layer Module Structure

1. **Thin Entry Point (`Submission.lean`, `<= 200` LOC)**:
   - Imports `ChallengeDeps` and `Submission.ModXX_Assembly`.
   - Proves only the verbatim target theorem(s) inside the required namespace (`namespace Submission ... end Submission`) with zero boilerplate clutter.
2. **Frozen Interface Contract (`Submission/Spec.lean`)**:
   - Declares shared concrete data structures and intermediate theorem signatures connecting all modules.
   - Compile `Submission/Spec.lean` + `Submission.lean` to **`0` errors first** (with leaf bodies temporarily `sorry`) to lock 100% alignment with `Challenge.lean` / `Solution.lean` before writing heavy proofs.
3. **Orthogonal Leaf Modules (`Submission/Mod01_*.lean` .. `Submission/ModK_*.lean`)**:
   - **Hard File Size Cap**: keep every `.lean` module within **`800–3,500` LOC**, compiling in `<25s` under default `maxHeartbeats = 200000` (zero `set_option maxHeartbeats`).
   - **Incremental `.olean` Freeze**: once a module compiles with `0` errors, `0` warnings, and `0` `sorry`, freeze its `.olean` as immutable. Downstream modules import it directly (`3–10s` incremental rebuild instead of re-checking `30k+` LOC).
   - **Automatic Recursive Subdivision**: whenever any module approaches `3,000` LOC or stalls with `>= 2` hard leaves after one proving pass, immediately split it into `2–4` sub-modules (`Submission/ModXXa_*.lean`, `Submission/ModXXb_*.lean`, ...) and solve each leaf in a fresh, small-context turn.

## 2. `CatCore` Minimal Concrete Micro-Theories

When Mathlib lacks a general library (for example, $\ell$-adic cohomology, symplectic/differential geometry, analytic number-theory sieves, or perfectoid machinery) or general typeclass synthesis stalls:

1. **Build Only the Minimal Concrete Slice**: model the exact mathematical objects needed for the target theorem over low-overhead concrete types (`Finset`, `ZMod`, `Fin n → ℝ`, explicit records, concrete `ZFSet.{0}`, explicit `Polynomial`/`MvPolynomial` quotients) rather than engineering a general Mathlib hierarchy.
2. **Bridge Once at Assembly**: prove the deep core theorem inside the concrete micro-theory and transfer to the pristine target signature via a single clean equivalence (`RingEquiv`, `MulEquiv`, `AlgEquiv`, `Homeomorph`, or explicit bijection) in `Submission/ModXX_Assembly.lean`.

### Proven Production Decomposition Patterns

| Domain | Module Stack Pattern | Concrete Micro-Theory Trick |
|---|---|---|
| Convex / High-Dim Analysis | `SharedDefs → M-Ellipsoid → Lichnerowicz → Entropy → Assembly` | Explicit `Fin n → ℝ` concrete coordinates and Gaussian/log-concave density wrappers (`35k+` LOC across 5 clean modules) |
| Probabilistic / Analytic NT | `DiscreteGrid → FiniteFourier → KernelBound → MainBound` | Finite-group `ZMod (p^L)` / `ZMod (Q * N)` discrete Fourier + Fejér kernels instead of continuous Schwartz distributions |
| Commutative Algebra | `S1 Krull/Depth → S2 Auslander-Buchsbaum → S3 Bass Gorenstein → S4 AdicCompletion → S5 Canonical Module` | Reusable `.olean` module stack shared across `FATE-X` / algebraic geometry clusters |
| PL / Logic Metatheory | `Autosubst → Church-Rosser → Kripke Reducibility → Strong Normalization` | Concrete de Bruijn indices + explicit `ZFSet.{0}` reducibility candidates |
| Extremal Combinatorics | `WitnessData → KernelCheck → Reduction → MainBound` | Compressed finite witness + divide-and-conquer binary-tree `rfl` certification |
