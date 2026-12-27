# S+ Zero-Controversy Completion & Verification Protocol

This protocol closes every reviewer attack surface between standard regex-checked verification (`A+`) and zero-controversy publication-grade certification (`S+`). Only the **master** promotes a submission from `[_]` to `[x]` after every applicable S+ gate passes on an independent re-run.

## 1. Grade Ladder (`A+` Baseline vs. `S+` Zero-Controversy)

| Gate | `A+` (Custom Harness) | `S+` (Zero-Controversy Mandatory) |
|---|---|---|
| Build & warnings | `0` errors, `0` warnings (`lake env lean`) | Cold clean-environment `lake build` / `lake env lean`, `0` errors, `0` warnings |
| Forbidden tokens & axioms | Zero `sorry`/`admit`/`axiom`/`native_decide`/`unsafe`/`partial`/`implemented_by`/`@[extern]`; `#print axioms ⊆ {propext, Classical.choice, Quot.sound}` | Same, plus verified on every exported target and auxiliary declaration via independent kernel checker (`leanchecker` / `comparator --paranoid`) |
| Statement fidelity | Regex comparison of target signature & pre-theorem declarations | **Dual-file Lean kernel `defeq` comparator** (`Sub.thm : Orig.thm_type`) + **official unmodified board verifier** JSON logs |
| Constructive answer targets | Explicit witness checked by script | Explicit constructive answer verified by official answer-extraction harness (never `Classical.choose` / `Nonempty.some` placeholders) |
| Kernel resource overrides | Occasional `set_option maxHeartbeats` / `maxRecDepth` | **`0 set_option` policy** — refactored to pass under Lean default `maxHeartbeats = 200000` and default `maxRecDepth` |
| Formalization-bug quarantine | Prose notes or partial `.lean` disproofs | **`K / K` (100%) independently compiling `.lean` disproofs** under standard axioms + complete non-empty registry metadata |
| Release provenance | Proof files + summary log | Complete package: `proofs + bug_proofs + official_verify_logs + kernel_defeq_logs + receipts/traces + SHA256SUMS + THIRD_PARTY` |

## 2. Mandatory `A+` Foundation (Must Hold Before S+ Upgrade)

1. **Zero Compile Errors & Zero Warnings**: unused variables, deprecated lemmas, and linter warnings must be resolved cleanly (`errors: []`, `warnings: []`).
2. **Forbidden-Token Ban**: reject any occurrence (outside comments) of `sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `partial`, `implemented_by`, `@[extern]`, `sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`, or custom `elab`/`macro` hacks that bypass typechecking.
3. **Standard-Axiom Allowlist**: run `#print axioms <target>` for every target theorem (supporting multi-theorem files) and verify strict containment in `{propext, Classical.choice, Quot.sound}`.
4. **Verbatim Pre-Theorem & Target Immutability**: every upstream `def`, `abbrev`, `structure`, `inductive`, `class`, `instance`, and non-target `theorem`/`lemma` declared before the target theorem must remain byte-for-byte / AST-faithful.
5. **Explicit Constructive Answers**: for fill-in-the-blank / answer-synthesis tasks (for example, `*_solution` definitions), supply an explicit mathematical expression; reject non-constructive `Classical.choose` wrappers that hide the answer.

## 3. Mandatory `S+` Completion Gates (Closing the Final 3 Gaps)

### Gate S+1 — Official Unmodified Board Verifier + Independent Dual-File Kernel `defeq` Comparator

Never rely solely on an internal custom verifier:

