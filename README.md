<div align="center">

# 🐝 b3ehive

**Disciplined multi-agent swarm orchestration with post-training-ready Harbor 1.0 archival, unified Macro-NGP + PERFITRSI + RaisinLang RSI, and Lean 4 formal verification.**  
**One law (`core v2`). One loop (`loop v2`). Master-only acceptance.**

[English](README.md) · [简体中文](README.zh-CN.md) · [Getting Started](docs/getting-started.md) · [Harbor Guide](docs/harbor.md) · [Unified RSI & Macro-NGP](docs/rsi-and-macro-ngp.md) · [Changelog](CHANGELOG.md)

[![Version: v3.5.1](https://img.shields.io/badge/Version-v3.5.1-brightgreen)](CHANGELOG.md)
[![Skills: 5 Core + 2 b3e-math](https://img.shields.io/badge/Skills-5%20Core%20%2B%202%20b3e--math-0ea5e9)](#4-skills-catalog)
[![Kernels: Lean 4.34 + RaisinLang](https://img.shields.io/badge/Kernels-Lean%204.34%20%2B%20RaisinLang-8b5cf6)](#7-formal-verification--benchmarks)
[![Harbor: Harbor 1.0 + ATIF v2](https://img.shields.io/badge/Harbor-Harbor%201.0%20%2B%20ATIF%20v2-f59e0b)](#6-normative-harbor-recording)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20No%20Claude)-crimson.svg)](LICENSE)

[What's New](#1-whats-new-in-v351) · [Quick Start](#2-quick-start) · [Architecture](#3-core-architecture) · [Skills](#4-skills-catalog) · [RSI & Macro-NGP](#5-unified-rsi--macro-ngp) · [Harbor](#6-normative-harbor-recording) · [Verification](#7-formal-verification--benchmarks) · [CLI & Gates](#8-cli-reference--quality-gates) · [Docs & Releases](#9-docs-layout--releases)

</div>

---

**b3ehive** organizes coding agents into a verifiable swarm across nine platforms (Codex, Cursor, Grok Build, opencode, OpenClaw, Hermes, Antigravity, Pi, and OMP). Five domain-agnostic core skills cover general engineering, and two bundled companion skills (`b3e-math-macro` and `b3e-math-micro`) apply the same contract to Lean 4 formal mathematics. Every skill obeys one law (`core v2`), shares one attempt loop (`loop v2`), records optional normative **Harbor 1.0** archives, and accepts only work that the master re-runs and verifies.

---

## 1. What's New in v3.5.1

| Pillar | Highlights | Switches & References |
|---|---|---|
| **Post-Training-Ready Harbor 1.0** | Default-on archival in a standalone directory with mandatory per-task cold-storage selection (`local` / `cf` / `ssh` / `off`), sectioned Harbor 1.0 `task.toml`, lossless Antigravity/Codex/OpenAI `ATIF v2` normalization, DAG-hole capsule reconstruction, `--strict-posttrain`, and `export-sft` JSONL export. | `B3_HARBOR=on\|off` · [§6](#6-normative-harbor-recording) · [docs/harbor.md](docs/harbor.md) |
| **Unified RSI & Macro-NGP (`6:3:1`)** | Merges `ngp-boost` and `rsi` into one switchable multi-round engine combining Macro-NGP `6:3:1` + MAD-guarded Huber advantage, PERFITRSI v0.13.0 exact statistical review gates / early stopping / holdout locking, and a Ring-0 RaisinLang (`.rsn`) native kernel. | `B3_MACRO_NGP` · `B3_RSI_GATE` · `B3_EXACT_EARLY_STOP` · `B3_RAISIN_ENGINE` · [§5](#5-unified-rsi--macro-ngp) · [docs/rsi-and-macro-ngp.md](docs/rsi-and-macro-ngp.md) |
| **Verified Engineering Baseline** | `78` unit & parity tests, `35` policy eval scenarios (`evals/rsi_gate_check.py`), `10` Lean 4.34 theorems, `12` `RaisinTT` theorems (`1.39e-17` native vs Python parity), `2.3k` entry tokens across the 5 core skills, and optional durable PERFITRSI `looper` substrate. | `bin/b3ehive check` · [§7](#7-formal-verification--benchmarks) · [§8](#8-cli-reference--quality-gates) |

---

## 2. Quick Start

1. **Install all 7 skills (5 core + 2 bundled `b3e-math`):**

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

Use `--link` to symlink every platform to your checkout so `git pull` updates all installs at once; omit `--link` to copy version-stamped directories checked by `bin/b3ehive doctor`.  
**Codex plugin:** `codex plugin marketplace add weiyangzen/b3ehive && codex plugin add b3ehive@b3ehive`.  
**Supported platforms (9):** Codex, Cursor, Grok Build, opencode, OpenClaw, Hermes, Antigravity (`agy` + native `plugins/b3ehive/plugin.json`), Pi, and OMP ([install paths & contracts](docs/agent-platforms.md)).

2. **Invoke a skill in your agent:**

```text
# Core engineering skills
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in rsi mode (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang) on this target.
Use looper-cron-builder when an external loop must govern shared budget or durable leases.

# Bundled Lean 4 formal-math skills
Use b3e-math-macro to cluster these Lean 4 benchmarks into one unified M-slot DAG with S+ master verification.
Use b3e-math-micro to decompose this frontier Lean 4 theorem into 800-3500L modules and verify it to S+ standard.
```

3. **Verify your local installation and repository gates:**

```bash
bin/b3ehive doctor && bin/b3ehive check
```

> **Skills vs. CLI:** Skills are agent instruction bundles loaded by your coding agent; there is no `b3ehive execution` or `b3ehive learn` shell command. The `bin/b3ehive` CLI runs the mechanical engines (`compete`, `optimize`, `harbor`, `validate`, `gantt`, `verify-lean`, `verify-raisin`, `doctor`, `sync`, `lint`, `check`).

---

## 3. Core Architecture

```text
core/core.md ─────────────── Seven Laws + Verb Lexicon ──┐
looper-cron-builder/loop.md ─── The Attempt Loop ────────┼── synced into all 7 skills
core/harbor.md ────────────── Normative Harbor Contract ─┘   (5 core + 2 bundled b3e-math)

SKILL.md     ── compact judgment entry (2.3k tokens across 5 core skills)
references/  ── flat playbooks loaded strictly on demand
scripts/     ── zero-dependency Python stdlib CLIs + Lean 4.34 & RaisinLang Ring-0 kernels
```

Prompts carry judgment. Generated artifacts and mechanical scripts enforce the rules.

### Seven Laws (`core v2`)

1. **One authority.** Keep one `blueprint` (`[ ]` open, `[_]` submitted, `[x]` accepted).
2. **Oracle first.** Freeze each item's `oracle` or review protocol before work starts.
3. **Cite before you claim.** Pull external facts from a pinned `canon` (`V` / `F` / `I`).
4. **Accept only what you re-run.** Verify `receipt` evidence, recomputed raw metrics, and fresh held-out inputs.
5. **Lease before you spend.** No reward accrues toward pause; only `looper` or the operator pauses a run.
6. **Isolate honestly.** Give each `worker` its own workspace and count every process and request.
7. **Observe instruments; change them apart.** Keep instrument edits reversible and verify them on frozen evals.

Verbs assign authority: a `worker` *claims* and *submits*; an `oracle` *measures*; a non-author reviewer *judges*; the `master` *accepts*, *rejects*, and *reverts*; `looper` *leases*, *pauses*, and *retires*. `scripts/lint_skills.py` blocks any other pairing.

### The Attempt Loop (`loop v2`)

```text
attempt ─ receipt ─ validated_progress | repair_required | replan_required
   ▲                │                    user_action_required | wait | failed
   │   two stalls: replan obligation, cleared only by new evidence
   │   three stalls: pause (resume requires both new budget and new strategy)
   └─ ratchet: keep only verified improvements over best accepted; else revert
```

Supported shapes: `single`, `relay` (alternating model families in fresh sessions), `review` (fresh read-only non-author reviewer), and `lanes` (parallel attempts selected by `compete`). Ablate with `B3_LOOP=full|single|null`.

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/diagrams/use.en.gif" alt="Use: pick an arrangement" width="100%" /><br />
      <sub><b>Choose an arrangement</b> — match the task to one skill</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/diagrams/hive.en.gif" alt="Hive: shared core and loop contracts" width="100%" /><br />
      <sub><b>Shared contracts</b> — <code>core v2</code>, <code>loop v2</code>, and <code>harbor.md</code> sync to every skill</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/diagrams/accept.en.gif" alt="Acceptance: master-only gate" width="100%" /><br />
      <sub><b>Master-only acceptance</b> — reject returns the item to <code>[ ]</code></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/diagrams/loop.en.gif" alt="Loop: validated progress reaches the ratchet" width="100%" /><br />
      <sub><b>Attempt loop</b> — validated progress enters the ratchet; repair retries</sub>
    </td>
  </tr>
</table>

---

## 4. Skills Catalog

### Five Domain-Agnostic Core Skills

| Skill | Use When | Arrangement |
|---|---|---|
| [`compete-cron-builder`](compete-cron-builder/SKILL.md) | One-round proposal comparison, root-cause diagnosis, or audit | Bounded parallel comparison (`oracle → blind review → non-self votes → stable ID`), deduplicated coverage/audit union, or exact early-stop screening (`rsi-screen`). |
| [`execution-cron-builder`](execution-cron-builder/SKILL.md) | Long implementation or multi-target engineering stack | Flat `blueprint` or 3-tier `master` / `platform` / `leaf` DAG (`blueprint_stack.json`), Occam factoring (`k + M + N < M * N`), empirical LOC gates, isolated workers, `b3elean`, same-name Gantt, master-only `[x]`. |
| [`learn-cron-builder`](learn-cron-builder/SKILL.md) | Unknown codebase, migration, translation, or external specs | 1:1 mirrored manifest (`what` / `how` / `why` depth) or pinned `canon/` + experience ledger (`scripts/find_lesson.py`). |
| [`optimization-cron-builder`](optimization-cron-builder/SKILL.md) | Faster, smaller, cheaper, cleaner, or self-improving targets | Seven modes: `measured`, `design`, `open`, `ngp-boost` (Macro `6:3:1` / Micro `3:1:1`), `rubric` (`linear` / `well-v1`), deferred `blind-review`, and unified multi-round `rsi`. |
| [`looper-cron-builder`](looper-cron-builder/SKILL.md) | External loop granularity, leases, or shared budget governance | Leases, side-effect gates, ROI tracking, pause/resume, and optional durable `PERFITRSI` worker substrate (`references/substrate-perfitrsi.md`). |

### Two Bundled Companion Skills (`b3e-math`)

Both companion skills share `core v2`, `loop v2`, `harbor.md`, and the same installer, linter, and plugin bundle:

| Companion Skill | Scope | Core Capabilities |
|---|---|---|
| [`b3e-math-macro`](b3e-math-macro/SKILL.md) | Multi-leaderboard and Mathlib-scale Lean 4 campaigns | Phase-0 answer-free isolation; Phase-1 global `T1–T7` clustering × `CatCore` morphism compression × `D0–D4` empirical grading (Anti-False-Negative Gate); Phase-2 unified `M`-slot pool (`cost-first` / `harvest-first` / `sota-rank1`) + escalation ladder; Phase-3 `lemma_bank/` distillation, `K / K` bug disproofs, Harbor DAG-hole archival, and master S+ audit. |
| [`b3e-math-micro`](b3e-math-micro/SKILL.md) | Single frontier Lean 4 theorem (`1k–150k+` LOC) | Contract-First multi-file recursive trees (`Submission.lean ≤ 200L`, frozen `Spec.lean`, `800–3,500L` `.olean`-frozen leaves); concrete `CatCore` micro-theories; `C++ -O3`/SAT witnesses → pure kernel `decide`/`rfl`; leaf-isolated escalation (`SKELETON_OK` / `LOW_ERR_0_SORRY`); **S+ Zero-Controversy Verification Gate**. |

**S+ Zero-Controversy Verification Gate** ([`b3e-math-micro/references/s-plus-verification.md`](b3e-math-micro/references/s-plus-verification.md)):
1. `A+` hygiene (`0` errors/warnings, `0` `sorry`/`admit`/`axiom`/`native_decide`, explicit witnesses, standard axioms only).
2. Unmodified upstream verifier plus dual-file kernel `defeq` comparator (`Sub.thm : Orig.thm_type`).
3. `0 set_option` default-heartbeat compliance.
4. `K / K` independently compiling `.lean` disproofs for quarantined upstream statement bugs.
5. Clean cold rebuild plus `SHA256SUMS`.

---

## 5. Unified RSI & Macro-NGP

`ngp-boost` and `rsi` share one switchable multi-round state machine ([full guide](docs/rsi-and-macro-ngp.md), [PERFITRSI research dossier](docs/research/perfitrsi_runtime_and_statistical_gate_research.md)):

```text
Single Round (Macro-NGP 6:3:1)
  ├── 6 Good  (60%, 3× accel): leader exploit, runner-up orthogonal, soup recombine,
  │                            contrastive extrapolation, refinement, anti-regression hardening
  ├── 3 Bad   (30%, inhibit) : primary failure anchor, overfit/group sentinel, orthogonal repulsion anchor
  └── 1 Weird (10%, grace)   : high-mechanism-distance non-greedy moonshot (subprime_overtake promo)
        + MAD-guarded Huberized robust advantage [-3.5, +3.5] (resistant to single-probe outliers)

Multi-Round RSI  =  Repeated Macro-NGP Rounds
                 +  PERFITRSI v0.13.0 Exact Review Gate (Clopper-Pearson CI / Hoeffding / alpha/(i*(i+1)))
                 +  Zero-Loss Exact Early Stopping (required + control panel screen, SessionHistory cache)
                 +  Single-Unblind Holdout Registry (confirmation_cases_sha256 lock)
                 +  Law-7 Instrument Loop (opens an instrument round every K accepted object rounds)
```

### Switches (`config.yaml` / env / CLI)

| Switch | Default (`rsi`) | Default (`ngp-boost`) | Effect |
|---|---|---|---|
| `B3_MACRO_NGP` / `--macro-ngp` | `on` (`6:3:1`) | `off` (`3:1:1`) | Select Macro-NGP `6:3:1` + MAD-robust advantage + 3 repulsion anchors, or legacy Micro `3:1:1`. |
| `B3_RSI_GATE` / `--rsi-gate` | `on` | `off` | Enable PERFITRSI statistical review-gate + telescoping $\alpha/(i(i+1))$ spending + group/cost/latency guards. |
| `B3_EXACT_EARLY_STOP` / `--early-stop` | `on` | `off` | Enable zero-loss `(required, control)` early-stopping screen (`rsi-screen`, 70–86% fewer oracle reads). |
| `B3_RAISIN_ENGINE` / `--engine` | `auto` | `auto` | `auto` (compiled Ring-0 `.rsn` Mach-O/ELF library with Python fallback), `raisin` (strict native), `python`, or `off`. |
| `--instrument-cadence` | `3` | `0` | Open a Law-7 instrument round (`loop_track: "instrument"`) after every `K` accepted object rounds. |

```bash
bin/b3ehive optimize rsi-init --zoo-size 8 --instrument-cadence 3 --out rsi_state.json
bin/b3ehive optimize rsi-plan --state rsi_state.json --round 1 --out r1_plan.json
bin/b3ehive optimize rsi-screen --panel panel.json --session-cache cache.json --verify-exact
bin/b3ehive optimize rsi-step --state rsi_state.json --results r1_results.json --paired-eval r1_pairs.json
bin/b3ehive optimize rsi-gate --input pairs.json --policy templates/perfitrsi-policy.json --attempt 1
bin/b3ehive optimize rsi-study-lock --registry study.json --action register --study-id s1 --cases-file holdout.json
```

*(Also supports Mode 2 `rubric` linear / quadratic-well `well-v1` scoring and Mode 3 post-hoc `blind-review`; see [docs/rubric.md](docs/rubric.md).)*

---

## 6. Normative Harbor Recording

`bin/b3ehive harbor` records reproducible, post-training-ready **Harbor 1.0 + lossless ATIF v2** datasets ([full guide](docs/harbor.md)):

| Rule | Contract |
|---|---|
| **0. Toggle & Per-Task Ask** | `B3_HARBOR=on\|off` (**default `on`**). Every independent task asks the user where to cold-store Harbor: **`local`** (standalone dir), **`cf`** (Cloudflare R2 `r2://...`), **`ssh`** (`user@host:/path`), or **`off`**. Fails closed (exit `3`) when unset. |
| **1. Independent Directory** | Lives in a dedicated `<harbor_root>/` directory; refuses to initialize inside `.git` roots or source trees (`src/`, `lib/`, `tests/`). |
| **2. Immutable Blueprint & Lossless Sessions** | Freezes verbatim `blueprint/original_blueprint.md`, `dag.json`, and `raw_prompt.md`. Appends byte-identical `rawsessions/<sid>/raw_transcript.jsonl` and losslessly normalizes Antigravity, Codex rollout JSONL, and OpenAI JSONL into strict `atif_v2.json` (`reasoning_content`, structured `tool_calls`, paired `observation.results`, token metrics). |
| **3. Per-Item Execution Binding** | Binds parent/subagent sessions, problem-level resources (`--task-kind`, `--dockerfile-file`, `--cpus`, `--memory`, `--storage-size`, `--verifier-timeout-sec`), workspace baselines, solution artifacts, receipts, and `inspiration_links.json` under `items/<item_id>/`. |
| **4. DAG-Hole Audit & Post-Training Materialization** | Detects cross-branch inspirations (for example, a `b3e-math` theorem using a lemma from an unlinked branch), hollow skipped nodes, missing ancestors, and orphan sessions. Reconstructs spoiler-free Harbor 1.0 capsules (`capsules/<id>/{task.toml,instruction.md,environment/,workspace/,solution/solve.sh,tests/test.sh,trajectories/trajectory.json,result.json}`), `dag_augmented.json`, read-only `/app/context/`, and `SHA256SUMS` without mutating `original_blueprint.md` or `rawsessions/`. Validates with `--strict-posttrain` and exports OpenAI Chat/Tool-Call SFT JSONL via `export-sft`. |

```bash
bin/b3ehive harbor init --task-id run_01 --harbor-dir ./harbor/run_01 --storage local --blueprint BLUEPRINT.md
bin/b3ehive harbor record-session --harbor-dir ./harbor/run_01 --session-id s1 --item-id ITEM-1 --transcript raw.jsonl
bin/b3ehive harbor record-item --harbor-dir ./harbor/run_01 --item-id ITEM-1 --agent-session s1 --workspace-dir ./ws --dockerfile-file ./Dockerfile --solution-file ./sol.patch --test-script ./verify.py
bin/b3ehive harbor audit-holes --harbor-dir ./harbor/run_01
bin/b3ehive harbor materialize --harbor-dir ./harbor/run_01
bin/b3ehive harbor validate --harbor-dir ./harbor/run_01 --strict-posttrain
bin/b3ehive harbor export-sft --harbor-dir ./harbor/run_01 --out ./harbor/run_01.sft.jsonl --mask-path-prefix /Users/me
bin/b3ehive harbor archive --harbor-dir ./harbor/run_01 --storage cf --dest r2://my-bucket/harbor --dry-run
```

---

## 7. Formal Verification & Benchmarks

### Dual Verification Kernels

| Kernel | Path | Scope & Evidence | Command |
|---|---|---|---|
| **Lean 4.34 Stack & Oracle Verifier** | [`formal/b3elean/`](formal/b3elean/) | Zero-Mathlib Lean `v4.34.0`: 10 theorems certifying global DAG acyclicity, `dag_ordered` path non-interference, layer boundaries, Occam factoring, empirical LOC bounds, and standard-axiom allowlist via `leanchecker`. | `bin/b3ehive verify-lean self-check` |
| **Ring-0 RaisinLang NGP + PERFITRSI Kernel** | [`formal/raisin_ngp_rsi/`](formal/raisin_ngp_rsi/) | Zero-import, zero-libc, zero-syscall `.rsn`: 12 embedded `RaisinTT` theorems (`refl`, `bv_norm`, `dbm_decide`), native Apple Silicon Mach-O `.dylib` and x86-64 ELF `.so` builds, verified `1.39e-17` (`< 1e-11`) max diff vs Python stdlib. | `bin/b3ehive verify-raisin` |

### Verified Lean 4 Benchmark Clearance (`b3e-math-macro` + `b3e-math-micro`)

Answer-free (`no_answer` / `with_boolean_answer`) campaigns using standard axioms `{propext, Classical.choice, Quot.sound}` only, with zero `sorry`, `admit`, or `native_decide`:

| Benchmark | Toolchain | Solved / Scope | Bug Disproofs (`.lean`) | `0 set_option` | Verification Status |
|---|---|---:|---:|---|---|
| **PutnamBench** (`lean-nosolution`) | Lean `v4.33.1` | **672 / 672 (100.0%)** | 0 (0 edits) | Yes | **Cleared · S+ Verified** (Master zero-trust + `246/246` answer faithfulness + Ring-0 `raisin-lean` dual-kernel + SHA-256) |
| **IMO-LeanProofBench v2** | Lean `v4.27.0` | **60 / 60 (100.0%)** | 0 | 60 / 60 | Master zero-trust `A+` cleared; S+ dual-file `defeq` finalizing |
| **FATE-M** | Lean `v4.16.0` | **148 / 150 (100% provable)** | **2 / 2** | 148 / 148 | Master zero-trust `A+` cleared; S+ official `verify.py` + `defeq` finalizing |
| **FATE-H** | Lean `v4.16.0` | **98 / 100 (100% provable)** | **2 / 2** | 98 / 98 | Master zero-trust `A+` cleared; S+ official `verify.py` + `defeq` finalizing |
| **CombiBench** | Lean `v4.24.0` | **83 / 100 (100% provable)** | **17 / 17** | 83 / 83 | Master zero-trust `A+` cleared (`39/39` explicit `*_solution`); S+ finalizing |
| **FATE-X** | Lean `v4.16.0` / `v4.19.0` | **92 / 100 (100% provable)** | **8 / 8** | 89 / 92 | Master zero-trust `A+` cleared; 3 `set_option` refactors + S+ `defeq` finalizing |
| **Lean-Eval SV** | Lean `v4.36.0` | **2 / 2 (100.0%)** | 0 | 2 / 2 | Master zero-trust `A+` cleared; S+ sandboxed comparator finalizing |

---

## 8. CLI Reference & Quality Gates

| Command | Purpose |
|---|---|
| `bin/b3ehive --version` | Print installed release version (`3.5.1`). |
| `bin/b3ehive compete --question-type TYPE [--mock] "task"` | Run a bounded proposal competition (`B3EHIVE_AGENT_RUNNER` or `--mock`). |
| `bin/b3ehive optimize <ngp-*\|rsi-*\|rubric-*\|blind-*>` | Run Macro-NGP `6:3:1`, PERFITRSI gates/early-stop/study-lock, rubric (`linear`/`well-v1`), or blind-review helpers. |
| `bin/b3ehive harbor <prompt-storage\|init\|record-session\|record-item\|audit-holes\|materialize\|validate\|export-sft\|archive\|status>` | Record, audit DAG holes, materialize Harbor 1.0 + ATIF v2 capsules, validate (`--strict-posttrain`), export SFT JSONL, and archive to `local` / `cf` / `ssh`. |
| `bin/b3ehive validate <stack\|boundaries\|export-ir> MANIFEST` | Validate multi-layer blueprint stacks, boundaries, empirical LOC, and export canonical JSON IR. |
| `bin/b3ehive gantt MANIFEST [--check]` | Render or verify read-only same-name `*_Gantt.md` projections. |
| `bin/b3ehive verify-lean <stack\|oracle\|self-check>` | Certify a blueprint stack or Lean oracle via `formal/b3elean/` + `leanchecker`. |
| `bin/b3ehive verify-raisin` | Check `formal/raisin_ngp_rsi/`, prove 12 `RaisinTT` theorems, and verify native FFI parity. |
| `bin/b3ehive doctor [--repo PATH]` | Detect stale skill installations or version-drifted controllers. |
| `bin/b3ehive sync` / `bin/b3ehive lint` / `bin/b3ehive check` | Sync shared contracts and plugins, lint all 7 skills, or run the full verification suite (`scripts/check_all.sh`). |

Verification suite: **`78` unit and parity tests** (`tests/`), **`35` policy evaluation scenarios** ([`evals/scenarios.json`](evals/scenarios.json) + `evals/rsi_gate_check.py`), **`10` Lean 4.34 theorems**, and **`12` `RaisinTT` theorems**.

---

## 9. Docs, Layout & Releases

### Documentation Map

| Area | Guides |
|---|---|
| **Start** | [Getting Started](docs/getting-started.md) · [Skill Selection](docs/skill-selection.md) · [Core Concepts](docs/concepts.md) |
| **v3.5 Features** | [Harbor & DAG-Hole Completion](docs/harbor.md) · [Unified RSI & Macro-NGP + RaisinLang](docs/rsi-and-macro-ngp.md) · [PERFITRSI Research Dossier](docs/research/perfitrsi_runtime_and_statistical_gate_research.md) |
| **Engineering & Scoring** | [Blueprint Grammar](docs/blueprint.md) · [Multi-Layer, Factoring & Lean 4](docs/multi-layer-and-anti-cartesian.md) · [Rubric (`linear` & `well-v1`)](docs/rubric.md) |
| **Platforms & Style** | [Agent Platforms (9)](docs/agent-platforms.md) · [Codex Plugin](docs/codex-plugin.md) · [v1 → v2 Migration](docs/migration-v1-v2.md) · [Writing Style](docs/writing-style.md) |

### Repository Layout

```text
core/                   Shared contracts (core.md, harbor.md, substrate-cron.md) synced into all 7 skills
formal/b3elean/         Zero-Mathlib Lean v4.34.0 formal verifier (10 theorems)
formal/raisin_ngp_rsi/  Ring-0 RaisinLang (.rsn) Macro-NGP + PERFITRSI kernel (12 RaisinTT theorems)
*-cron-builder/         Five domain-agnostic core skills (compete, execution, learn, optimization, looper)
b3e-math-{macro,micro}/ Two bundled Lean 4 formal-math companion skills
bin/ & scripts/         Unified CLI, harbor_recorder.py, verify_raisin.sh, sync, lint, install, check_all.sh
evals/ & tests/         35 policy scenarios, rsi_gate_check.py, and 78 unit & parity tests
templates/ & examples/  Blueprint, stack, oracle, rubric, PERFITRSI policy templates & RSI prompt
plugins/b3ehive/        Codex & Antigravity native plugin bundle
docs/                   Paired English & Simplified Chinese manuals + research dossiers
```

### Release History

<details>
<summary><b>v3.5.1 — Post-Training-Ready Harbor 1.0 (sectioned <code>task.toml</code>, lossless Antigravity/Codex/OpenAI ATIF v2, <code>--strict-posttrain</code>, <code>export-sft</code>)</b></summary>

- Upgraded `scripts/harbor_recorder.py` and `core/harbor.md` to emit official sectioned Harbor 1.0 `task.toml` (`version = "1.0"`, `[metadata]`, `[agent]`, `[environment]`, `[verifier]`) and accept `--task-kind`, `--dockerfile-file`, `--cpus`, `--memory`, `--storage-size`, and `--verifier-timeout-sec` at problem granularity.
- Upgraded `record-session` to losslessly normalize Antigravity, Codex rollout JSONL, and OpenAI JSONL transcripts into strict ATIF v2 (`reasoning_content`, structured `tool_calls`, paired `observation.results`, `prompt`/`completion`/`cached` token metrics) while keeping `raw_transcript.jsonl` byte-identical.
- Added `harbor validate --strict-posttrain` (blocks placeholder workspaces and stub `solve.sh`/`test.sh`) and `harbor export-sft` (path-sanitized, task-kind-filtered OpenAI Chat/Tool-Call SFT JSONL export).

</details>

<details>
<summary><b>v3.5.0 — Normative Harbor Recording (DAG-Hole Reconstruction), Unified Macro-NGP (6:3:1) + PERFITRSI + RaisinLang RSI</b></summary>

- Added switchable, default-on `Harbor 1.0` + `ATIF v2` recorder (`bin/b3ehive harbor`, `core/harbor.md`) with mandatory per-task cold-storage prompt (`local` / `cf` / `ssh` / `off`), standalone directory, immutable blueprint + `rawsessions/`, and automated DAG task-hole detection & capsule reconstruction.
- Merged `ngp-boost` and `rsi` into one switchable multi-round engine (`B3_MACRO_NGP`, `B3_RSI_GATE`, `B3_EXACT_EARLY_STOP`, `B3_RAISIN_ENGINE`): Macro-NGP `6:3:1` + MAD-robust Huberized advantage + PERFITRSI v0.13.0 exact review gate / alpha-spending / zero-loss early stopping / holdout study lock + Ring-0 RaisinLang native kernel (`formal/raisin_ngp_rsi/`).
- Added `docs/harbor{,.zh-CN}.md`, `docs/rsi-and-macro-ngp{,.zh-CN}.md`, `tests/test_harbor.py`, and `tests/test_rsi_ngp_raisin.py`.

</details>

<details>
<summary><b>v3.3.0 — −74.5% Entry Compaction, Quadratic-Well Rubric (<code>well-v1</code>), Bundled <code>b3e-math</code> Skills</b></summary>

- Compacted the five core entry files from 9,047 to 2,304 `o200k_base` tokens (−74.5%); added opt-in `well-v1` potential scoring (`mid/mid = 50`, `good/poor = 29.29`); tightened missing-evidence, tie-revert, NGP catastrophe, and blind-review checks.
- Bundled `b3e-math-macro` and `b3e-math-micro` with the 5-gate S+ verification protocol (`PutnamBench 672/672 S+ Verified`).

</details>

<details>
<summary><b>v3.2.0 — Six-Mode Optimization Engine + Antigravity / Pi / OMP Portability</b></summary>

- Added `open`, `ngp-boost` (`3:1:1`), `rubric`, and deferred `blind-review` modes (`optimization_modes.py`), plus first-class Antigravity (`agy`), Pi, and OMP support with native Antigravity plugin manifest.

</details>

<details>
<summary><b>v3.1.0, v3.0.0 &amp; v2.0.0 — Empirical LOC Gates, Multi-Layer Stacks, Occam Factoring, Lean 4.34 Verifier, v2 Architecture</b></summary>

- `v3.1.0`: empirical `est_loc` / `estimate_basis` / `source_files` LOC anti-paper-budget gates and strengthened `B3ELean.ItemsBounded`.
- `v3.0.0`: three-tier `master` / `platform` / `leaf` stacks, Occam anti-Cartesian factoring, `formal/b3elean/` Lean `v4.34.0` verifier.
- `v2.0.0`: unified `core v2` + `loop v2` across five core skills, oracle-first receipts, structure/lexicon linting, and `b3ehive doctor`.

</details>

---

## Name & License

`b3` = Blueprint, Batch, Behavior. `hive` = swarm intelligence.

MITNC-1.0 (MIT + No Claude, `LicenseRef-MITNC-1.0`) © Weiyang ([@weiyangzen](https://github.com/weiyangzen))
