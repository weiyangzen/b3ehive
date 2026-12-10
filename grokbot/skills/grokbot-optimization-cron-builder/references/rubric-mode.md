# Rubric Mode (Mode 2: Closed-Loop Weighted Rubric Optimization)

On-demand detail for Mode 2 (`rubric`). Mode 2 drives closed-ended iterative
improvement against a pre-designed, frozen, weighted rubric across `N` rounds
with discrete `good` / `mid` / `poor` (`好` / `中` / `差`) scoring. Follows
`core v2` and `loop v2`.

## Core Idea

Many engineering, agent, and product quality goals cannot be reduced to a
single scalar latency number, yet still have clear requirements that can be
pinned upfront. Rubric mode decomposes the goal into atomic weighted criteria
— optionally generated from a **Cartesian product** of orthogonal axes — and
turns subjective quality judgment into an auditable score trajectory across `N`
rounds.

```text
freeze weighted rubric.json (sha256 locked, optional Cartesian axes)
  -> round r = 1..N:
       select highest-regret criteria
       -> execute / patch blueprint -> fix (isolated workspace)
       -> grade every criterion: good | mid | poor (evidence required)
       -> compute weighted score + veto check + append rubric_scores.tsv
       -> master re-run & ratchet (keep iff score > best_score and zero vetoes)
```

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
  `cell_overrides`; normalized weights sum to `1.0` (or declared `total_weight`).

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

Weighted round score:

`score(r) = 100 * sum(w_i * val(grade_i)) / sum(w_i)`

### Evidence And Anti-Gaming Rules

1. **Rubric hash lock.** `rubric-score` verifies `rubric_sha256` against the
   frozen rubric on every round and fails closed on drift.
2. **No evidence, no credit.** Every `good` or `mid` grade must include a
   non-empty `evidence` citation (receipt path, command output digest, or
   `path:line`). Missing evidence mechanically downgrades the grade to `poor`.
3. **Hard gates first.** Whenever a criterion has `check_type: "gate"`, its
   grade comes from running the gate command, never from prose self-assessment.
4. **Non-author review.** Any `check_type: "review"` criterion is judged by a
   fresh, read-only, non-author reviewer inspecting the repository directly.
5. **Veto enforcement.** If any criterion marked `veto: true` scores `poor`,
   the round is recorded as `veto_rejected` and cannot be accepted even when
   the weighted sum beats `best_score`.

## Closed-Loop Round Procedure (`r = 1..N`)

1. **Prioritize regret.** Rank open criteria by weighted regret
   `w_i * (1 - val(grade_i))` (veto criteria first) to pick the round's focus.
2. **Execute.** Implement improvements against the targeted rubric items in an
   isolated workspace (minor-appending blueprint items when tracking multi-file
   work).
3. **Score and log.** Evaluate every criterion and run:

   ```bash
   bin/b3ehive optimize rubric-score \
     --rubric rubric.json \
     --grades round1_grades.json \
     --round 1 \
     --best-score 62.5 \
     --ledger rubric_scores.tsv \
     --out round1_score.json
   ```

4. **Master re-run and ratchet.** The master re-runs `gate` criteria on fresh
   inputs and verifies `review` evidence. Keep the round only if `veto_failed`
   is `false`, no protected `good` guard criterion regressed without `DECIDE`,
   and `score(r) > best_score`; otherwise revert and still preserve the row in
   `rubric_scores.tsv`.
5. **Stop conditions.** `rounds_exhausted` (`r == N`), `target_score_reached`
   (e.g. `score >= target_score` with zero vetoes), `budget_spent`, or three
   consecutive stalled rounds.

## Ledger (`rubric_scores.tsv`)

Columns: `round`, `rubric_sha256`, `weighted_score`, `best_score_before`,
`delta`, `good_count`, `mid_count`, `poor_count`, `downgraded_missing_evidence`,
`veto_failed`, `decision`, `notes`.
