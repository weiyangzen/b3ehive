# b3ehive

[中文](README.zh-CN.md)

**Five swarm skills. One law. One loop. Verified in Lean 4.**

[![Version: v3.3.0](https://img.shields.io/badge/Version-v3.3.0-brightgreen)](CHANGELOG.md)
[![Lean 4.34](https://img.shields.io/badge/Lean-4.34.0-blueviolet)](formal/b3elean/)
[![Codex](https://img.shields.io/badge/Codex-Skill-blue)](https://github.com/openai/codex)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Skill-orange)](https://docs.anthropic.com/en/docs/claude-code)
[![Cursor](https://img.shields.io/badge/Cursor-Skill-black)](https://cursor.com)
[![Grok Build](https://img.shields.io/badge/Grok%20Build-Skill-red)](https://x.ai/cli)
[![opencode](https://img.shields.io/badge/opencode-Skill-green)](https://opencode.ai)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://openclaw.ai)
[![Hermes](https://img.shields.io/badge/Hermes-Skill-purple)](https://hermes-agent.nousresearch.com)
[![Antigravity](https://img.shields.io/badge/Antigravity-Skill%20%2B%20Plugin-4285F4)](https://antigravity.google/docs/skills)
[![Pi](https://img.shields.io/badge/Pi-Skill-teal)](https://pi.dev)
[![OMP](https://img.shields.io/badge/OMP-Skill-indigo)](https://github.com/can1357/oh-my-pi)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

b3ehive arranges coding agents into a hive. Each skill is a different arrangement
for a different kind of work. All five obey one short law, share one attempt
loop, and accept nothing they have not re-run.

## What's New in v3.3.0

Optimized by `gpt-6.3-astra xhigh`.

- **Less to read.** The five skill entry files went from **9,047 to 2,304 tokens (−74.5%)**. All six optimization modes remain. Loading `open` with its shared rules and required section went from 4,529 to 1,784 tokens. These are [static input counts](evals/README.md), not billing estimates.
- **A score that exposes weak spots.** Linear scoring remains the default. Opt in to `well-v1` when one strong result should not offset a major gap. With equal weights, `mid / mid` and `good / poor` both score 50 linearly. The new scores are **50 and 29.29**. [Run the example](docs/rubric.md).
- **Stricter acceptance.** Missing evidence earns no credit. A tie with the best verified result reverts. NGP rejects invalid batches and removes catastrophic probes before grace. Blind review hides source paths, drops self-votes and rejects duplicate votes.

**Upgrading from v3.2?** Save the full digest from `rubric-validate` before work. Pass it to `rubric-score --expected-sha`. Start a fresh ledger for a new digest or a legacy short hash. Replay the baseline and recalibrate targets before switching formulas. See the [migration guide](docs/rubric.md) and [changelog](CHANGELOG.md).

## The Five

| Skill | When | Arrangement |
|---|---|---|
| [`compete`](compete-cron-builder/SKILL.md) | one-round proposal comparison, a root cause, an audit | one bounded parallel comparison; oracle first, then blind review, then votes without self-votes; or a deduplicated union of findings |
| [`execution`](execution-cron-builder/SKILL.md) | a long implementation or multi-target stack | one blueprint or `master` / `platform` / `leaf` stack as a DAG; Occam factoring; isolated workers; `b3elean` certification; the master accepts |
| [`learn`](learn-cron-builder/SKILL.md) | unknown code, migration, translation, outside knowledge | a locked manifest mapped one to one, or a pinned canon; depth `what`, `how`, or `why` |
| [`optimization`](optimization-cron-builder/SKILL.md) | faster, smaller, cheaper, cleaner, or higher quality | six modes: `measured` benchmark ratchet, `design` research, `open` self-grill (`N` rounds), `ngp-boost` non-greedy 3-good/1-bad/1-weird probing with a size-`Z` zoo, closed weighted `rubric` (`good`/`mid`/`poor`), and deferred post-hoc `blind-review` |
| [`looper`](looper-cron-builder/SKILL.md) | external loop granularity or shared governance | an optional layer attached to an item, metric, or surface |

## How It Holds Together

```text
core/core.md ─────────── seven laws + verb lexicon ──┐
                                                     ├── copied into every skill
looper-cron-builder/loop.md ── the attempt loop ─────┘

SKILL.md  ── judgment: when, how to split, which oracle, which shape, when to stop
artifacts ── mechanics: gates, harnesses, receipts, hooks, cron and flow configs
```

Prompts carry judgment. Generated artifacts carry mechanics. A rule that must
never break becomes a generated check, not a repeated sentence.

![Hive: core and loop are copied into every skill](docs/diagrams/hive.en.gif)

`core` and `loop` are written once and copied into every skill. Mechanics land
in generated artifacts. The highlight order is illustrative.

## Seven Laws

1. **One authority.** One blueprint. `[ ]` open, `[_]` submitted, `[x]` accepted.
2. **Oracle first.** Each item names its judge before work begins.
3. **Cite before you claim.** Outside facts come from a pinned canon.
4. **Accept only what you re-run.** Receipts, recomputed metrics, fresh inputs.
5. **Lease before you spend.** No reward accrues toward pause.
6. **Isolate honestly.** One worker, one workspace, every request counted.
7. **Observe instruments; change them apart.**

Verbs carry authority. Workers *claim* and *submit*; oracles *measure*;
non-author reviewers *judge*; the master *accepts*, *rejects*, and *reverts*;
looper *leases*, *pauses*, and *retires*. A lint rejects any other pairing.

![Acceptance: reject returns the item; the side rail is authority](docs/diagrams/accept.en.gif)

`reject` returns the item from the master to `[ ]`. The side rail is authority,
not an alarm.

## The Loop

```text
attempt ─ receipt ─ validated_progress | repair_required | replan_required
   ▲                │                    user_action_required | wait | failed
   │   two stalls: replan obligation, cleared only by new evidence
   │   three stalls: pause
   └─ ratchet: keep only what beats the best accepted state; else revert
```

Shapes: `single`, `relay` (model families alternate, fresh sessions, the
repository is the memory), `review` (a fresh, read-only, non-author reviewer each
round), `lanes` (parallel attempts, compete selects). `B3_LOOP=full|single|null`
swaps the loop for ablation. The looper skill is an optional external layer
that sets loop granularity and governance.

![Loop: validated progress reaches the ratchet; repair tries again](docs/diagrams/loop.en.gif)

Validated progress reaches the ratchet; repair tries again. Two stalls open a
replan; three stalls pause. Rounds are illustrative.

## Outside Knowledge

- **Canon.** Learn builds pinned entries from documentation MCP servers, specs,
  datasheets, source, and curated wikis. Each entry records version, hash, level
  (`V` primary, `F` community, `I` inferred), license, and the decisions it
  governs. Skills cite entries when a decision needs them.
- **Instruments.** Profilers and analyzers are probed before use and listed in
  `instruments.tsv` with a diagnosis playbook.

b3ehive bundles no domain knowledge. Domain packs, such as a CUDA docs MCP
server, a kernel wiki, or an Nsight Compute skill, enter through canon and
instruments.

## RSI Example

[`examples/rsi-prompt.md`](examples/rsi-prompt.md) is a recursive
self-improvement example prompt. One loop improves a target under a frozen
oracle; a second loop improves the instruments doing the work (skills,
validators, scripts) through shadow-mode competition on the frozen eval set. The
master accepts every change, and every instrument change is revertible.

## Install

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

`--link` symlinks each skill to the checkout, so `git pull` updates every
platform. Without it, copies carry a version stamp that `bin/b3ehive doctor`
checks.

| Target | User skill path |
|---|---|
| Codex | `~/.codex/skills/<skill>/` |
| Claude Code | `~/.claude/skills/<skill>/` |
| Cursor | `~/.cursor/skills/<skill>/` |
| Grok Build | `~/.grok/skills/<skill>/` |
| opencode | `~/.config/opencode/skills/<skill>/` |
| OpenClaw | `~/.openclaw/skills/<skill>/` |
| Hermes | `~/.hermes/skills/<skill>/` |
| Antigravity (`agy`) | `~/.gemini/config/skills/<skill>/` (project: `.agents/skills/<skill>/`, plugin: `plugins/b3ehive/plugin.json`) |
| Pi (`pi`) | `~/.pi/agent/skills/<skill>/` (project: `.pi/skills/<skill>/`) |
| OMP (`omp`) | `~/.omp/agent/skills/<skill>/` (project: `.omp/skills/<skill>/`) |

Grokbot uses its own set: `unzip grokbot/grokbot-<skill>-skill.zip -d
~/.claude/skills/`, or `scripts/install_skills.sh --target grokbot`. Only
grokbot loads those skills, and their subagents run only as
`claude --dangerously-skip-permissions`. Details:
[docs/agent-platforms.md](docs/agent-platforms.md#grokbot-skill-set).

Codex plugin: `codex plugin marketplace add weiyangzen/b3ehive` then
`codex plugin add b3ehive@b3ehive`. Platform details:
[docs/agent-platforms.md](docs/agent-platforms.md).

## Start Here

- New installation: [Getting Started](docs/getting-started.md)
- Choose a task arrangement: [Skill Selection and Use](docs/skill-selection.md)
- Multi-layer stacks, Occam factoring, and `b3elean`: [Multi-Layer, Factoring & Lean 4](docs/multi-layer-and-anti-cartesian.md)
- Understand the v1 → v2 change: [v1 to v2 Migration](docs/migration-v1-v2.md)
- Write and review docs: [Writing Style](docs/writing-style.md)

## Use

```text
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in measured mode on this kernel. Compare
candidates serially and re-run the oracle after each candidate.
Use looper-cron-builder only when an external loop must set granularity or share
a weekly budget.
```

A competition from the shell:

```bash
bin/b3ehive compete --question-type precision \
  --oracle-command 'make check CANDIDATE={candidate_dir}' --oracle-runs 3 \
  "Pick the root cause of the failing scheduler test"
```

The runner comes from `B3EHIVE_AGENT_RUNNER`; `--mock` runs a dry competition.

![Use: pick an arrangement; the log shows the invocation](docs/diagrams/use.en.gif)

When a skill lights, the log shows the invocation from this page. The order is
illustrative.

There is no `b3ehive execution` or `b3ehive learn` command. Those names refer
to skills that an agent loads and follows. The CLI provides maintenance
commands and a direct competition runner.

## Check

```bash
bin/b3ehive --version                         # check the release before scoring
scripts/check_all.sh                          # sync, lint, unit tests, layout, platforms, b3elean self-check
bin/b3ehive doctor --repo .                   # stale installs and controllers
scripts/validate_stack.sh stack <manifest>    # multi-layer DAG, dag_ordered paths, boundaries, gantt
scripts/verify_b3elean.sh stack <manifest>    # Lean 4.34 b3elean certified check (--cert for kernel witness)
```

The [32 scenarios](evals/scenarios.json) include Chinese, non-code and adversarial
cases for every skill. In the [paired policy-choice check](evals/README.md),
Ministral went from 27/32 to 32/32 and Qwen from 29/32 to 32/32. These are
action choices on a development set, not end-to-end agent runs.

## v2 At A Glance

| | v1 | v2 |
|---|---|---|
| SKILL.md bodies | 11,461 words | 3,432 words |
| execution load per invocation | ~11.1k tokens | ~3.0k tokens |
| shared contract | ~3.8k tokens, inside looper | ~1.1k tokens, core + loop, copied into each skill |
| acceptance | self-test plus repository gates | oracle per item, receipts, master re-run, fresh inputs |
| outside knowledge | — | canon and instruments |
| optimization | research documents | measured mode plus design mode |
| compete selection | first ids; self-votes counted; keyword-guessed question type | oracle, blind review, votes without self-votes; caller decides |
| checks | vocabulary presence | structure and lexicon lint, unit tests, behavior evals |

Rules moved out of skill bodies live in each skill's `references/lessons.md`.

## What's New: v3.1 + v3.2 Major Upgrades

`v3.1.0` and `v3.2.0` ship two foundational upgrades together: **mechanical anti-paper-budget enforcement** for large blueprint stacks (`v3.1.0`), and a **six-mode iterative `optimization` engine plus 10-platform portability** (`v3.2.0`).

### v3.2.0 — Six-Mode `optimization` Engine + Antigravity / Pi / OMP

`optimization-cron-builder` moves beyond `measured` benchmarks and `design` research by adding **four structured iterative modes**, all backed by the zero-dependency CLI engine `optimization-cron-builder/scripts/optimization_modes.py` (`bin/b3ehive optimize`):

1. **Mode 1 (`open`) — Open-Ended Self-Grill Loop (`N` rounds):** repeats `self-grill (evidence-backed audit) -> patch blueprint (minor-append, preserving [x]) -> isolated fix -> master fresh re-run & ratchet`, recorded in `open_rounds.tsv`.
2. **Mode 1.X (`ngp-boost`) — Non-Greedy Probing Boost (`N` rounds, bounded zoo `Z`):** extends Mode 1 with a bounded candidate pool (`zoo`, size `<= Z`) and a `3-good / 1-bad / 1-weird` probing batch per round on a disjoint scout oracle:
   - **3 `good` (`3x` accelerate):** `step_mult = 3.0` exploitation, winner recombination, and contrastive extrapolation along `winners - losers`.
   - **1 `bad` (inhibit):** `step_mult <= 0.35` suppression into an inhibition ledger (blocked from retry without new evidence) and used as a negative repulsion anchor.
   - **1 `weird` (bounded trial + grace):** high-mechanism-distance or subprime exploration protected by `grace_rounds` and max-min diversity; promotes to `good` on `subprime_overtake`.
3. **Mode 2 (`rubric`) — Closed-Loop Weighted Rubric (`N` rounds):** freezes `rubric.json` (`rubric_sha256` tamper-locked; supports orthogonal Cartesian axis product generation with explicit `excluded_cells`), grades every criterion `good` / `mid` / `poor` (`好` / `中` / `差`) with mandatory evidence (missing evidence downgrades to `poor`), enforces `veto` hard-fail gates, and logs the full trajectory in `rubric_scores.tsv`.
4. **Mode 3 (`blind-review`) — Deferred Post-Hoc Blind Review on Mode 1:** runs all `N` open rounds untouched and seals every round snapshot; only after `open_phase_complete: true` does `blind-seal` shuffle and strip round numbers, timestamps, and self-grill prose for independent non-author blind review (`blind-unseal` drops self-votes, disqualifies failed/regressed rounds, and flags `over_optimization_detected` when an earlier round `k < N` beats round `N`).
5. **10 Portable Agent Platforms + Native Antigravity Plugin:** adds first-class **Antigravity (`agy`)**, **Pi (`pi`)**, and **OMP (`omp`)** install roots (`scripts/install_skills.sh --target antigravity|agy|pi|omp|all`), `bin/b3ehive doctor` checks, headless runner contracts in `core/substrate-cron.md` and `config.yaml`, and native Antigravity plugin discovery via `plugins/b3ehive/plugin.json`.

| Mode / Area | v3.1.0 | v3.2.0 |
|---|---|---|
| Mode 1 (`open`) | — | Open-ended `self-grill -> patch blueprint (minor-append) -> fix -> master re-run` repeated `N` rounds (`open_rounds.tsv`) |
| Mode 1.X (`ngp-boost`) | — | Non-Greedy Probing Boost over a bounded candidate zoo (`size Z`): `3 good` (`3x` accelerate) / `1 bad` (inhibit & contrastive repulsion) / `1 weird` (bounded trial + grace immunity) per round |
| Mode 2 (`rubric`) | — | Closed-loop optimization against a frozen weighted `rubric.json` (optional Cartesian axis product + `excluded_cells`), graded `good`/`mid`/`poor` with mandatory evidence and `veto` gates (`rubric_scores.tsv`) |
| Mode 3 (`blind-review`) | — | Runs Mode 1 (`open`) for `N` rounds untouched, then seals and runs anonymized independent blind review across all rounds after `open_phase_complete: true` to select the best round and catch over-optimization |
| Optimization CLI | — | `bin/b3ehive optimize <ngp-init\|ngp-plan\|ngp-update\|rubric-cartesian\|rubric-validate\|rubric-score\|blind-seal\|blind-unseal>` backed by `optimization-cron-builder/scripts/optimization_modes.py` |
| Agent platforms | 7 portable targets + `grokbot` | Added first-class **Antigravity (`agy`)**, **Pi (`pi`)**, and **OMP (`omp`)** install roots (`--target antigravity\|agy\|pi\|omp\|all`), headless runner contracts, `doctor` checks, and native Antigravity plugin manifest (`plugins/b3ehive/plugin.json`) |

### v3.1.0 — Empirical LOC Anti-Paper-Budget Gate & Strengthened Lean 4 Proof

Closes the `v3.0.0` loophole where an unsplit 20k+ LOC monolith or 300-file `learn` sweep could declare a paper `budget: loc<4800` and pass stack validation:

- **Empirical budget enforcement (`budget_enforcement: "empirical"` / `--strict-budget`):** requires `budget`, `est_loc` (`0 < est_loc <= budget <= cap`), and a verifiable `estimate_basis` anchor on every item.
- **1:1 `learn` shard floor:** requires `source_files` on 1:1 `Docs/learn/` shards and enforces `source_files * min_loc_per_learn_file <= est_loc <= budget` (default `60` LOC/file).
- **Monolith breadth guard & Lean 4 strengthening:** rejects non-`teardown`/non-`scaffolding` items spanning `> 8` distinct path prefixes, extends `B3ELean.ItemsBounded` in Lean `v4.34.0` to certify `0 < estLoc <= budgetLoc <= budgetCap`, and renders `Est / Budget` totals in Gantt output.

| Area | v3.0.0 | v3.1.0 |
|---|---|---|
| LOC budget gate | Optional `budget: loc<N <= 5000` string check only | `budget_enforcement: "empirical"` (`--strict-budget`) requires `budget`, `est_loc` (`0 < est_loc <= budget <= cap`), and concrete `estimate_basis` |
| 1:1 `learn` shard ceiling | Unchecked (could pack 400+ files into one item) | Requires `source_files` on 1:1 `Docs/learn/` shards with `source_files * min_loc_per_learn_file <= est_loc <= budget` (default `60` LOC/file) |
| Monolith breadth & Lean 4 | `ItemsBounded` checked `budgetLoc <= budgetCap` only | Scope-prefix monolith guard (`max_owned_prefixes_per_item=8`, `teardown`/`scaffolding` opt-out) + strengthened `B3ELean.ItemsBounded` and Gantt `Est / Budget` telemetry |

## What's New In v3.0.0

| Area | v2.3.1 | v3.0.0 |
|---|---|---|
| Blueprint topology | single flat blueprint | single blueprint or three-tier stack (`master` / `platform` / `leaf` via `blueprint_stack.json`) |
| Factoring principle | none | Occam / Kolmogorov factoring (`core/core.md` `Factor` + `promote`): target 2,000–5,000 LOC items; extract to `platform` only when `k + M + N < M * N` |
| Boundary checks | manual | `bin/b3ehive validate stack \| boundaries \| export-ir` (`dag_ordered` path non-interference, zero `leaf ↛ leaf` and `platform ↛ leaf`, Rule-of-Two) |
| Formal verification | — | in-repo `formal/b3elean/` (Lean `v4.34.0`, zero Mathlib): `bin/b3ehive verify-lean stack \| oracle \| self-check`, `leanchecker`, and standard-axiom allowlist |

Detail: [Multi-Layer, Factoring, And Lean 4](docs/multi-layer-and-anti-cartesian.md) and [CHANGELOG.md](CHANGELOG.md).

## What's New In v2.3.1

| | v2.2.0 | v2.3.1 |
|---|---|---|
| grokbot | shares the Grok Build install | own set: five `grokbot-<skill>` builds |
| package | skill directories | `grokbot/grokbot-<skill>-skill.zip`, `unzip ... -d ~/.claude/skills/` |
| who loads | any host that finds the skill | grokbot only; other hosts, `claude` subagents included, stop |
| subagent runtime | per platform, `auto` picks the first CLI | only `claude --dangerously-skip-permissions`; no fallback |
| other-host files | in every copy | Codex, Cursor, and Codex TUI transport files dropped |
| build | — | `scripts/build_grokbot.py`, reproducible, `--check` in `bin/b3ehive check` |
| install and doctor | seven targets | `--target grokbot`; `doctor` checks `grokbot-*` copies |

The flag removes every permission check, so `--add-dir` names the claim
workspace only. Full list: [CHANGELOG.md](CHANGELOG.md).

## Repository

- `core/`: shared law and substrate guide (sources of the copies)
- `formal/b3elean/`: zero-Mathlib Lean 4.34 formal specification and certified checker
- `*-cron-builder/`: the five skills
- `evals/`: behavior scenarios and ablation matrix
- `examples/`: the RSI example prompt
- `templates/`: blueprint, oracle, rubric, canon, instruments
- `tests/`: unit tests for compete, optimization modes, stack validation, Lean 4, platforms, and lint
- `scripts/`: install, sync, lint, checks
- `plugins/b3ehive/`: Codex & Antigravity plugin package (`.codex-plugin/plugin.json` + `plugin.json`)
- `grokbot/`: grokbot-only skill set and zip packages (generated)
- `docs/`: [concepts](docs/concepts.md), [blueprint](docs/blueprint.md),
  [platforms](docs/agent-platforms.md), [Codex plugin](docs/codex-plugin.md),
  [getting started](docs/getting-started.md), [skill selection](docs/skill-selection.md),
  [migration](docs/migration-v1-v2.md), and [writing style](docs/writing-style.md)

## Name And License

`b3` = Blueprint, Batch, Behavior. `hive` = swarm intelligence.

MIT © Weiyang ([@weiyangzen](https://github.com/weiyangzen))
