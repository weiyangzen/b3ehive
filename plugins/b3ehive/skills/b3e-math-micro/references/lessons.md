# `b3e-math-micro` Lessons

1. **Compile `Spec.lean` to `0` errors before heavy leaf work**: freezing intermediate interfaces first eliminates downstream signature mismatches across `10k–150k` LOC proofs.
2. **Keep every file `800–3,500` LOC**: monolithic `15k+` LOC files blow up compile times and context windows; orthogonal modules with frozen `.olean` artifacts keep incremental checks under `10s`.
3. **Never ship `A+` when `S+` takes 20 minutes**: running the official unmodified board verifier, a dual-file Lean kernel `defeq` comparator, stripping residual `set_option maxHeartbeats`/`maxRecDepth`, and compiling `K / K` formalization-bug `.lean` disproofs removes every reviewer objection.
4. **Beware `Classical.choose` on fill-in-the-blank tasks**: constructive answer targets (`*_solution`) require explicit closed-form or computable witnesses, never non-constructive existence wrappers.
5. **Never use `native_decide` for witness certification**: external `C++ -O3`/SAT discovery paired with pure kernel `decide` or binary-tree `rfl` keeps `#print axioms` strictly standard.
6. **Subdivide stalled leaves instead of inflating heartbeats**: a timeout at `200000` heartbeats almost always reflects an over-broad tactic step or an unsplit module, not an inherent kernel limitation.
