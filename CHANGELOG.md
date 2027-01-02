# Changelog

## 3.5.1 — 2027-01-02

- **Post-Training-Ready Harbor 1.0 & Lossless ATIF v2 Upgrade (`scripts/harbor_recorder.py`, `core/harbor.md`, `docs/harbor{,.zh-CN}.md`)**:
  - **Official Sectioned Harbor 1.0 `task.toml`**: every materialized capsule emits `version = "1.0"` with `[metadata]`, `[agent]`, `[environment]`, and `[verifier]` blocks (enforced by `harbor validate`), plus problem-granularity `record-item` flags (`--task-kind`, `--dockerfile-file`, `--cpus`, `--memory`, `--storage-size`, `--verifier-timeout-sec`).
  - **Lossless Multi-Platform ATIF v2 Normalization**: `record-session` preserves `raw_transcript.jsonl` byte-identically while normalizing Antigravity (`created_at`, `thinking`, `MODEL`, `type: GENERIC` tool outputs, JSON-stringified arguments, top-level token counts), Codex rollout JSONL (`response_item`, `function_call`, `function_call_output`, `reasoning`), and OpenAI JSONL into strict ATIF (`source ∈ {system,user,agent}`, `reasoning_content`, structured `tool_calls`, paired `observation.results`, and `prompt`/`completion`/`cached` token metrics).
  - **Strict Post-Training Gate & Direct SFT Export**: added `bin/b3ehive harbor validate --strict-posttrain` (rejects placeholder `README.txt` workspaces and stub `solve.sh`/`test.sh` scaffolds in accepted capsules) and `bin/b3ehive harbor export-sft` (exports filtered, path-sanitized OpenAI Chat/Tool-Call SFT JSONL with `--exclude-task-kind`, `--min-reward`, and `--mask-path-prefix`).
  - Expanded `tests/test_harbor.py` to cover lossless Antigravity + Codex ATIF normalization, sectioned Harbor 1.0 `task.toml`, `--strict-posttrain`, and `export-sft` filtering/masking; synced `core/harbor.md` across all 7 skills and `plugins/b3ehive/`.

## 3.5.0 — 2026-12-30

- **Optional Normative Harbor Recording & DAG-Hole Reconstruction (`B3_HARBOR=on|off`, default `on`)**:
  - New shared contract `core/harbor.md` synced into all 7 skills (`references/harbor.md`) and enforced by `scripts/sync_core.sh`, `scripts/lint_skills.py`, and `scripts/validate_execution_transport.sh`.
  - New zero-dependency CLI engine `scripts/harbor_recorder.py` (`bin/b3ehive harbor <prompt-storage|init|record-session|record-item|audit-holes|materialize|validate|archive|status>`):
    - **Rule 0**: switchable (default `on`), fails closed (exit `3`) with a structured user prompt if cold-storage target (`local` | `cf` Cloudflare R2 | `ssh` remote host | `off`) is not confirmed for an independent task.
    - **Rule 1**: enforces an independent standalone Harbor directory outside repo roots and source trees.
    - **Rule 2**: freezes immutable `blueprint/original_blueprint.md`, `dag.json`, `raw_prompt.md`, and append-only verbatim `rawsessions/<session_id>/raw_transcript.jsonl` + `atif_v2.json`.
    - **Rule 3**: links parent agents, subagents (`parent_session_id`), workspace baselines, receipts, and `inspiration_links.json` under `items/<item_id>/`.
    - **Rule 4**: detects 5 classes of DAG task holes (`cross_branch_inspiration`, `missing_item_session`, `unmet_dependency_capsule`, `orphan_session`, `missing_replay_surface`) and reconstructs spoiler-free Harbor 1.0 capsules (`capsules/<item_id>/`), `blueprint/dag_augmented.json`, read-only `/app/context/`, causally stitched `ATIF-v2` trajectories, `SHA256SUMS`, and `local`/`cf`/`ssh` cold-storage archives without mutating `original_blueprint.md` or `rawsessions/`.
