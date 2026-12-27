# Skill Selection and Use

[中文](skill-selection.zh-CN.md)

Choose a skill by the problem you need to solve. The five skills are not five
required stages. Use one skill when it is enough. Combine skills when the work
needs more than one arrangement.

```mermaid
flowchart TD
    A[Task] --> B{What is the main problem?}
    B -->|One-round parallel comparison| C[compete]
    B -->|Execute a long implementation| D[execution]
    B -->|Understand or transform a source scope| E[learn]
    B -->|Serial measured improvement or design| F[optimization]
    B -->|External granularity or shared governance| G[looper]
    B -->|Multi-board / large-repo Lean 4 campaign| H[b3e-math-macro]
    B -->|Single frontier Lean 4 theorem + S+ audit| I[b3e-math-micro]
```

The diagram is a quick choice aid. Read the sections below for the input,
output, and acceptance rule for each skill.

## `compete-cron-builder`

`compete` runs a single bounded comparison round. It evaluates parallel
candidates against one frozen question and selects or unions the results.

### Use it when

- several proposals can solve the same problem;
- you need a root-cause search;
- you need an audit or coverage sweep;
- you need to select a blueprint or execution plan.

### Do not use it when

- the correct implementation is already clear;
- the task needs one long implementation rather than a choice;
- there is no oracle or review protocol.

### Minimum input

- a frozen question;
- a question type such as `precision`, `coverage`, `audit`, `repair`,
  `blueprint`, or `execution_choice`;
- the candidate count and selected count;
- an oracle command or review protocol;
- an agent runner.

### Main output

The run produces candidates, receipts, measurements, selection evidence, and
either selected proposals or deduplicated findings.

### Prompt

```text
Use compete-cron-builder.
Question: find the root cause of the failing scheduler test.
Question type: precision.
Oracle: make check CANDIDATE={candidate_dir}.
Run the oracle three times and select one repair.
Do not count a candidate's own vote.
```

### Acceptance

The oracle runs first. A blind review and votes can follow. A candidate report
without a reproduction is not a valid audit finding.

### Common misuse

Do not use candidate id order as the selection rule. Do not call a collection of
unverified opinions a coverage result.

## `execution-cron-builder`

### Use it when

- the task has several dependent implementation items;
- workers need isolated workspaces;
- the run needs claims, receipts, checkpoints, or repair generations;
- the task must continue for a long time.

### Do not use it when

- one agent can safely complete a small change;
- the goal or acceptance rule is not clear;
- the task has no stable specification.

### Minimum input

- a goal and a repository scope;
- a blueprint path and item grammar;
- dependencies and owned paths;
- an oracle for every item;
- a platform, substrate, lifecycle, budget, and stop condition.

### Main output

The run produces an authoritative blueprint, isolated claims, worker
submissions, receipts, integration records, acceptance evidence, and a read-only
status projection.

### Prompt

```text
Use execution-cron-builder for this repository.
First inspect the repository instructions and dirty state.
Create a frozen blueprint for the implementation.
Every item must declare depends_on, owned_paths, oracle, tier, and budget.
Use a bounded lifecycle. Workers may submit; only the master may accept.
Re-run each oracle after integration.
```

### Acceptance

The master integrates a submission, re-runs the item's oracle at the required
tier, and records the evidence before it changes the item to `[x]`.

### Common misuse

Do not start workers before the specification is frozen. Do not let workers edit
the canonical blueprint or accept their own submissions.

## `learn-cron-builder`

### Use it when

- the source scope is unfamiliar;
- code or schema must be transformed;
- documents must be translated with structural parity;
- outside documents must become a pinned canon.

### Do not use it when

- the source scope is already understood;
- a short answer is enough;
- the task needs open-ended research without a locked scope.

### Minimum input

- a frozen source scope;
- a `source_manifest.tsv`;
- a target contract;
- a route decision;
- a traceability rule.

### Main output

The output can be one-to-one learning notes, transformed files, translated
documents, or a canon manifest with excerpts and hashes.

### Prompt

