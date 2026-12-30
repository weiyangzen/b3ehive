---
name: b3e-math-micro
description: Bundled Lean 4 frontier theorem decomposer and S+ verifier compatible with b3ehive core v2 and loop v2. Uses multi-file recursive trees (800-3500L), CatCore micro-theories, C++/SAT witness search, leaf-isolated escalation, and S+ kernel defeq audits. 单题超难定理递归拆解与S+级补全校验。
---

# `b3e-math-micro` — Ultra-Hard Theorem Decomposer & S+ Verifier

Bundled formal-math companion skill fully compatible with `b3ehive` (`references/core.md` **core v2**, `references/loop.md` **loop v2**, `references/substrate-cron.md`). Combines `execution` multi-file DAG factoring, `optimization` `ngp-boost` (`3+1+1`) route probing, `compete` kernel-gated selection, and **S+ Zero-Controversy Completion & Verification** for single `D3`/`D4` Lean 4 theorems (`1,000–150,000+` LOC). Pairs with `b3e-math-macro` for multi-board campaigns.

## Workflow (Steps 1–5)

1. **Step 1 — Pre-Flight Inspection, Ecosystem Check & Sanity Gate**:
   - Read the verbatim pristine target statement (`statement.lean` / `Challenge.lean` / `ChallengeDeps.lean`) and note every binder, typeclass, universe, and edge case.
   - Check official allowed dependencies (`CFSG`, `LeanPool`, `Stacks`) and rule-compliant Apache-2.0/MIT open-source libraries first (preserving `LICENSE`/`NOTICE`/`THIRD_PARTY` on reuse).
   - **Anti-False-Negative Rule**: never quit as `Blocked_MissingMathlib` on an empirically solvable theorem; construct a minimal concrete `CatCore` micro-theory in Step 2.
   - Test small edge cases (`0, 1, 2`, empty sets, noncommutative rings) and run a `<= 2 min` Python/`C++ -O3` empirical search on prove-or-disprove conjectures. Query the local `<50ms` symbol index before writing imports or lemma names.
2. **Step 2 — Multi-File Incremental Recursive Tree & `CatCore` Micro-Theories** (`references/recursive-tree-and-catcore.md`):
   - Never cram `10,000–150,000` LOC into one monolithic file. Build a Contract-First DAG: thin entry `Submission.lean` (`<= 200` LOC), frozen interface `Submission/Spec.lean` compiled to `0` errors first, and orthogonal leaf modules `Submission/Mod01..ModK.lean` capped at **`800–3,500` LOC** each (`<25s` compile under default `maxHeartbeats = 200000`).
   - Freeze each clean `.olean` once verified (`0` errors, `0` warnings, `0` `sorry`). Immediately subdivide any module approaching `3,000` LOC or stalling with `>= 2` hard leaves.
   - When general Mathlib machinery is absent or slow, build a minimal concrete `CatCore` slice over low-overhead types (`Finset`, `ZMod`, `Fin n → ℝ`, explicit structs) and bridge at the top assembly layer.
3. **Step 3 — Fast Witness Discovery → Pure Kernel Certification** (`references/witness-and-escalation.md`):
   - For extremal combinatorial objects, Ramsey/Turán bounds, algebraic counterexamples, or finite colorings, discover witnesses via a short `C++ -O3` / Python / SAT solver (`<30s`), then certify in Lean via pure kernel `decide` or balanced divide-and-conquer `rfl`. Never use `native_decide`.
4. **Step 4 — Leaf-Isolated Escalation & Clean Handoff** (`references/witness-and-escalation.md`):
   - Preserve every compiled `.olean` module across attempts. Escalate strictly along `Fast DAG Scout → Workhorse Lifter → Deep Architecture Lifter → Frontier Closer + NGP 3+1+1` (3 diverse routes, 1 inhibited dead-end, 1 exploratory probe).
   - Leave stalled attempts in exactly one clean handoff state: `SKELETON_OK` (`0` compile errors, `1–2` atomic leaf `sorry`s) or `LOW_ERR_0_SORRY` (`0` `sorry`s, `1–12` mechanical errors) for fresh-context surgical closing.
5. **Step 5 — Mandatory S+ Zero-Controversy Completion & Verification Gate** (`references/s-plus-verification.md`):
   - Never stop at `A+` regex verification. Before submitting `[_]` for master `[x]` acceptance, pass **all five S+ gates**:
     1. **Baseline `A+` Hygiene**: `0` errors, `0` warnings, `0` forbidden tokens, verbatim pre-theorem and target immutability, explicit constructive answers (no `Classical.choose` fill-ins), `#print axioms ⊆ {propext, Classical.choice, Quot.sound}`.
     2. **Official Verifier + Dual-File Kernel `defeq` Comparator**: run the board's unmodified official verifier AND prove `Sub.thm : Orig.thm_type` definitionally across separate pristine/candidate modules inside Lean's kernel (`lake comparator --paranoid` / `leanchecker`), eliminating `open`/`variable`/`namespace` drift.
     3. **`0 set_option` Default-Budget Compliance**: eliminate `set_option maxHeartbeats` and `set_option maxRecDepth` overrides so every proof passes under default kernel limits (`200000` heartbeats).
     4. **`K / K` Complete Compilable Bug Disproofs**: every quarantined formalization bug must ship an independently compiling `.lean` disproof under standard axioms plus a structured bug registry entry.
     5. **Cold Clean-Environment Rebuild & Manifest**: re-verify in a clean environment (Linux x86_64 node for large multi-file/`CFSG` proofs), verify `sources/` untouched, emit `SHA256SUMS` + attribution manifest, and distill reusable lemmas to `lemma_bank/<branch>.md`.

## References

- `references/core.md` — b3ehive Seven Laws and authority verb lexicon (`core v2`)
- `references/loop.md` — shared attempt loop, ratchet, and stall governance (`loop v2`)
- `references/substrate-cron.md` — portable runners, tmux/cron transport, and space guards
- `references/harbor.md` — optional Harbor recording (default on; ask local/cf/ssh/off per theorem; reconstruct cross-branch lemma DAG holes into self-contained capsules)
- `references/s-plus-verification.md` — full `A+ → S+` zero-controversy completion and verification checklist, kernel `defeq` comparator pattern, `0 set_option` refactoring rules, and `K / K` bug disproof standard
- `references/recursive-tree-and-catcore.md` — multi-file Contract-First DAG architecture, `.olean` freeze, recursive subdivision, and `CatCore` domain patterns
- `references/witness-and-escalation.md` — `C++ -O3`/SAT witness certification, leaf-isolated escalation, NGP `3+1+1` probing, handoff states, and heartbeat hygiene
- `references/lessons.md` — empirical frontier proving lessons and anti-patterns
