# Changelog

## 3.3.0 — 2026-12-11

- Reduced five entry files from 9,047 to 2,304 `o200k_base` tokens. Shared core
  and loop rules load once per identical context. All six optimization modes
  still have separate instructions. See [evaluation methods](evals/README.md).
- Added opt-in `well-v1` scoring to direct and Cartesian rubrics. Receipts
  include potential, the linear comparison score and weighted axis scores.
  Default scoring stays linear. See the [worked example](docs/rubric.md).
- **Migration:** scoring needs an external full SHA-256. A trusted grades pin
  is sufficient only for linear runs. Pins must agree. Archive old short-hash
  ledgers; do not mix digests. Rebuild baselines when the formula changes.
- Reject invalid weights and scales. Downgrade missing or non-text evidence
  before veto, guard and strict four-decimal best-score checks.
- Require finite NGP scores and explicit boolean oracle results. Honor both
  catastrophe flags and the loss threshold, including during grace.
- Keep original paths and stop reasons in the private blind map. Each seal
  gets a new ID. Stage sanitized copies separately. Reject duplicate,
  unnamed and malformed votes and discard self-votes.
- Added reproducible two-model policy comparisons, exhaustive template
  scoring tests and a clean-build check for the Lean rejection test.

## 3.2.0 — 2026-12-10

- Major `optimization-cron-builder` upgrade adding four iterative optimization
  modes alongside existing `measured` and `design` modes:
  - **Mode 1 (`open`)**: open-ended `self-grill -> patch blueprint (minor-append) -> fix -> master re-run`
    loop for `N` rounds with `open_rounds.tsv` ledger (`references/open-and-blind-mode.md`).
  - **Mode 1.X (`ngp-boost`)**: open-ended Non-Greedy Probing Boost extending
    Mode 1 with a bounded candidate pool / zoo of size `Z` and a
    `3-good (3x accelerate) / 1-bad (inhibit & contrastive repulsion) / 1-weird (bounded trial + grace)`
    probing batch per round (`references/ngp-boost-mode.md`).
  - **Mode 2 (`rubric`)**: closed-loop optimization against a frozen weighted
    rubric (optionally generated from a Cartesian product of orthogonal axes
    with explicit `excluded_cells`), graded `good` / `mid` / `poor` (`好`/`中`/`差`)
    with mandatory evidence citations, `veto` gates, and per-round score
    trajectory tracking in `rubric_scores.tsv` (`references/rubric-mode.md`,
    `templates/rubric.json`).
  - **Mode 3 (`blind-review`)**: deferred post-hoc blind-review optimization on
    top of Mode 1 — runs all `N` open rounds untouched, seals every round's
    snapshot, and only after `open_phase_complete: true` anonymizes and runs
    independent non-author blind review across all rounds to pick the true
    winner and catch late-round over-optimization (`references/open-and-blind-mode.md`).
- Mechanical optimization engine (`optimization-cron-builder/scripts/optimization_modes.py`,
  wired into `bin/b3ehive optimize <ngp-init|ngp-plan|ngp-update|rubric-cartesian|rubric-validate|rubric-score|blind-seal|blind-unseal>`).
- First-class platform compatibility for **Antigravity (`agy`)**, **Pi (`pi`)**,
  and **OMP (`omp` / Oh My Pi)** across `scripts/install_skills.sh` (`--target antigravity|agy|pi|omp|all`,
  user roots `~/.gemini/config/skills`, `~/.pi/agent/skills`, `~/.omp/agent/skills`
  and project roots `.agents/skills`, `.pi/skills`, `.omp/skills`), `bin/b3ehive doctor`,
  `core/substrate-cron.md`, `config.yaml`, `core/grokbot-gate.md`, `package.json`,
  `plugins/b3ehive/plugin.json` (native Antigravity plugin manifest), and
  `tests/test_platforms.py`.
- Added unit tests (`tests/test_optimization_modes.py`, `tests/test_platforms.py`),
  eval scenarios (`optimization-5`..`optimization-8` in `evals/scenarios.json`),
  synced Codex/Antigravity plugin, grokbot builds, and bilingual docs (`README`,
  `docs/agent-platforms`, `docs/getting-started`, `docs/skill-selection`,
  `docs/concepts`).