- **Unified Multi-Round RSI & Macro-NGP (`6:3:1`) + PERFITRSI v0.13.0 + Ring-0 RaisinLang Kernel**:
  - Elegantly merged `ngp-boost` and recursive self-improvement (`rsi`) into one switchable multi-round state machine (`optimization-cron-builder/scripts/optimization_modes.py`, `references/rsi-mode.md`, `references/ngp-boost-mode.md`):
    - **Macro-NGP `6 good / 3 bad / 1 weird` (`B3_MACRO_NGP=on|off`)**: scales exploration to 6 diverse good lanes, 3 orthogonal bad/sentinel/repulsion anchors, and 1 grace-protected weird lane, paired with **MAD-guarded Huberized robust advantage (`[-3.5, +3.5]`)** immune to extreme single-probe outliers. Legacy Micro `3:1:1` remains switch-compatible.
    - **PERFITRSI v0.13.0 Fusion (`B3_RSI_GATE=on|off`, `B3_EXACT_EARLY_STOP=on|off`)**: adds `rsi-init`, `rsi-plan`, `rsi-step`, `rsi-gate` (exact mode-scaled binomial upper tail, Clopper-Pearson Bonferroni 95% paired CI, paired Hoeffding bound, telescoping $\alpha/(i(i+1))$ spending, protected-group/cost/latency guards), `rsi-screen` (exact zero-loss `(required, control)` early-stopping screen with cross-round `SessionHistory` cache), `rsi-study-lock` (single-unblind holdout confirmation lock), Law-7 `--instrument-cadence K`, `evals/rsi_gate_check.py`, `templates/perfitrsi-policy.json`, and `looper-cron-builder/references/substrate-perfitrsi.md`.
    - **Ring-0 RaisinLang Kernel (`B3_RAISIN_ENGINE=auto|raisin|python|off`)**: added zero-import, zero-libc, zero-syscall `formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn` (12 embedded `RaisinTT` theorems, native Apple Silicon Mach-O `.dylib` / Linux x86-64 ELF `.so` compilation via `raisin-arm64`/`raisin`), Python `ctypes` bridge (`raisin_bridge.py`) with bit-equivalent stdlib mirror (`1.39e-17` verified max abs diff), and `bin/b3ehive verify-raisin` (`scripts/verify_raisin.sh`, wired into `scripts/check_all.sh`).
- **Reorganized Documentation & Tests**:
  - Reorganized `README.md` and `README.zh-CN.md` end to end for `v3.5.0`; added paired guides `docs/harbor{,.zh-CN}.md` and `docs/rsi-and-macro-ngp{,.zh-CN}.md`; retained upstream research dossier `docs/research/perfitrsi_runtime_and_statistical_gate_research.md`.
  - Added `tests/test_harbor.py`, `tests/test_rsi_ngp_raisin.py`, and 3 new policy eval scenarios (`execution-8`, `optimization-12`, `optimization-13`) in `evals/scenarios.json` (`77` total unit tests passing).

## Bundled Companion Skills (`b3e-math`) — 2026-12-27

- Added two bundled Lean 4 formal-math companion skills 100% compatible with
  `b3ehive` `core v2` and `loop v2`:
  - **`b3e-math-macro`**: cross-board `T1–T7` direction clustering, AST-based
    `CatCore` morphism-equivalence compression, lemma foundation-degree
    ordering, empirical `D0–D4` tractability grading with Anti-False-Negative
    gate, single unified `M`-slot scheduling with configurable priority
    sequences (`cost-first`, `harvest-first`, `sota-rank1`), continuous
    escalation (plus KV-cache-preserving single-tier option), live `lemma_bank/`
    canon distillation, and master S+ audit export.
  - **`b3e-math-micro`**: Contract-First multi-file recursive trees
    (`Submission.lean ≤ 200L`, frozen `Spec.lean`, `800–3,500L` leaf modules
    with `.olean` freeze and recursive subdivision), `CatCore` concrete
    micro-theories, `C++ -O3`/SAT witness discovery to pure kernel
    `decide`/`rfl`, leaf-isolated escalation (`SKELETON_OK` /
    `LOW_ERR_0_SORRY`) with NGP `3+1+1` probing, and the full **S+
    Zero-Controversy Completion & Verification Protocol** (official unmodified
    verifier + dual-file Lean kernel `defeq` comparator, `0 set_option` default
    heartbeat/recDepth compliance, `K / K` compilable formalization-bug
    disproofs, cold clean-environment rebuild, and `SHA256SUMS` provenance).
- Wired `b3e-math-macro` and `b3e-math-micro` into `scripts/sync_core.sh`,
  `scripts/sync_loop.sh`, `scripts/sync_codex_plugin.sh`,
  `scripts/lint_skills.py`, `scripts/install_skills.sh`,
  `scripts/validate_agent_platforms.sh`, `scripts/check_all.sh`, `bin/b3ehive`,
  `package.json`, `plugins/b3ehive/`, and unit tests (`tests/test_lint.py`,
  `tests/test_platforms.py`).
- Refreshed `README.md`, `README.zh-CN.md`, and paired documentation to present
  the five core orchestration skills alongside the two bundled `b3e-math`
  companion skills cleanly.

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
  `core/substrate-cron.md`, `config.yaml`, `package.json`,
  `plugins/b3ehive/plugin.json` (native Antigravity plugin manifest), and
  `tests/test_platforms.py`.
- Added unit tests (`tests/test_optimization_modes.py`, `tests/test_platforms.py`),
  eval scenarios (`optimization-5`..`optimization-8` in `evals/scenarios.json`),
  synced Codex/Antigravity plugin, and bilingual docs (`README`,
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
- Updated templates, docs, skills, Codex plugin, and unit tests to 3.1.0.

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
- All five skills, Codex plugin, templates, docs, evals, and
  package move to 3.0.0.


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
