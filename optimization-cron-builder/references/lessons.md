# Optimization Lessons

| v1 rule | v2 location |
|---|---|
| Overview, workflow, AR blueprint, per-item docs | SKILL.md Design Mode; `design-mode.md` |
| Optimization guard and cron space guard | `substrate-cron.md` |
| Agent platform compatibility and runner templates | `substrate-cron.md` Agent Runner; `config.yaml` |
| Batch rules ("Prefer exactly 5 workers") | `design-mode.md`; now a `DECIDE` line |
| Repair rules, repair playbook | `design-mode.md` |
| Looper embed rules | `core.md` Compose; `loop.md` |
| Output discipline | `core.md` Practice: Write |

New in v2: measured mode, oracle contract, hypothesis ledger, instruments.
Origin: a90ad1a (disk guards), d04c918 (output discipline).

## 2.2.0

`B3_STATS` statistics rule, toolchain-closure identity, direction and lineage columns.

## 3.2.0

Added four iterative optimization modes alongside `measured` and `design`:
- Mode 1 (`open`): `self-grill -> patch blueprint -> fix` across `N` rounds (`references/open-and-blind-mode.md`).
- Mode 1.X (`ngp-boost`): Non-Greedy Probing Boost (`3-good [3x accelerate] / 1-bad [inhibit] / 1-weird [grace trial]`) over a bounded candidate zoo of size `Z` (`references/ngp-boost-mode.md`).
- Mode 2 (`rubric`): closed-loop weighted rubric (with optional Cartesian product construction) and `good`/`mid`/`poor` evidence-backed scoring (`references/rubric-mode.md`).
- Mode 3 (`blind-review`): deferred post-hoc anonymized blind review across all Mode 1 rounds after open optimization ends (`references/open-and-blind-mode.md`).
- Mechanical CLI engine in `scripts/optimization_modes.py` (exposed as `bin/b3ehive optimize`).

## 3.3.0

- Name the original digest and the comparison score explicitly. On the
  32-case development set, both model families initially kept a tie over
  a weaker last attempt. Both reverted it with the ordered decision table.
- Use `well-v1` only when gaps should not cancel. On the five-item template,
  546 of 5,778 non-veto pairs reversed order. Recalibrate rather than copying
  a linear target. A score is not a master receipt.
- Reject invalid scout batches before state changes. Catastrophic loss beats
  grace. Keep raw paths private and bind review votes to the current seal.
