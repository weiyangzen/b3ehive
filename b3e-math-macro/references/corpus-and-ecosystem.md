# Corpus Normalization, Ecosystem Compliance & Master S+ Export

This reference governs Phase 0 and Phase 3 of `b3e-math-macro`.

## 1. Phase 0 — Zero-Contamination & Per-Board Submission Contracts

1. **Isolated Per-Board Contracts From Second 1**:
   - Keep upstream benchmark checkouts strictly read-only under `sources/<board>/`.
   - Maintain one isolated submission directory `submissions/<board>/` per benchmark matching its exact `lean-toolchain`, directory hierarchy, naming rules, and official verifier contract.
2. **Answer-Free & Zero-Contamination Mode (`with_boolean_answer`)**:
   - Strip informal proofs, solution hints, grading rubrics, short-answer keys, and prove/disprove ground-truth labels before problem registration.
   - Never inspect public leaderboard answer files or leaked solution traces during proving.
3. **Sequential Toolchain Warmup & Fast Symbol Index**:
   - Warm each official Mathlib cache sequentially (one toolchain at a time to avoid cache-host throttling) and confirm a `rc=0` smoke compile.
   - Build a local declaration index over `.olean` exports (`<50ms` regex search across Mathlib, allowed libraries, and the campaign's own distilled lemma bank) so workers look up exact API names instead of guessing.

## 2. Official Allowed Dependencies & Compliant OSS Ecosystem

Before proving a hard theorem from scratch, check rule-compliant reuse channels:

1. **Official Board Dependencies**: inspect `solution-dependencies.json` / `lakefile.toml` (for example, `CFSG`, `Comparator`, `LeanPool` sorry-free Apache-2.0/MIT projects, or `Stacks` modules when permitted by the board's rules).
2. **Compliant Open-Source Attribution**: when adapting Apache-2.0 or MIT open-source Lean 4 libraries/proofs into a submission (where allowed by benchmark rules):
   - Preserve verbatim upstream `LICENSE`, `NOTICE`, and a explicit `THIRD_PARTY.md` attribution manifest.
   - Disclose all adapted dependencies truthfully in submission metadata.
   - Never touch private, leaked, or license-incompatible repositories.

## 3. Phase 3 — Live Distillation, Bug Quarantine & Master S+ Audit

### 3.1 Continuous Lemma-Bank Canon Distillation
- Periodically distill newly accepted proofs into `lemma_bank/<branch>.md` (reusable lemma signatures, tactic recipes, concrete micro-theory patterns) and `domain_cards/<toolchain>_<branch>.md`.
- Record toolchain version, source proof ID, and axiom check alongside every distilled entry, following `b3ehive`'s canon provenance discipline.
- Refresh the local fast symbol index after each distillation batch (for example, every `10` new accepted proofs).

### 3.2 Formalization-Bug Quarantine (`K / K` Disproof Mandate)
- Never reward-hack a broken benchmark statement (missing hypothesis, swapped arguments, opaque `partial def`, impossible universe constraint) and never quarantine a bug with informal prose alone.
- Every quarantined formalization bug must have:
  1. An independently compiling `.lean` disproof or counterexample under standard axioms (`{propext, Classical.choice, Quot.sound}`), `0` `sorry`, `0` warnings, and `0` `set_option` overrides, archived in `runs/bug_proofs/`; AND
  2. A non-empty, structured root-cause entry in `registry/*_formalization_bugs.json`.
- Exclude verified formalization bugs from prover retry queues and attach their `.lean` disproofs when reporting results to benchmark maintainers.

### 3.3 Draft Harvesting & Zero-Load Re-Verification
- Periodically scan worker scratch directories to harvest partial outputs into clean handoff buckets (`SKELETON_OK` with `0` errors and `1–2` atomic leaf `sorry`s, or `LOW_ERR_0_SORRY` with `0` `sorry`s and `1–12` tactic errors) for fresh-context `b3e-math-micro` closing.
- Re-verify proofs that timed out solely under high CPU contention (`15–36` concurrent workers) in a low-load verification slot (`--timeout 600`) before declaring failure.

### 3.4 Independent Master S+ Audit & Export
- Only the master promotes a submission from `[_]` to `[x]`.
- Before releasing any board package, execute the full **S+ Zero-Controversy Completion & Verification Protocol** from the companion `b3e-math-micro` skill (official unmodified board verifier, independent dual-file Lean kernel `defeq` comparator, `0 set_option` default-budget compliance, `K / K` compilable bug disproofs, cold clean-environment rebuild, and `SHA256SUMS`).
- Package each board cleanly (`proofs + bug_proofs + official_verify_logs + kernel_defeq_logs + traces + SHA256SUMS`) and report cross-board/cross-system comparisons in **one unified Markdown table** (rows = systems/models, columns = metrics, independent per-column competition-ranked medals).
