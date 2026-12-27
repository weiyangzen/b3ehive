<div align="center">

# 🐝 b3ehive

**Five core swarm skills + bundled [`b3e-math-macro`](b3e-math-macro/SKILL.md) & [`b3e-math-micro`](b3e-math-micro/SKILL.md) for Lean 4 formal math.**  
**One law. One loop. Verified in Lean 4.**

[English](README.md) · [简体中文](README.zh-CN.md) · [Getting Started](docs/getting-started.md) · [Skill Selection](docs/skill-selection.md) · [Changelog](CHANGELOG.md)

[![Version: v3.3.0](https://img.shields.io/badge/Version-v3.3.0-brightgreen)](CHANGELOG.md)
[![Skills: 5 Core + b3e-math-macro & micro](https://img.shields.io/badge/Skills-5%20Core%20%2B%20b3e--math--macro%20%26%20micro-0ea5e9)](#bundled-b3e-math-skills)
[![PutnamBench: 672/672 S+ Cleared](https://img.shields.io/badge/PutnamBench-672%2F672%20S%2B%20Cleared-16a34a)](#verified-benchmark-results)
[![Lean 4.34](https://img.shields.io/badge/Lean-4.34.0-blueviolet)](formal/b3elean/)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20No%20Claude)-crimson.svg)](LICENSE)

[![Codex](https://img.shields.io/badge/Codex-Skill%20%2B%20Plugin-blue)](https://github.com/openai/codex)
[![Cursor](https://img.shields.io/badge/Cursor-Skill-black)](https://cursor.com)
[![Grok Build](https://img.shields.io/badge/Grok%20Build-Skill-red)](https://x.ai/cli)
[![opencode](https://img.shields.io/badge/opencode-Skill-green)](https://opencode.ai)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://openclaw.ai)
[![Hermes](https://img.shields.io/badge/Hermes-Skill-purple)](https://hermes-agent.nousresearch.com)
[![Antigravity](https://img.shields.io/badge/Antigravity-Skill%20%2B%20Plugin-4285F4)](https://antigravity.google/docs/skills)
[![Pi](https://img.shields.io/badge/Pi-Skill-teal)](https://pi.dev)
[![OMP](https://img.shields.io/badge/OMP-Skill-indigo)](https://github.com/can1357/oh-my-pi)

[Core Skills](#the-five-core-skills) · [`b3e-math-macro` & `b3e-math-micro`](#bundled-b3e-math-skills) · [Cleared Benchmarks](#verified-benchmark-results) · [Architecture](#how-it-holds-together) · [Seven Laws](#seven-laws) · [The Loop](#the-loop) · [Install](#install) · [Use](#use) · [Checks](#check)

</div>

---

**b3ehive** arranges coding agents into a disciplined hive. Five domain-agnostic core skills cover general engineering arrangements, while two bundled companion skills — **[`b3e-math-macro`](b3e-math-macro/SKILL.md)** and **[`b3e-math-micro`](b3e-math-micro/SKILL.md)** — specialize that exact architecture for Lean 4 formal mathematics and theorem proving. Every skill (all five core skills plus `b3e-math-macro` and `b3e-math-micro`) obeys one short law (`core v2`), shares one attempt loop (`loop v2`), and accepts nothing the master has not re-run.

## Highlights

- **Bundled [`b3e-math-macro`](b3e-math-macro/SKILL.md) & [`b3e-math-micro`](b3e-math-micro/SKILL.md) (100% `b3ehive`-compatible).** `b3e-math-macro` orchestrates multi-leaderboard and Mathlib-scale Lean 4 campaigns (`T1–T7` clustering, AST `CatCore` morphism compression, unified `M`-slot DAG dispatch, continuous escalation, and live lemma-bank distillation). `b3e-math-micro` decomposes single frontier theorems (`1k–150k+` LOC) into Contract-First `800–3,500` LOC multi-file recursive trees with concrete `CatCore` micro-theories, `C++ -O3`/SAT witness certification, leaf-isolated NGP `3+1+1` probing, and **S+ Zero-Controversy Completion & Verification**. Both bind `core v2` and `loop v2` identically to the core five and install, lint, and sync through the exact same tooling.
- **Proven on frontier Lean 4 benchmarks.** Powered by `b3e-math-macro` and `b3e-math-micro`, Zenkit Labs has **cleared `PutnamBench` (`672/672`, 100.0% `lean-nosolution`) under S+-grade verification** (zero statement edits, `246/246` answer faithfulness, standard axioms, and Ring-0 `raisin-lean` dual-kernel audit), and swept **100% of provable theorems** across **six additional benchmarks** (`IMO-LeanProofBench v2`, `FATE-M`, `FATE-H`, `FATE-X`, `CombiBench`, and `Lean-Eval SV` — `483` more Master-verified proofs plus `29/29` compilable formalization-bug `.lean` disproofs, undergoing final S+ dual-file `defeq` packaging; see [Cleared Benchmarks](#verified-benchmark-results)).
- **74.5% leaner core entry prompts (`v3.3.0`, optimized by `gpt-6.3-astra xhigh`).** The five core entry files dropped from **9,047 to 2,304 tokens** while preserving all six optimization modes. Loading `open` with shared rules fell from 4,529 to 1,784 tokens ([static input counts](evals/README.md)).
- **Shortfall-aware scoring (`well-v1`) & stricter acceptance.** Linear scoring stays default; opt in to quadratic-well `well-v1` when a strong axis must not mask a poor axis (equal-weight `mid / mid` vs. `good / poor`: `50` vs. `50` linearly, **`50` vs. `29.29`** under `well-v1`; see [docs/rubric.md](docs/rubric.md)). Missing evidence earns zero credit, ties with the verified best revert, NGP removes catastrophic probes before grace, and blind review hides source paths while dropping self-votes and duplicate votes.

---

## The Five Core Skills

Domain-agnostic orchestration skills for any repository or task:

| Skill | When to Use | Arrangement |
|---|---|---|
| [`compete-cron-builder`](compete-cron-builder/SKILL.md) | One-round proposal comparison, root cause, audit | Bounded parallel comparison; oracle first, then blind review, then non-self votes; or deduplicated union of findings |
| [`execution-cron-builder`](execution-cron-builder/SKILL.md) | Long implementation or multi-target stack | Single blueprint or `master` / `platform` / `leaf` stack as a DAG; Occam factoring; isolated workers; `b3elean` certification; master-only acceptance |
| [`learn-cron-builder`](learn-cron-builder/SKILL.md) | Unknown code, migration, translation, outside knowledge | Locked manifest mapped 1:1, or pinned canon; depth `what`, `how`, or `why` |
| [`optimization-cron-builder`](optimization-cron-builder/SKILL.md) | Faster, smaller, cheaper, cleaner, or higher quality | Six modes: `measured` benchmark ratchet, `design` research, `open` self-grill (`N` rounds), `ngp-boost` `3-good / 1-bad / 1-weird` zoo, closed weighted `rubric` (`linear` / `well-v1`), and deferred `blind-review` |
| [`looper-cron-builder`](looper-cron-builder/SKILL.md) | External loop granularity or shared governance | Optional layer attached to an item, metric, or surface for leases, side-effect gates, ROI, and pause/resume |

---

<a id="bundled-b3e-math-skills"></a>
## Bundled Companion Skills: `b3e-math-macro` & `b3e-math-micro`

> **100% compatible with `b3ehive` logic.** `b3e-math-macro` and `b3e-math-micro` are bundled formal-math companion skills shipped alongside the five core skills. They inherit the exact same `references/core.md` (**core v2**), `references/loop.md` (**loop v2**), `references/substrate-cron.md`, authority verb lexicon, lint gates, installer, `doctor`, and Codex/Antigravity plugin bundle — adding Lean 4 formal-mathematics orchestration and S+ kernel verification without altering any core law.

| Companion Skill | Scope | Core `b3ehive` Primitives Specialized | Key Capabilities |
|---|---|---|---|
| [`b3e-math-macro`](b3e-math-macro/SKILL.md) | Multi-leaderboard & Mathlib-scale Lean 4 campaigns | `execution` DAG + `looper` unified `M`-slot lease + `learn` canon distillation | Phase-0 answer-free isolation & per-board contracts; Phase-1 global `T1–T7` direction clustering × `CatCore` morphism compression × lemma foundation-degree ordering × `D0–D4` empirical tractability grading (Anti-False-Negative Gate); Phase-2 single unified `M`-slot pool with configurable priority sequences (`cost-first`, `harvest-first`, `sota-rank1`) and continuous escalation (`Tier 0 → 1a → 1b → 2 → 3`); Phase-3 live `lemma_bank/` distillation, `K / K` bug quarantine, and master S+ export |
| [`b3e-math-micro`](b3e-math-micro/SKILL.md) | Single ultra-hard / frontier Lean 4 theorem (`1k–150k+` LOC) | `execution` Occam multi-file factoring + `optimization` NGP `3+1+1` + `compete` kernel oracle | Contract-First multi-file recursive trees (`Submission.lean ≤ 200L`, frozen `Spec.lean`, `800–3,500L` leaf modules with `.olean` freeze & recursive subdivision); `CatCore` minimal concrete micro-theories; `C++ -O3`/SAT witness discovery → pure kernel `decide`/`rfl` (zero `native_decide`); leaf-isolated escalation (`SKELETON_OK` / `LOW_ERR_0_SORRY`) + NGP `3+1+1` probing; **S+ Zero-Controversy Verification Gate** |

### S+ Zero-Controversy Completion & Verification Gate (`b3e-math-micro`)

Every proof submitted through `b3e-math-micro` (and audited by the master in `b3e-math-macro`) enforces five publication-grade verification gates (`b3e-math-micro/references/s-plus-verification.md`):

1. **Baseline `A+` Hygiene:** `0` compile errors, `0` warnings, `0` forbidden tokens (`sorry`, `admit`, `axiom`, `native_decide`, `unsafe`, `partial`, `implemented_by`, `@[extern]`), verbatim pre-theorem and target immutability, explicit constructive witnesses (no `Classical.choose` fill-ins), and `#print axioms ⊆ {propext, Classical.choice, Quot.sound}`.
2. **Official Unmodified Verifier + Dual-File Kernel `defeq` Comparator:** run the benchmark's unmodified upstream verification harness **and** assert definitional equality `Sub.thm : Orig.thm_type` across separate pristine and candidate `.olean` modules inside Lean's kernel (`SPlusCheck` / `lake comparator --paranoid` / `leanchecker`), eliminating `open`/`variable`/`namespace` scope drift.
3. **`0 set_option` Default-Budget Compliance:** strip `set_option maxHeartbeats` and `set_option maxRecDepth` overrides so proofs pass under Lean's default `200000` heartbeat budget.
4. **`K / K` Compilable Formalization-Bug Disproofs:** every quarantined upstream statement bug must ship an independently compiling `.lean` disproof under standard axioms plus a structured bug registry entry — never prose-only exclusions or reward hacking.
5. **Cold Clean-Environment Rebuild & Provenance:** re-verify in a clean environment (offloading heavy multi-file/`CFSG` proofs to Linux x86_64 when needed) with untouched `sources/`, `THIRD_PARTY` OSS attribution, and `SHA256SUMS`.

<a id="verified-benchmark-results"></a>
### Verified Lean 4 Benchmark Clearance (`b3e-math-macro` + `b3e-math-micro`)

Benchmarks cleared in answer-free (`no_answer` / `with_boolean_answer`) campaigns orchestrated by `b3e-math-macro` and `b3e-math-micro` (all proofs use standard axioms `{propext, Classical.choice, Quot.sound}` only, with zero `sorry`/`admit`/`native_decide`):

| Benchmark | Toolchain | Solved / Scope | Formalization-Bug Disproofs | `0 set_option` | Verification Status |
|---|---|---:|---:|---|---|
| **PutnamBench** (`lean-nosolution`) | Lean `v4.33.1` | **672 / 672 (100.0%)** | 0 (0 statement edits) | Yes | **Cleared · S+ Verified** (Master zero-trust + `246/246` answer faithfulness + Ring-0 `raisin-lean` dual-kernel + SHA-256 sealed submission) |
| **IMO-LeanProofBench v2** | Lean `v4.27.0` | **60 / 60 (100.0%)** | 0 | 60 / 60 | Master zero-trust `A+` cleared; S+ dual-file `defeq` batch finalizing |
| **FATE-M** | Lean `v4.16.0` | **148 / 150 (100% provable)** | **2 / 2** compiling `.lean` | 148 / 148 | Master zero-trust `A+` cleared; S+ official `verify.py` + `defeq` batch finalizing |
| **FATE-H** | Lean `v4.16.0` | **98 / 100 (100% provable)** | **2 / 2** compiling `.lean` | 98 / 98 | Master zero-trust `A+` cleared; S+ official `verify.py` + `defeq` batch finalizing |
| **CombiBench** | Lean `v4.24.0` | **83 / 100 (100% provable)** | **17 / 17** compiling `.lean` | 83 / 83 | Master zero-trust `A+` cleared (`39/39` explicit `*_solution`); S+ official harness + `defeq` batch finalizing |
| **FATE-X** | Lean `v4.16.0` / `v4.19.0` | **92 / 100 (100% provable)** | **8 / 8** compiling `.lean` | 89 / 92 (3 in S+ refactor) | Master zero-trust `A+` cleared; final 3 `set_option` refactors + S+ `defeq` batch finalizing |
| **Lean-Eval SV** | Lean `v4.36.0` | **2 / 2 (100.0%)** | 0 | 2 / 2 | Master zero-trust `A+` cleared (`coc_strong_normalization`, `rcf_quantifier_elimination`); S+ sandboxed comparator finalizing |

*Only benchmarks whose full S+ gate suite has completed are labeled **Cleared · S+ Verified** (`PutnamBench 672/672`). The six additional 100%-provable boards (`483` proofs + `29/29` compilable bug disproofs) upgrade to **Cleared · S+ Verified** once their official harness and dual-file kernel `defeq` logs seal.*

---

## How It Holds Together

```text
core/core.md ─────────────── Seven Laws + Verb Lexicon ──┐
                                                         ├── synced into all 7 skills
looper-cron-builder/loop.md ─── The Attempt Loop ────────┘   (5 core + 2 bundled b3e-math)

SKILL.md   ── judgment: when, how to split, which oracle, which shape, when to stop
references ── deep playbooks loaded on demand (one level deep, zero bloat)
artifacts  ── mechanics: gates, harnesses, receipts, hooks, cron and flow configs
```

Prompts carry judgment. Generated artifacts carry mechanics. A rule that must never break becomes a generated check, not a repeated sentence.

![Hive: core and loop are copied into every skill](docs/diagrams/hive.en.gif)

`core` and `loop` are written once and synced into every skill. Mechanics land in generated artifacts. The highlight order is illustrative.

## Seven Laws

1. **One authority.** One blueprint. `[ ]` open, `[_]` submitted, `[x]` accepted.
2. **Oracle first.** Each item names its judge before work begins.
3. **Cite before you claim.** Outside facts come from a pinned canon.
4. **Accept only what you re-run.** Receipts, recomputed metrics, fresh inputs.
5. **Lease before you spend.** No reward accrues toward pause.
6. **Isolate honestly.** One worker, one workspace, every request counted.
7. **Observe instruments; change them apart.**

Verbs carry authority. Workers *claim* and *submit*; oracles *measure*; non-author reviewers *judge*; the master *accepts*, *rejects*, and *reverts*; looper *leases*, *pauses*, and *retires*. `scripts/lint_skills.py` rejects any other pairing.

![Acceptance: reject returns the item; the side rail is authority](docs/diagrams/accept.en.gif)

`reject` returns the item from the master to `[ ]`. The side rail is authority, not an alarm.

## The Loop

```text
attempt ─ receipt ─ validated_progress | repair_required | replan_required
   ▲                │                    user_action_required | wait | failed
   │   two stalls: replan obligation, cleared only by new evidence
   │   three stalls: pause
   └─ ratchet: keep only what beats the best accepted state; else revert
```

Shapes: `single`, `relay` (model families alternate, fresh sessions, repository as memory), `review` (fresh read-only non-author reviewer each round), `lanes` (parallel attempts, compete selects). `B3_LOOP=full|single|null` swaps the loop for ablation. The `looper` skill is an optional external layer that sets loop granularity and shared governance.

![Loop: validated progress reaches the ratchet; repair tries again](docs/diagrams/loop.en.gif)

Validated progress reaches the ratchet; repair tries again. Two stalls open a replan; three stalls pause. Rounds are illustrative.

## Outside Knowledge & RSI

- **Canon.** `learn` builds pinned entries from documentation MCP servers, specs, datasheets, source, and curated wikis (`V` primary, `F` community, `I` inferred) with version, hash, license, and governed decisions.
- **Instruments.** Profilers and analyzers are probed before use and bound in `instruments.tsv` with a diagnosis playbook.
- **RSI Example.** [`examples/rsi-prompt.md`](examples/rsi-prompt.md) pairs a target-improvement loop under a frozen oracle with a second loop that improves instruments via shadow-mode competition on the frozen eval set. The master accepts every change, and every instrument edit stays revertible.

b3ehive's five core skills stay domain-agnostic; external domain packs enter through canon and instruments, while `b3e-math-macro` and `b3e-math-micro` ship as an official bundled formal-math companion pair following the exact same contract.

---

## Install

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

`--link` symlinks all seven skill directories (five core + two bundled `b3e-math`) to the checkout so `git pull` updates every platform. Without `--link`, copies carry a `.b3ehive-version` digest checked by `bin/b3ehive doctor`.

| Target | User Skill Path | Project Skill Path |
|---|---|---|
| Codex | `~/.codex/skills/<skill>/` | `.codex/skills/<skill>/` |
| Cursor | `~/.cursor/skills/<skill>/` | `.cursor/skills/<skill>/` |
| Grok Build | `~/.grok/skills/<skill>/` | `.grok/skills/<skill>/` |
| opencode | `~/.config/opencode/skills/<skill>/` | `.opencode/skills/<skill>/` |
| OpenClaw | `~/.openclaw/skills/<skill>/` | `skills/<skill>/` |
| Hermes | `~/.hermes/skills/<skill>/` | `skills/<skill>/` |
| Antigravity (`agy`) | `~/.gemini/config/skills/<skill>/` | `.agents/skills/<skill>/` (plugin: `plugins/b3ehive/plugin.json`) |
| Pi (`pi`) | `~/.pi/agent/skills/<skill>/` | `.pi/skills/<skill>/` |
| OMP (`omp`) | `~/.omp/agent/skills/<skill>/` | `.omp/skills/<skill>/` |

Codex plugin: `codex plugin marketplace add weiyangzen/b3ehive` then `codex plugin add b3ehive@b3ehive`. Platform details: [docs/agent-platforms.md](docs/agent-platforms.md).

## Use

```text
# Core skills
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in measured mode on this kernel.
Use looper-cron-builder only when an external loop must set granularity or share a weekly budget.

# Bundled b3e-math companion skills (100% b3ehive-compatible)
Use b3e-math-macro to cluster these Lean 4 benchmarks into one unified DAG and schedule a 12-slot cost-first campaign with master S+ verification.
Use b3e-math-micro to decompose this frontier Lean 4 theorem into 800-3500L modules under a frozen Spec.lean and verify it to S+ standard.
```

Run a proposal competition from the shell:

```bash
bin/b3ehive compete --question-type precision \
  --oracle-command 'make check CANDIDATE={candidate_dir}' --oracle-runs 3 \
  "Pick the root cause of the failing scheduler test"
```

The runner comes from `B3EHIVE_AGENT_RUNNER`; `--mock` runs a dry competition.

![Use: pick an arrangement; the log shows the invocation](docs/diagrams/use.en.gif)

When a skill lights, the log shows the invocation from this page. There is no `b3ehive execution` or `b3ehive learn` subcommand — those names refer to skills that an agent loads and follows.

## Check

```bash
bin/b3ehive --version                         # check the release before scoring
scripts/check_all.sh                          # sync, lint (all 7 skills), unit tests, layout, platforms, b3elean self-check
bin/b3ehive doctor --repo .                   # stale installs and controllers
scripts/validate_stack.sh stack <manifest>    # multi-layer DAG, dag_ordered paths, boundaries, gantt
scripts/verify_b3elean.sh stack <manifest>    # Lean 4.34 b3elean certified check (--cert for kernel witness)
```

The [32 core scenarios](evals/scenarios.json) include Chinese, non-code, and adversarial cases for every core skill. In the [paired policy-choice check](evals/README.md), Ministral went from 27/32 to 32/32 and Qwen from 29/32 to 32/32 (action choices on a development set, not end-to-end agent runs).

## Start Here

- New installation: [Getting Started](docs/getting-started.md)
- Choose an arrangement: [Skill Selection and Use](docs/skill-selection.md)
- Multi-layer stacks, Occam factoring, and `b3elean`: [Multi-Layer, Factoring & Lean 4](docs/multi-layer-and-anti-cartesian.md)
- Rubric scoring (`linear` & `well-v1`) and v3.2 → v3.3 migration: [Rubric Guide](docs/rubric.md)
- Understand v1 → v2: [v1 to v2 Migration](docs/migration-v1-v2.md)
- Write and review docs: [Writing Style](docs/writing-style.md)

## Release History

<details>
<summary><b>v3.3.0 — −74.5% entry compaction, quadratic-well rubric (<code>well-v1</code>), and stricter acceptance</b></summary>

- Reduced the five core entry files from **9,047 to 2,304 `o200k_base` tokens (−74.5%)** while keeping all six optimization modes.
- Added opt-in `well-v1` potential scoring to direct and Cartesian rubrics (`mid / mid` = 50, `good / poor` = 29.29 under equal weights).
- Tightened acceptance: missing evidence downgrades to `poor`, ties with the verified best revert, NGP drops catastrophic probes before grace, blind review strips source paths and drops self-votes/duplicates.
- **Upgrading from v3.2:** pass the full digest from `rubric-validate` via `rubric-score --expected-sha`; open a fresh ledger for new digests or legacy short hashes; replay baselines before switching formulas ([docs/rubric.md](docs/rubric.md)).

</details>

<details>
<summary><b>v3.2.0 — Six-mode <code>optimization</code> engine + Antigravity / Pi / OMP portability</b></summary>

| Mode / Area | v3.1.0 | v3.2.0 |
|---|---|---|
| Mode 1 (`open`) | — | Open-ended `self-grill -> patch blueprint (minor-append) -> fix -> master re-run` repeated `N` rounds (`open_rounds.tsv`) |
| Mode 1.X (`ngp-boost`) | — | Non-Greedy Probing Boost over bounded candidate zoo (`size Z`): `3 good` (`3x` accelerate) / `1 bad` (inhibit & contrastive repulsion) / `1 weird` (bounded trial + grace) |
| Mode 2 (`rubric`) | — | Frozen weighted `rubric.json` (optional Cartesian axis product + `excluded_cells`), graded `good`/`mid`/`poor` with evidence and `veto` gates (`rubric_scores.tsv`) |
| Mode 3 (`blind-review`) | — | Runs `open` for `N` rounds untouched, then seals and runs anonymized independent blind review after `open_phase_complete: true` to catch over-optimization |
| Optimization CLI | — | `bin/b3ehive optimize <ngp-init\|ngp-plan\|ngp-update\|rubric-cartesian\|rubric-validate\|rubric-score\|blind-seal\|blind-unseal>` |
| Agent platforms | 6 portable targets | Added first-class **Antigravity (`agy`)**, **Pi (`pi`)**, and **OMP (`omp`)** install roots, runner contracts, `doctor` checks, and native Antigravity plugin (`plugins/b3ehive/plugin.json`) |

</details>

<details>
<summary><b>v3.1.0 — Empirical LOC anti-paper-budget gate & strengthened Lean 4 proof</b></summary>

| Area | v3.0.0 | v3.1.0 |
|---|---|---|
| LOC budget gate | Optional `budget: loc<N <= 5000` string check | `budget_enforcement: "empirical"` (`--strict-budget`) requires `budget`, `est_loc` (`0 < est_loc <= budget <= cap`), and verifiable `estimate_basis` |
| 1:1 `learn` shard ceiling | Unchecked | Requires `source_files` on 1:1 `Docs/learn/` shards with `source_files * min_loc_per_learn_file <= est_loc <= budget` (default `60` LOC/file) |
| Monolith breadth & Lean 4 | `ItemsBounded` checked `budgetLoc <= budgetCap` only | Scope-prefix guard (`<= 8` distinct prefixes, `teardown`/`scaffolding` opt-out) + strengthened `B3ELean.ItemsBounded` and Gantt `Est / Budget` telemetry |

</details>

<details>
<summary><b>v3.0.0 & v2.0.0 — Multi-layer stacks, Occam factoring, Lean 4.34 verifier, and v2 architecture</b></summary>

| Area | v2.3.1 | v3.0.0 |
|---|---|---|
| Blueprint topology | Single flat blueprint | Single blueprint or three-tier stack (`master` / `platform` / `leaf` via `blueprint_stack.json`) |
| Factoring principle | — | Occam factoring (`core/core.md`): target 2,000–5,000 LOC items; promote to `platform` only when `k + M + N < M * N` |
| Boundary checks | Manual | `bin/b3ehive validate stack \| boundaries \| export-ir` (`dag_ordered` path non-interference, zero `leaf ↛ leaf` and `platform ↛ leaf`, Rule-of-Two) |
| Formal verification | — | In-repo `formal/b3elean/` (Lean `v4.34.0`, zero Mathlib): `bin/b3ehive verify-lean stack \| oracle \| self-check`, `leanchecker`, and standard-axiom allowlist |

| v1 → v2 Shift | v1 | v2 |
|---|---|---|
| SKILL.md bodies | 11,461 words | 3,432 words |
| `execution` load per call | ~11.1k tokens | ~3.0k tokens |
| Shared contract | ~3.8k tokens inside looper | ~1.1k tokens (`core` + `loop`, synced into each skill) |
| Acceptance | Self-test + repo gates | Per-item oracle, receipts, master re-run, fresh inputs |
| Checks | Vocabulary presence | Structure & lexicon lint, unit tests, behavior evals |

</details>

## Repository Layout

- `core/`: shared law (`core.md`) and portable substrate guide (`substrate-cron.md`)
- `formal/b3elean/`: zero-Mathlib Lean `v4.34.0` formal specification and certified checker
- `*-cron-builder/`: the five domain-agnostic core skills
- `b3e-math-macro/` & `b3e-math-micro/`: the two bundled `b3ehive`-compatible Lean 4 formal-math companion skills
- `evals/`: behavior scenarios and ablation matrix
- `examples/`: recursive self-improvement (RSI) example prompt
- `templates/`: blueprint, oracle, rubric, canon, and instruments templates
- `tests/`: unit tests for compete, optimization modes, stack validation, Lean 4, platforms, and lint
- `scripts/`: install, sync, lint, and full verification checks
- `plugins/b3ehive/`: Codex & Antigravity plugin bundle (`.codex-plugin/plugin.json` + `plugin.json`)
- `docs/`: [concepts](docs/concepts.md), [blueprint](docs/blueprint.md), [platforms](docs/agent-platforms.md), [Codex plugin](docs/codex-plugin.md), [getting started](docs/getting-started.md), [skill selection](docs/skill-selection.md), [rubric](docs/rubric.md), [migration](docs/migration-v1-v2.md), and [writing style](docs/writing-style.md)

## Name And License

`b3` = Blueprint, Batch, Behavior. `hive` = swarm intelligence.

MITNC-1.0 (MIT + No Claude, `LicenseRef-MITNC-1.0`) © Weiyang ([@weiyangzen](https://github.com/weiyangzen))
