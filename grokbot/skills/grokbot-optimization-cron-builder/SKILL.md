---
name: grokbot-optimization-cron-builder
description: Grokbot only. Subagents run only as claude --dangerously-skip-permissions. Improves a system in measured, design, open self-grill, NGP-Boost non-greedy probing (size-Z zoo), weighted rubric, or post-hoc blind-review mode. Use for benchmarks, architecture, or iterative quality rounds. 性能优化、自检、NGP探索、加权Rubric、盲审。
---

# Optimization (grokbot)

## Grokbot Gate

Grokbot build of `optimization-cron-builder`, b3ehive 3.2.0.
This section overrides every runner, platform, transport, and subagent rule in
this skill and in its references.

Load:

- Only grokbot loads this skill. Grokbot installs it with the command below
  and names the subagent runtime explicitly:
  `unzip grokbot-optimization-cron-builder-skill.zip -d ~/.claude/skills/`
- Any other host stops here and loads nothing from this directory: Claude Code,
  a `claude` subagent that grokbot started, Codex, Cursor, Grok Build without
  grokbot, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP. Those hosts
  use the base skill `optimization-cron-builder` instead.

Subagent runtime:

- Every subagent call uses only `claude --dangerously-skip-permissions` as its
  agent runtime. This covers workers, reviewers, verifiers, voters, repair
  generations, nested runs, and in-session subagents.
- Runner template, also the value of `B3EHIVE_AGENT_RUNNER`, with
  `B3EHIVE_AGENT_PLATFORM=claude`:

  ```bash
  claude -p --dangerously-skip-permissions \
    --model "${CLAUDE_MODEL:-sonnet}" --effort "${CLAUDE_EFFORT:-max}" \
    --add-dir "{workspace}" < "{prompt_file}" > "{output_file}"
  ```

- No other runtime: no Grok subagent or task tool, no `grok`, `codex`, Cursor,
  opencode, OpenClaw, Hermes, Antigravity (`agy`), Pi (`pi`), or OMP (`omp`)
  worker, no Codex TUI transport, and no `--permission-mode` flag. Where the
  body or a reference names another runner, read this runtime.
- A runner that does not start with `claude -p --dangerously-skip-permissions`
  fails closed with its value. A missing `claude` binary stops the run with
  `user_action_required`; there is no fallback.
- The flag removes every permission check, so the task root is the only fence.
  `--add-dir` names the claim workspace only, never the canonical checkout or
  `$HOME`. Each subagent still counts against every cap and lease.
- Each subagent prompt states its role and tells it not to load any
  `grokbot-*` skill.
- Validate-only output prints `platform=claude`,
  `runtime=claude --dangerously-skip-permissions`, and the resolved runner.

For a user-facing choice guide, read `docs/skill-selection.md`. Choose the mode
that matches the verification surface: a benchmark contract, a design
philosophy, open-ended self-grill rounds, non-greedy probing over a candidate
zoo, a frozen weighted rubric, or deferred post-hoc blind review.

core v2 · loop v2; every mode binds a frozen oracle or review protocol and keeps
the ratchet. Read `references/core.md` and `references/loop.md` first; this body
adds only optimization rules.

## Modes

| Mode | Pattern | Input | Output |
|---|---|---|---|
| `measured` | Serial benchmark ratchet | objective and frozen oracle contract | accepted changes, paired before/after receipts, `hypotheses.tsv` |
| `design` | Architecture research (`Stage_*_AR`) | design philosophy and stage blueprint | `Stage_*_AR_Blueprint.md` and one research doc per item |
| `open` | Mode 1 — open-ended self-grill (`N` rounds) | target repo, non-regression gate, round cap `N` | `open_rounds.tsv`, appended blueprint items, verified fixes |
| `ngp-boost` | Mode 1.X — Non-Greedy Probing Boost (`N` rounds, zoo `Z`) | target repo, disjoint scout oracle, `N`, zoo cap `Z` | `ngp_zoo_state.json`, `ngp_zoo_ledger.tsv`, promoted best fix |
| `rubric` | Mode 2 — closed-loop weighted rubric (`N` rounds) | frozen weighted `rubric.json` (optional Cartesian axes), `N` | `rubric_scores.tsv` (`good`/`mid`/`poor` per criterion), verified fixes |
| `blind-review` | Mode 3 — deferred post-hoc blind review on Mode 1 | Mode 1 inputs plus independent reviewer protocol | sealed round snapshots, `blind_selection.json`, master-verified winner |