1. **Official Native Verifier Run**: execute each benchmark's unmodified upstream verification script in its exact pinned `lean-toolchain` (for example, `FATE-Eval/src/verify.py`, `CombiBench/evaluation/verifier/one_stage_verify.py`, or `lean-eval`'s sandboxed `bubblewrap` + `lake comparator --paranoid`) and archive raw JSON receipts.
2. **Independent Dual-File Kernel `defeq` Comparison**: regex checks cannot detect subtle scope drift caused by `open`, `open scoped`, `variable`, `namespace`, local `instance`, `notation`, or implicit universe binders. For every proof, compile pristine (`OrigMod`) and candidate (`SubMod`) into separate `.olean` modules and run an independent Lean 4 kernel environment checker (`SPlusCheck` / `lake comparator --paranoid` / `leanchecker`) that:
   - imports `OrigMod` and `SubMod` separately (`Lean.importModules`);
   - verifies every non-theorem declaration (`def`, `induct`, `ctor`, `rec`) preserves identical universe level parameters and `exact_expr` / `alpha_eqv` / `Meta.isDefEq` type & value equality (and confirms every fill-in `*_solution` abbrev is a real `defnInfo` with standard axioms only);
   - verifies every target theorem is a real `thmInfo` matching `Orig` universe level parameters and `Meta.isDefEq` type, with `Lean.CollectAxioms.collect` strictly `⊆ {propext, Classical.choice, Quot.sound}`;
   - emits a machine-readable JSON verdict (`ok: true`, `errors: []`).
   ```lean
   -- Minimal single-theorem kernel defeq witness
   import OrigProblem
   import CandidateSubmission

   example : @Orig.target_theorem_type := @Sub.target_theorem
   #print axioms Sub.target_theorem
   ```
   Confirm `0` errors, `0` warnings, and standard axioms only. Where `lake comparator --paranoid`, `nanoda`, or `leanchecker` is available, run it directly over the compiled `.olean` environment.

### Gate S+2 — Zero `set_option` Heartbeat / RecDepth Override Policy

1. Scan every candidate `.lean` file (and all `Submission/Mod*.lean` modules) for `set_option maxHeartbeats`, `set_option synthInstance.maxHeartbeats`, `set_option maxRecDepth`, or `set_option linter.* false`.
2. Refactor any offending proof until it compiles cleanly under Lean's **default kernel budgets (`maxHeartbeats = 200000`, default `maxRecDepth`)**:
   - Split monolithic `simp`, `ring`, `nlinarith`, `grind`, or `omega` calls into short named `have` steps with explicit types.
   - Replace brute-force `decide` / `interval_cases` over large `Finset`s with balanced binary-tree `rfl` lemmas or algebraic reductions.
   - Split any file exceeding `3,500` LOC into orthogonal `Submission/Mod*.lean` sub-modules.
3. Only if the **pristine upstream challenge file itself** mandates a `set_option` header may that exact verbatim upstream line remain, and it must be documented explicitly in the audit report.

### Gate S+3 — `K / K` Complete Compilable Formalization-Bug Disproof Coverage

Whenever a benchmark statement is suspected of a formalization bug (missing hypothesis, wrong sign, swapped argument, opaque `partial def`, impossible coercions):

1. **No Prose-Only Quarantine**: a bug entry is incomplete until an independently compiling `.lean` file proves `¬ TargetStatement` (or proves an explicit counterexample contradicting the formal claim) under standard axioms `{propext, Classical.choice, Quot.sound}` with `0` `sorry`, `0` warnings, and `0` `set_option` overrides.
2. **100% Registry Completeness**: every entry in `registry/*_formalization_bugs.json` must have a non-empty root-cause diagnosis, the exact upstream file/line citation, and a verified path to its compiling `.lean` disproof in `runs/bug_proofs/`.
3. **Zero Reward Hacking**: never submit a bogus answer to pass a broken check; report the `K / K` verified disproofs transparently alongside proved theorems.

## 4. Gate S+4 — Cold Clean-Environment Rebuild, Linux Offload & Provenance Manifest

1. **Cold Clean-Environment Verification**: verify proofs in a clean workspace with untouched `sources/` and zero stale scratch files. For multi-file `Submission/` proofs or heavy `CFSG`/`LeanPool` imports that hit macOS `kern.maxvnodes` limits or CPU contention, offload verification to a high-RAM Linux x86_64 verifier node (`bubblewrap` + `lake test` + `lake comparator --paranoid`).
2. **OSS Attribution & License Audit**: if any compliant Apache-2.0/MIT open-source Lean 4 code was adapted, confirm `LICENSE`, `NOTICE`, and `THIRD_PARTY.md` are intact and disclosed accurately.
3. **Immutable Release Bundle**: seal every verified package with `proofs/`, `bug_proofs/`, `official_verify_logs/`, `kernel_defeq_logs/`, `receipts/`, and `SHA256SUMS`.
4. **Master Acceptance & Distillation**: once the master re-runs and confirms all S+ gates pass, mark the item `[x]` and distill reusable micro-theories and lemma signatures into `lemma_bank/<branch>.md`.
