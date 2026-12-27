# Witness Discovery, Leaf-Isolated Escalation & Heartbeat Hygiene

This reference governs Steps 3 and 4 of `b3e-math-micro`. It integrates `b3ehive`'s `loop v2` attempt discipline, `optimization` `ngp-boost` (`3+1+1`) probing, and `compete` kernel-oracle selection.

## 1. Fast Witness Discovery → Pure Kernel Certification

For extremal graphs, Ramsey/Turán bounds, algebraic or group-ring counterexamples (such as finite unit-conjecture witnesses), finite colorings, or small exceptional `(n, k)` tables:

1. **External Search First (`<30s`)**: never hand-craft large combinatorial witnesses inside a proof prompt. Write a `40–80` line `C++ -O3` (or Python / SAT / tabu search) witness finder and execute it locally.
2. **Compact Kernel Encoding**: serialize the verified witness into a clean Lean data module (`Submission/Mod01_Witness.lean`).
3. **Pure Kernel Verification**: certify finite properties using kernel `decide` or balanced divide-and-conquer `rfl` (splitting large matrix/arithmetic verifications into binary-tree helper lemmas so each lemma stays well below default `maxHeartbeats = 200000` and default `maxRecDepth`).
4. **Strict Ban on `native_decide`**: never use `native_decide` (introduces `Lean.ofReduceBool` / `Lean.trustCompiler` and fails standard-axiom audits).

## 2. Leaf-Isolated Recursive Proving & Escalation Protocol

Never discard verified partial modules when approaching context or wall-clock limits. Escalate strictly by leaf state along `Tier 1a → Tier 1b → Tier 2 → Tier 3`:

### Stage A — Contract Architect & Module Builders
1. **Fast DAG Scout (`5 min`)**: audit `CFSG`/`LeanPool`/OSS reuse and emit `Submission/Spec.lean` + `Submission/Mod01..ModK.lean` blueprint.
2. **Workhorse Prover**: build and freeze leaf modules bottom-up (`<= 3,500` LOC each, default `200000` heartbeats). Most `2k–10k` LOC proofs clear at this tier alone.
3. **Deep Architecture Lifter**: escalate only modules that stall at the workhorse tier or require deep multi-module mathematical architecture (`10k–150k` LOC). If a leaf module still exceeds `3,000` LOC, recursively split it first.

### Clean Disk Handoff Contract (`runs/drafts/<board>/<pid>/`)
Always preserve all compiled `Submission/Mod*.lean` files and exit an incomplete pass in exactly one of two clean handoff states:
- **`SKELETON_OK`**: `0` compile errors across the full DAG, `1–2` tightly specified atomic leaf `sorry`s (`<1,500` LOC target) with crisp mathematical proof notes.
- **`LOW_ERR_0_SORRY`**: `0` `sorry`s across the DAG, `1–12` residual tactic/coercion/typecheck errors.

### Stage B — Fresh-Context Surgical Closer & NGP `3+1+1` Probing
- **`LOW_ERR_0_SORRY` (`1..12` errors, `0` `sorry`)**: hand off to a fresh-context workhorse closer so tactic/coercion mismatches are fixed cleanly without stale exploration context.
- **`SKELETON_OK` (`0` errors, `1–2` atomic hard leaves after lower-tier stall)**: escalate **only the exact stalled leaf file(s)** to the frontier tier running `b3ehive` **NGP-Boost `3+1+1`** probing:
  - **3 promising mathematical routes** (distinct proof mechanisms, e.g., spectral vs. probabilistic vs. algebraic),
  - **1 explicitly inhibited dead-end** (logged with exact failure evidence so it is never retried without new evidence),
  - **1 high-distance exploratory probe** (unconventional reformulation or concrete `CatCore` change of variables),
  synthesizing the strongest kernel-verified route back into the frozen `.olean` tree.

## 3. Heartbeat & CPU Contention Hygiene

1. **Eliminate Heavy One-Line Tactics**: break giant `simp`, `ring`, `nlinarith`, or `aesop` blocks into short intermediate `have` bindings with explicit target types.
2. **Avoid Combinatorial `interval_cases` Blowups**: replace large `Finset` / `Fin` case splits with induction, algebraic identities, or binary-tree `rfl` batches.
3. **Zero `set_option maxHeartbeats`**: default `200000` heartbeats is an architectural signal—hitting it almost always means a lemma should be split, not inflated.
4. **Low-Load / Linux Offload Verification**: separate heavy parallel proving from final verification; verify multi-file `Submission/` and `CFSG` proofs under low CPU load or on a dedicated Linux x86_64 verifier node.