## 3.1.0 — 2026-12-05

- Empirical LOC budgeting & anti-paper-budget gate (`budget_enforcement: "empirical"`,
  plus `--strict-budget` CLI override): closes the v3.0.0 loophole where an item
  could declare a paper `budget: loc<4800` on an unsplit 20k+ LOC monolith or
  300+ file 1:1 `learn` sweep and pass stack validation.
- New checked blueprint item fields in `execution-cron-builder/scripts/validate_blueprint_stack.py`:
  - `budget: loc<N>` becomes required (`0 < N <= default_budget_loc_cap`).
  - `est_loc: <N>` becomes required (`0 < est_loc <= budget_loc <= cap`).
  - `estimate_basis: <citation>` becomes required (must cite measured baseline
    LOC, file count, or concrete path anchor).
  - `source_files: <N>` becomes required on 1:1 `Docs/learn/` shards (excluding
    `canon/`), enforcing `source_files * min_loc_per_learn_file <= est_loc <= budget_loc`
    (default `min_loc_per_learn_file = 60`).
  - Scope-breadth monolith check rejects non-teardown / non-scaffolding items
    spanning `> max_owned_prefixes_per_item` (default `8`) distinct path prefixes.
- Lean 4 formal specification (`formal/b3elean/` & bundled `scripts/b3elean/`):
  extends `ItemNode` (`estLoc`, `hasEstimateBasis`) and `StackIR`
  (`requireEmpiricalBudget`), strengthening `ItemsBounded` and
  `checkItemsBounded_sound` to certify `0 < estLoc ≤ budgetLoc ≤ budgetCap`
  under empirical mode while staying backward-compatible with v3.0.0 `cap_only` IR.
- Read-only Gantt projection (`render_stack_gantt.py`): displays `Est / Budget`
  per item and total estimated LOC in the header.
- Updated templates, docs, skills, Codex plugin, grokbot set, and unit tests to 3.1.0.

## 3.0.0 — 2026-11-28

- Multi-layer blueprint stacks: support three-tier `master` / `platform` /
  `leaf` stacks via `blueprint_stack.json` (`templates/blueprint-stack.json`)
  and `execution-cron-builder/scripts/validate_blueprint_stack.py`
  (`bin/b3ehive validate stack | boundaries | export-ir`).
- Occam anti-Cartesian factoring: add `Factor` practice and `promote` verb in
  `core/core.md`, synced into all five skills. Target 2,000–5,000 LOC items
  directly and promote shared capabilities to `platform` only when `>= 2` real
  leaves share them and net compression beats abstraction overhead `k`
  (`k + M + N < M * N`). Enforces zero sibling imports (`leaf ↛ leaf`), zero
  reverse imports (`platform ↛ leaf`, `harvest: true` for upward extraction
  edges), and `O(N log N)` prefix-aware `dag_ordered` / `strict_disjoint` path
  non-interference.
- Lean 4 formal verification (`formal/b3elean/`, pinned `leanprover/lean4:v4.34.0`,
  zero Mathlib): pure `Init`-only specification (`Core.lean`) and kernel-proved
  soundness (`Soundness.lean`) covering global acyclicity (`topo_acyclic_sound`),
  antichain path non-interference (`dag_ordered_noninterference`), boundary and
  transitive acceptance safety (`checkBoundaries_sound`,
  `checkTransitiveAccepted_sound`, `master_only_acceptance`), Occam Rule-of-Two
  and compression bounds (`occam_no_gain_for_single_leaf`,
  `occam_factoring_strict_saving`), and Major Revision `keep` non-regression
  (`major_revision_non_regression`).
- Anti-gaming Lean runner (`execution-cron-builder/scripts/verify_lean.py`,
  `bin/b3ehive verify-lean stack | oracle | self-check`): compiled native
  `b3elean check`, kernel certificate emission (`--cert`, `StackCert.lean` via
  `rfl`), external `leanchecker`, read-only `Specs/` tamper guard, and strict
  standard-axiom allowlist (`{propext, Classical.choice, Quot.sound}` — rejects
  `sorryAx`, custom axioms, and `native_decide`).
