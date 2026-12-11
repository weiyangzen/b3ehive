# Rubric Scoring and Migration

[中文](rubric.zh-CN.md) · [Mode 2 protocol](../optimization-cron-builder/references/rubric-mode.md)

Use **linear** scoring if one gain can offset a loss elsewhere. Use **`well-v1`**
if the largest remaining gaps matter more. Use a **veto** for a requirement
that must never fail. A scoring formula cannot replace a veto.

## Try the same grades under both formulas

Run these commands from the repository root. The two examples use synthetic
review evidence. They demonstrate arithmetic, not acceptance. You can also
open [the calculator](rubric-well.html) locally to change weights and grades.

```bash
sample=examples/rubric
bin/b3ehive optimize rubric-validate --rubric "$sample/well.json"
```

Check the digest against this example's frozen value before scoring. In a
real run the master saves the original value outside the worker's workspace.
Do not recompute it from each incoming rubric.

```bash
pin=a934be190bed0832155f6372ec9b1960c5ccd16bab92b7ff5aaaea7fa644b7f7
bin/b3ehive optimize rubric-score --rubric "$sample/well.json" \
  --grades "$sample/split.json" --round 0 --expected-sha "$pin"
bin/b3ehive optimize rubric-score --rubric "$sample/well.json" \
  --grades "$sample/balanced.json" --round 1 --expected-sha "$pin" --best-score 29.2893
```

| Setup / recovery | `linear_score` | `potential` | `weighted_score` |
|---|---:|---:|---:|
| good / poor | 50 | 0.5 | 29.2893 |
| mid / mid | 50 | 0.25 | 50 |

## How scoring works

Normalize each grade to `u = (value − poor) / (good − poor)`. The default
values are 0, 0.5 and 1. Only positive finite weights are valid.

- Linear: `100 × Σ(w × u) / Σw`.
- `well-v1`: `Φ = Σ(w × (1 − u)²) / Σw`, then `100 × (1 − √Φ)`.

With weighted mean `μ`, the potential is `(1 − μ)² + weighted variance`.
At the same mean, a less balanced result scores lower. Equal grades keep
their linear score. Axis scores use the same formula inside each group.
Do not average axis scores to reconstruct the total.

Repair failed vetoes first. Then rank by the unrounded weighted gap for
linear scoring or the weighted squared gap for `well-v1`. A 70%-weight
`mid` has loss 0.175. A 30%-weight `poor` has loss 0.30 and comes first.
This assumes equal cost to fix each gap completely.

## Move a v3.2 run to v3.3

1. Keep the old rubric, evidence and ledger. Omit `scoring` to retain linear
   scoring. For the new formula set `"scoring": "well-v1"` in a separate
   rubric or Cartesian axes file **before** validation. Check `scoring` in
   the output: older helpers can ignore this field.
2. Replay the same historical evidence under each digest. If evidence is
   unavailable, run the checks again. Inspect changes in rank. Recalibrate
   the target: with all other grades good, a poor item of weight 1% already
   lowers the well score to 90. Freeze the final target and replay the baseline.
3. Use `--expected-sha` and a new `--ledger` file for each full digest.
   A short legacy hash is insufficient. Only linear runs may use a trusted
   `rubric_sha256` in the grades file instead. All supplied pins must agree.
4. Supply `--best-score` after the baseline. Use the highest master-verified
   four-decimal score under this digest, not the last attempt or the linear
   diagnostic. The CLI cannot establish the origin of a number.
5. Provide one grade per criterion. Unsupported `good` or `mid` becomes
   `poor`. A failed veto overrides a guard regression. Either blocks acceptance.
   Log and revert ties and losses. `keep` still requires the master to rerun
   gates and verify independent review evidence. The CLI checks for text,
   not whether the citation is true.
