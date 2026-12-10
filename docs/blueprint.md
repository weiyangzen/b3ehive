# Blueprint

[中文](blueprint.zh-CN.md)

For a first execution, read [Getting Started](getting-started.md) and
[Skill Selection and Use](skill-selection.md) first.

A blueprint is the single source of requirements, state, and dependencies for a
run. Guards read it to decide what is open, blocked, and acceptable.

The blueprint is the authority. A Gantt or todo view is a read-only projection.

## Item Grammar

```markdown
- [ ] [ITEM-030] title
  - depends_on: [ITEM-010, board#HW-041]
  - owned_paths: src/hal/, verify/gates/ITEM-030.sh
  - oracle: verify/gates/ITEM-030.sh
  - tier: T1
  - budget: loc<5000
  - est_loc: 3400
  - estimate_basis: measured reference module src/hal/ (~3400 non-blank LOC)
  - canon: [A2, SPEC-12§4.4]
```

| Field | Required | Meaning |
|---|---|---|
| id | yes | stable unique id |
| `oracle` | yes | gate command, or `review:<protocol>` run by a non-author |
| `depends_on` | no | ids this item needs; `other#ID` points into another blueprint and blocks acceptance only |
| `owned_paths` | no | the only paths a worker may change |
| `tier` | no | minimum evidence fidelity for `[x]`; lower evidence stops at `[_]` |
| `budget` | empirical | size cap (`loc<N <= cap`); required under v3.1 `budget_enforcement: "empirical"` |
| `est_loc` | empirical | measured/estimated non-blank LOC (`0 < est_loc <= budget`); prevents paper budgets |
| `estimate_basis` | empirical | concrete empirical citation (measured baseline LOC, file count, or reference path) |
| `source_files` | learn shard | file count for 1:1 `Docs/learn/` shards; enforces `source_files * min_loc_per_learn_file <= est_loc <= budget` |
| `canon` | no | canon ids that govern the item's design |
| `layer` | no | strict layer gate: lower layers close first |

## States

| Mark | Meaning | Who sets it |
|---|---|---|
| `[ ]` | open or rejected | blueprint author, master |
| `[_]` | submitted with a receipt | controller after harvest |
| `[x]` | accepted after a re-run | master |

Cleanup needs zero `[ ]` and zero `[_]`. Words such as blocked or paused are
telemetry and never replace a mark.

## Rules

- One authority per run; derived todos and the Gantt projection are read-only.
- An item without an oracle gets a parent item that builds it.
- Duplicate ids, missing dependencies, cycles, and unknown marks fail
  validation.
- A parent closes only when every child is `[x]`.
- A guard may split an item stuck across ticks into children.
- An `[I]` canon fact blocks dependent acceptance until a gate confirms it.

## Multi-Layer Stacks, Occam Factoring, And Lean 4

Stay on one blueprint when it fits cleanly. When multiple targets share a
platform, bind `master` / `platform` / `leaf` blueprints through
`blueprint_stack.json`, target 2,000–5,000 LOC items, promote shared
capabilities only when reuse beats constant overhead `k`, and check with
`bin/b3ehive validate stack|boundaries` and `bin/b3ehive verify-lean stack`.
High-value formal contracts may declare `oracle: lean:<Module>.<Theorem>`.
Detail: [Multi-Layer Blueprints, Occam Factoring, And Lean 4](multi-layer-and-anti-cartesian.md).

## Lifecycle

```text
bootstrap [ ] → claim → submit [_] → master re-run → accept [x] → cleanup
                               └→ reject [ ] with notes → next generation
```

![Acceptance lifecycle](diagrams/accept.en.gif)

`reject` returns the item from the master to `[ ]`. The side rail is authority,
not an alarm. The highlight order is illustrative.

## By Skill

| Skill | Blueprint |
|---|---|
| execution | requirements plus checklist in one Markdown file |
| learn | `learn_checklist.md` derived from a locked `source_manifest.tsv` |
| optimization | `Stage_*_AR_Blueprint.md` (design) or an oracle contract plus hypothesis ledger (measured, normally serial) |
| compete | a decided question type, m, k, and oracle |
| looper | optional external loop specs attached to items, metrics, or surfaces |