```text
Use learn-cron-builder in understand mode.
Lock the source scope to src/ and preserve its file and folder shape.
Create a source manifest before writing notes.
Every note must trace to a source row.
Leave source files unchanged.
```

### Acceptance

The manifest covers the scope exactly. Each output traces to a source row.
Translation preserves headings, anchors, links, code blocks, tables, and
glossary decisions.

### Common misuse

Do not replace a locked manifest with a list of files chosen after reading. Do
not treat a broad summary as proof of one-to-one coverage.

## `optimization-cron-builder`

`optimization` supports six modes chosen by the verification surface:

- `measured`: serial benchmark comparison under a frozen oracle contract (`B3_STATS` paired trials);
- `design`: architecture research against a stated design philosophy (`Stage_*_AR`);
- `open` (Mode 1): open-ended `self-grill -> patch blueprint -> fix` repeated `N` rounds;
- `ngp-boost` (Mode 1.X): open-ended Non-Greedy Probing Boost over a bounded candidate zoo of size `Z` (`3 good` at `3x` acceleration, `1 bad` inhibited, `1 weird` given a grace-protected trial);
- `rubric` (Mode 2): closed-loop optimization against a frozen weighted rubric (optional Cartesian product axes), graded `good` / `mid` / `poor` across `N` rounds;
- `blind-review` (Mode 3): runs Mode 1 (`open`) to completion first, then seals and runs independent anonymized blind review across all rounds to pick the true winner.

### Use it when

- the target is faster, smaller, cheaper, cleaner, or higher quality;
- a benchmark, weighted rubric, or non-regression gate can verify improvements;
- iterative self-grill, non-greedy zoo exploration, or post-hoc blind review is needed across `N` rounds;
- a design must be refined against a stated philosophy.

### Do not use it when

- no objective, rubric, or non-regression gate exists;
- the task is only a one-round proposal choice (`compete`);
- a single correctness fix has no iterative optimization goal.

### Minimum input

- `measured`: oracle contract, workload, baseline, tolerance, measurement method, instrument, and budget.
- `design`: design philosophy and stage blueprint.
- `open` / `blind-review`: target repository, non-regression gate, round cap `N` (plus blind reviewer protocol for Mode 3).
- `ngp-boost`: target repository, disjoint scout oracle, round cap `N`, and zoo cap `Z`.
- `rubric`: frozen weighted `rubric.json` (or Cartesian `axes.json`) with `good`/`mid`/`poor` anchors and round cap `N`. Choose [linear or `well-v1`](rubric.md) before you freeze the digest.

### Main output

- `measured`: before/after receipts, `hypotheses.tsv`, and accepted changes.
- `design`: authoritative AR blueprint and one research doc per accepted item.
- `open`: `open_rounds.tsv`, minor-appended blueprint items, and master-verified fixes.
- `ngp-boost`: `ngp_zoo_state.json`, `ngp_zoo_ledger.tsv`, inhibition ledger, and fresh-verified winning fix.
- `rubric`: `rubric_scores.tsv` score trajectory across `N` rounds and ratchet-verified fixes.
- `blind-review`: sealed per-round snapshots, `blind_selection.json`, and master-verified winning round.

### Prompt

```text
Use optimization-cron-builder in ngp-boost mode (N=4, zoo Z=5).
Run self-grill and 3-good (3x accelerate) / 1-bad (inhibit) / 1-weird (grace)
probing on the disjoint scout oracle, patch the blueprint, and fix cleanly.
Finalize on fresh oracle.full inputs before master acceptance.
```

### Acceptance

Baselines reproduce, frozen rubrics and contracts never drift (`rubric_sha256`),
unsubstantiated rubric grades downgrade to `poor`, deferred blind review starts
only after `open_phase_complete: true`, and only master fresh re-runs accept.
Pass the original full digest with `--expected-sha`. Compare only to the best
verified score for that digest. Log and revert ties. Stage anonymized copies
under the public aliases; `blind-seal` does not copy or sanitize file contents.

### Common misuse

Do not treat one local run or self-praise as proof. Do not edit a benchmark or
rubric after seeing round results. Do not leak round numbers or self-grill
commentary into Mode 3 blind review.

## `looper-cron-builder`

