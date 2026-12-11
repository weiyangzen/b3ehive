# Rubric Mode (Mode 2: Closed-Loop Weighted Rubric Optimization)

On-demand detail for Mode 2 (`rubric`). Mode 2 drives closed-ended iterative
improvement against a pre-designed, frozen, weighted rubric across `N` rounds
with discrete `good` / `mid` / `poor` (`好` / `中` / `差`) scoring. Follows
`core v2` and `loop v2`.

**No original pin → stop.** Recover the master's frozen digest before scoring.
A replacement's self-declared hash cannot authenticate the original rubric.

## Freezing The Rubric (Law 2: Oracle First)

Freeze `rubric.json` before round 1. Workers read it and never edit criteria,
weights, tier definitions, or veto flags.

### Cartesian Product Construction

When requirements span orthogonal dimensions (for example `Surface × Property`
such as `{CLI, API, Storage} × {Correctness, Latency, Ergonomics, Recovery}`),
define `axes.json` and generate the rubric mechanically:

```bash
bin/b3ehive optimize rubric-cartesian --axes axes.json --out rubric.json
bin/b3ehive optimize rubric-validate --rubric rubric.json
```

Rules for Cartesian rubrics:
- Keep axis sizes tight so every criterion remains auditable in one round.
- Drop inapplicable combinations explicitly via `excluded_cells` with a
  `DECIDE` rationale instead of leaving noisy placeholder cells.
- Cell weight defaults to the product of its axis weights unless overridden in
  `cell_overrides`. By default the helper normalizes weights to sum to 1
  before rounding. Use `normalize_weights: false` to retain relative weights.

### Criterion Schema

Each criterion in `rubric.json` declares:

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | stable criterion id (e.g. `R-001` or `api.recovery`) |
| `axis_tuple` | optional | Cartesian coordinate list when axis-generated |
| `weight` | yes | positive numeric weight (`> 0`) |
| `check_type` | yes | `gate` (programmatic command when one can exist) or `review` (non-author evidence protocol) |
| `oracle` | yes | gate command or written inspection check |
| `veto` | optional | `true` if `poor` blocks round acceptance regardless of total score |
| `anchors` | yes | observable definitions for `good`, `mid`, and `poor` |

Template: `templates/rubric.json`.

## Discrete Scoring (`good` / `mid` / `poor`)

Default numeric scale (customizable in `rubric.json` `grade_scale`):

| Grade | Chinese | Default Value | Requirement |
|---|---|---|---|
| `good` | 好 | `1.0` | Meets the `good` anchor with cited verifiable evidence and no open defects. |
| `mid` | 中 | `0.5` | Partially meets the criterion with cited evidence; minor gaps or untested edges remain. |
| `poor` | 差 | `0.0` | Fails the criterion, lacks verifiable evidence, or regresses. |

Default linear round score:

`u_i = (val(grade_i) - val(poor)) / (val(good) - val(poor))`

`score(r) = 100 * sum(w_i * u_i) / sum(w_i)`

### Opt-in quadratic well

Omit `scoring` for linear scores. Freeze `"scoring":"well-v1"` on the rubric
or Cartesian spec to penalize concentrated gaps. After evidence downgrades,
`loss_i = w_i * (1 - u_i)^2`, `potential = sum(loss_i) / sum(w_i)` and
`weighted_score = round(100 * (1 - sqrt(potential)), 4)`. Axis scores use the
same rule within each group. Rank failed vetoes first, then descending loss
before rounding. `linear_score` is diagnostic only. All acceptance guards hold.

Require the master's `--expected-sha`, a separate ledger per digest and a
replayed baseline. Compare only against the best master-verified four-decimal
score under that digest. First verify `scoring` in the receipt: older helpers
may silently score this input linearly.

### Evidence And Anti-Gaming Rules

1. **Rubric hash lock.** `rubric-score` verifies `rubric_sha256` against the
   frozen rubric on every round and fails closed on drift. The master stores the
   full digest from `rubric-validate` before any changes and passes it as
   `--expected-sha`. Only linear runs may use a trusted `grades.rubric_sha256`
   instead. All pins must agree. A rubric cannot pin itself.
2. **No evidence, no credit.** Every `good` or `mid` grade must include a
   non-empty string `evidence` (receipt path, command output digest or `path:line`).
   Missing or non-string evidence downgrades the grade to `poor`. The CLI checks
   presence, not truth; the master checks the citation against the raw result.
3. **Hard gates first.** Whenever a criterion has `check_type: "gate"`, its
   grade comes from running the gate command, never from prose self-assessment.
4. **Non-author review.** Any `check_type: "review"` criterion is judged by a
   fresh, read-only, non-author reviewer inspecting the repository directly.
5. **Veto enforcement.** If any criterion marked `veto: true` scores `poor`,
   the round is recorded as `veto_rejected` and cannot be accepted even when
   the weighted sum beats `best_score`.

## Closed-Loop Round Procedure (`r = 1..N`)

1. **Prioritize regret.** Failed vetoes first, then descending `regret`:
   `w_i * (1 - u_i)` for linear or `loss_i` for `well-v1`.
2. **Execute.** Implement improvements against the targeted rubric items in an
   isolated workspace (minor-appending blueprint items when tracking multi-file
   work).
3. **Score and log.** Evaluate every criterion and run:

   ```bash
   bin/b3ehive optimize rubric-score \
     --rubric rubric.json \
     --grades round1_grades.json \
     --expected-sha "$FROZEN_SHA" \
     --round 1 \
     --best-score 62.5 \
     --ledger rubric_scores.tsv \
     --out round1_score.json
   ```

4. **Verify.** The master re-runs `gate` criteria on fresh inputs and checks
   `review` evidence. Preserve the ledger row even on rejection.
5. **Stop conditions.** `rounds_exhausted` (`r == N`), `target_score_reached`
   (e.g. `score >= target_score` with zero vetoes), `budget_spent`, or three
   consecutive stalled rounds.

## Ledger (`rubric_scores.tsv`)

Columns: `round`, `rubric_sha256`, `weighted_score`, `best_score_before`,
`delta`, `good_count`, `mid_count`, `poor_count`, `downgraded_missing_evidence`,
`veto_failed`, `decision`, `notes`.

### Mandatory decision order

Use the first matching row. After the initial baseline, always supply
`--best-score` = highest accepted score under the same full digest.

| Condition | Decision |
|---|---|
| Any veto graded poor | `veto_rejected` |
| Protected criterion regressed | `regressed_reverted` |
| Current score below best | `revert` |
| Current score equals best | `revert` (tie) |
| Current score above best | `keep` pending master verification |

**Never compare with the previous attempt.** If a run falls from 90 to 70
and recovers to 90, the improvement over the accepted best is zero. Record
the tie and revert, even if the request says to keep the latest result.