- All five skills, Codex plugin, grokbot skill set, templates, docs, evals, and
  package move to 3.0.0.

## 2.3.1 — 2026-11-07

- grokbot: new grokbot-only skill set. Each of the five skills gets a
  `grokbot-<skill>` build, packed as `grokbot/grokbot-<skill>-skill.zip` for
  `unzip ... -d ~/.claude/skills/`.
- grokbot: every build opens with a gate. Only grokbot loads it; other hosts,
  `claude` subagents included, stop and use the base skill.
- grokbot: every subagent call uses only `claude --dangerously-skip-permissions`
  as its agent runtime. The runner template fixes `-p` and the flag, any other
  runner fails closed, and a missing `claude` stops with
  `user_action_required`. `references/substrate-cron.md` names only that
  runtime; Codex, Cursor, and other host adapters are dropped.
- `scripts/build_grokbot.py` builds the set reproducibly from the base skills,
  `core/grokbot-gate.md`, and `core/grokbot-runtime.md`; `--check` runs in
  `scripts/check_all.sh`.
- install: `scripts/install_skills.sh --target grokbot`; `bin/b3ehive sync`
  rebuilds the set and `bin/b3ehive doctor` checks installed `grokbot-*`
  copies.
- lint: grokbot gate, runtime, and dropped-adapter checks; 7 new unit tests.
- All five skills, the Codex plugin, and the package move to 2.3.1.

## 2.2.0 — 2026-10-16

- loop v2: closed result vocabulary (`validated_progress`, `repair_required`,
  `replan_required`, `user_action_required`, `wait`, `failed`); `repair_noop`
  counts as a stall; the ratchet compares against the best accepted state; two
  stalls open a replan obligation that only new evidence clears; direction
  (`grow`, `switch`, `verify`) with mechanism distance; one remediation per
  lineage; `observed_only` evidence; typed item closure.
- optimization: statistics rule (`B3_STATS`: paired alternating fresh-process
  trials, interval must exclude zero and clear the minimum effect) and
  experiment identity over the full toolchain closure.
- learn: experience ledger (`canon/lessons.tsv`, lesson and incident rows) with
  `scripts/find_lesson.py` for bounded search, activation by use-site recall,
  and separate `applied` and `helpful` records.
- compete: guard-set regressions (`REGRESSED:`), `OBSERVED_ONLY`, integrity
  suspicion (`SUSPECT:`) confirmed only by two channels, shadow mode for prompt
  and policy changes.
- execution: effect intent and readback with blocking on unknown, retry table by
  failure kind, revision fence at every admission, receipt fingerprint over
  untracked content.
- looper: `replan` before pause, novelty as secondary reward, no-spend closeouts.
- examples: RSI example prompt (`examples/rsi-prompt.md`).
- evals: four new scenarios; 10 new unit tests.

## 2.1.0 — 2026-10-08

- learn: `learn_depth=what|how|why` with per-glob `depth_map`. `how` lists the
  quality principles followed, each with evidence; `why` records driver,
  alternatives and why each is worse, tradeoff, significance, and a `V` or `I`
  level. Applies to understand, transform, translate, and canon.
- learn: `references/depth.md` and `scripts/check_depth.py`; `why` runs in loop
  shape `review`.
- evals: scenario `learn-4`.

## 2.0.0 — 2026-10-04

- One law (`core/core.md`), one loop (`looper-cron-builder/loop.md`), five skills.
- Oracle-first acceptance with receipts and fresh re-runs; blueprint grammar adds
  `oracle`, `tier`, `budget`, `canon`, and cross-blueprint dependencies.
- learn canon mode; optimization measured mode; looper as thin governance.
- compete selection fixed: oracle, blind review, votes without self-votes.
- Structure and lexicon lint, unit tests, behavior evals; install `--link`,
  version stamps, `b3ehive doctor`.