`looper` is an optional external layer. It defines the granularity and
attachment of a loop to an item, metric, or surface. The selected skill usually
handles its smallest work unit internally. Use `looper` when the loop itself
needs an explicit budget, side-effect policy, shared resource envelope, or
different attachment granularity.

### Use it when

- a loop must attach to an item, metric, or surface at an explicit granularity;
- a target needs repeated attempts;
- several loops share a budget;
- attempts need leases, side-effect gates, ROI, or pause rules;
- a long-running process needs controlled recovery.

### Do not use it when

- one bounded attempt is enough;
- the selected skill already handles the smallest work unit;
- there is no budget or stop condition;
- the task is a simple implementation or review.

### Minimum input

- a target and an oracle or monitoring source;
- a budget envelope;
- a lease policy;
- an attempt shape;
- side-effect rules;
- pause and resume conditions.

### Main output

The run produces loop specifications, leases, attempts, evidence rows, side
effect decisions, and governance decisions such as `continue`, `pause`,
`split`, `escalate`, or `retire`.

### Prompt

```text
Use looper-cron-builder to govern this benchmark improvement loop.
Each attempt needs a lease for time and tokens.
Pause after three stalled attempts.
Do not repeat the same strategy without new evidence.
Gate network, publish, delete, and protected-path side effects.
```

### Acceptance

Every attempt has a lease and evidence. Pending operator signals are handled
before new leases. A paused loop does not resume without new budget and a
changed strategy.

### Common misuse

Do not use a loop to hide an unclear goal. Do not run the same failed strategy
until the budget is gone.

## `b3e-math-macro` *(Bundled Companion)*

`b3e-math-macro` is a bundled Lean 4 formal-math companion skill 100% compatible with `b3ehive` `core v2` and `loop v2`. Use it to orchestrate $N$ leaderboards or a large Lean 4 repository from one unified `M`-slot pool:

- Phase 0: freeze upstream `sources/`, enforce answer-free zero-contamination mode, warm toolchains sequentially, and build a local `<50ms` symbol index.
- Phase 1: cluster all open theorems globally across `T1–T7` directions, `CatCore` morphism-equivalence families, lemma foundation degree, and `D0–D4` empirical tractability (never rejecting empirically solvable theorems as missing Mathlib).
- Phase 2: dispatch from one global slot cap `M` under a configurable priority sequence (`cost-first`, `harvest-first`, `sota-rank1`) with anti-starvation board floors and strict lifecycle escalation.
- Phase 3: distill verified lemmas into `lemma_bank/` canon, quarantine formalization bugs with `K / K` compilable `.lean` disproofs, and export after master S+ verification.

## `b3e-math-micro` *(Bundled Companion)*

`b3e-math-micro` is a bundled Lean 4 companion skill 100% compatible with `b3ehive` `core v2` and `loop v2`. Use it for individual `D3`/`D4` frontier theorems (`1,000–150,000+` LOC):

- Contract-First multi-file recursive trees (`Submission.lean ≤ 200L`, frozen `Spec.lean`, `800–3,500L` leaf modules with `.olean` freeze and automatic subdivision).
- `CatCore` minimal concrete micro-theories and `C++ -O3`/SAT witness discovery certified via pure kernel `decide`/`rfl` (never `native_decide`).
- Leaf-isolated escalation (`SKELETON_OK` / `LOW_ERR_0_SORRY`) and NGP `3+1+1` probing on stalled atomic leaves.
- Mandatory **S+ Zero-Controversy Completion & Verification**: baseline `A+` hygiene, official unmodified board verifier + independent dual-file Lean kernel `defeq` comparator, `0 set_option` default-budget compliance, `K / K` compilable formalization-bug disproofs, and cold clean-environment rebuilds.

## Combining Skills

Use the smallest combination that matches the work:

```text
learn → execution
compete → execution
optimization → execution
looper → add external granularity or governance to a compete, execution, or optimization run
b3e-math-macro → b3e-math-micro (campaign DAG dispatches D3/D4 frontier theorems to recursive micro-prover + S+ audit)
```

The combination is a workflow choice. It is not a requirement to load all five
skills.