Decide the mode before work starts and record a `DECIDE` line when more than one
mode could apply.

## Mode 1: Open-Ended Optimization (`open`)

Repeat `self-grill -> patch blueprint -> fix -> verify` for `r = 1..N`:

1. Freeze baseline `round_0` tree SHA and run the non-regression gate.
2. Self-grill the live repository and raw receipts from a hostile user view;
   cite `path:line` or a reproduction for every finding (`blocker`/`major`/`minor`).
3. Minor-append findings as scoped blueprint items with `owned_paths` and
   `oracle`; never edit or weaken accepted `[x]` items.
4. Implement fixes in an isolated workspace, run item and non-regression gates,
   and submit receipts.
5. The master re-runs gates on fresh inputs, accepts verified progress, or
   reverts regressions. Log every round in `open_rounds.tsv`.

Stop on `rounds_exhausted` (`r == N`), `zero_new_findings`, `budget_spent`, or
three stalled rounds. Detail: `references/open-and-blind-mode.md`.

## Mode 1.X: Non-Greedy Probing Boost (`ngp-boost`)

Extend Mode 1 with Non-Greedy Probing (`NGP`) over a bounded candidate pool
(`zoo`) of size `Z` across `N` rounds:

1. Initialize `ngp_zoo_state.json` (`zoo_size = Z`) with `optimization_modes.py ngp-init`.
2. Self-grill the current leader and zoo survivors to surface probing directions.
3. Plan each round's `3-good / 1-bad / 1-weird` probing batch (`ngp-plan`,
   scaled cleanly within `Z`):
   - **3 `good` (`3x` accelerate)**: apply `step_mult = 3.0` exploitation,
     winner recombination, and contrastive extrapolation (`winners - losers`)
     along verified positive-advantage mechanisms.
   - **1 `bad` (inhibit)**: suppress known-weak or overshooting directions
     (`step_mult <= 0.35`), record them in the inhibition ledger, and use them
     as contrastive repulsion anchors; never retry an inhibited lineage without
     new evidence.
   - **1 `weird` (bounded trial + grace)**: test one high-mechanism-distance or
     initially subprime hypothesis protected by `grace_rounds` immunity while
     non-catastrophic; promote it to `good` on `subprime_overtake`.
4. Evaluate all probes on a disjoint scout oracle, compute group-relative
   advantage `A_m`, prune to `<= Z` (`ngp-update`) with elitism plus reserved
   weird/diversity protection, then patch the blueprint and fix cleanly.
5. After round `N`, re-run `oracle.full` on fresh inputs across surviving
   leaders; the master accepts only the verified winner. Detail: `references/ngp-boost-mode.md`.

## Mode 2: Closed-Loop Weighted Rubric (`rubric`)

Optimize against a frozen weighted rubric across `N` rounds:

1. Freeze `rubric.json` before round 1 (`rubric-cartesian` for orthogonal axis
   products with explicit `excluded_cells`, then `rubric-validate` to lock
   `rubric_sha256`). Each criterion sets positive `weight`, `check_type`
   (`gate` when automatable, else `review`), optional `veto`, and observable
   `good` / `mid` / `poor` (`好` / `中` / `差`) anchors.
2. Each round `r = 1..N`, target highest weighted regret (`w_i * (1 - val_i)`),
   implement fixes in an isolated workspace, and grade every criterion as
   `good`, `mid`, or `poor` with cited evidence (`rubric-score`).
3. Missing evidence downgrades `good`/`mid` to `poor`. Any `veto` criterion
   graded `poor` blocks acceptance (`veto_rejected`) regardless of total score.
4. Append every round to `rubric_scores.tsv`. Keep a round only when
   `score(r) > best_score`, zero vetoes fail, and fresh master re-runs pass.
   Detail: `references/rubric-mode.md`.

## Mode 3: Post-Hoc Blind-Review Optimization (`blind-review`)

Run Mode 1 (`open`) to completion before launching independent review:

1. **Phase A (Open rounds `1..N`)**: execute `open` mode and seal each round's
   immutable snapshot, diff, and raw oracle receipt (`round_0..round_N`) into
   `rounds_manifest.json`. Launch zero blind reviewers during Phase A.
2. **Phase B (Deferred blind review)**: only after `open_phase_complete: true`,
   run `blind-seal` to shuffle rounds into opaque ids (`cand_01..cand_K`) while
   stripping round numbers, timestamps, and self-grill prose.
3. Fresh, read-only, non-author reviewers (prefer a different model family)
   judge every anonymized snapshot from repository evidence and raw receipts.
   Self-votes are void.
4. Run `blind-unseal` to disqualify failed or regressed rounds, reveal true
   round numbers, and flag `over_optimization_detected` if an earlier round
   `k < N` beats round `N`. The master checks out the winning snapshot, re-runs
   `oracle.full` on fresh inputs, and accepts `[x]`. Detail: `references/open-and-blind-mode.md`.

## Measured Mode & Design Mode

- **`measured`**: freeze the oracle contract, profile the baseline with bound
  instruments (`instruments.tsv`), run serial paired alternating trials
  (`ABBA`/`BAAB`, `B3_STATS=on`, interval excludes zero), log `hypotheses.tsv`,
  and re-measure on fresh inputs. Use parallel `lanes` only for one comparison
  round of independent hypotheses. Detail: `references/measured-mode.md`.
- **`design`**: capture one stable design philosophy, generate one
  `Docs/Stage_*_AR_Blueprint.md` (`<= 100` items; classify multi-layer modules
  as `keep`/`rebuild` and apply `k + M + N < M * N`), and write one scoped
  research doc per item under `Docs/researches/Stage_*_AR/`. Product code stays
  downstream. Detail: `references/design-mode.md`.

## Instruments

- Bind profilers, analyzers, and domain packs in `instruments.tsv` with a probe
  command; a failed probe means the instrument is absent.
- Carry a diagnosis playbook per instrument (`signals -> cause -> first fix ->
  deeper fixes -> exceptions`) and cite measured values behind each hypothesis.

## Validation

- `open`: clean baseline `round_0`, evidence-backed findings, minor-append
  blueprint preserving `[x]`, `open_rounds.tsv` complete.
- `ngp-boost`: `len(pool) <= Z`, `3-good / 1-bad / 1-weird` ledger recorded,
  inhibited lineages blocked without new evidence, fresh `oracle.full` finalize.
- `rubric`: `rubric_sha256` unchanged across rounds, evidence attached to every
  `good`/`mid` grade, veto gates enforced, `rubric_scores.tsv` complete.
- `blind-review`: `blind-seal` runs only after `open_phase_complete: true`,
  zero self-votes, winning round verified by fresh master `oracle.full` re-run.
- `measured` / `design`: baseline reproduces with fresh receipts and full
  hypothesis ledger; AR blueprint `<= 100` items with one scoped doc per item.
- Generated shell passes `bash -n`; the cron space guard passes.

## References

- `references/core.md`, `references/loop.md`: shared laws and loop
- `references/open-and-blind-mode.md`: Mode 1 (`open`) and Mode 3 (`blind-review`)
- `references/ngp-boost-mode.md`: Mode 1.X (`ngp-boost`, 3-good/1-bad/1-weird, zoo `Z`)
- `references/rubric-mode.md`: Mode 2 (`rubric`, Cartesian weighted grid, `good`/`mid`/`poor`)
- `references/measured-mode.md`: oracle contract, ledgers, statistics, instruments
- `references/design-mode.md`: AR blueprint, research docs, repair
- `references/substrate-cron.md`: cron, runners, disk guards
- `references/lessons.md`: version history and migrated rules
