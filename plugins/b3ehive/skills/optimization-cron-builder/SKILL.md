---
name: optimization-cron-builder
description: Iterative optimization by benchmark, design research, open self-grill, NGP-Boost zoo, weighted rubric or deferred blind review. 性能优化、架构、自检、加权评分、盲审。
---

# Optimization

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Decide mode first; log ambiguity. Freeze oracle/protocol and round cap. Read the chosen sections:

- `measured` benchmark → `references/measured-mode.md`. Serial ABBA/BAAB, interval clears minimum effect. Lanes only for one independent comparison.
- `design` philosophy → `references/design-mode.md`. One `Docs/Stage_*_AR_Blueprint.md`, ≤100 items, keep/rebuild by layer; one research doc each, no product edits.
- `open` 1 → `references/open-and-blind-mode.md` §1. Clean round_0 → self-grill → minor append → isolated fix → verify. `open_rounds.tsv`.
- `ngp-boost` 1.X → open §1 + `references/ngp-boost-mode.md`. Disjoint scouts, 3 good / 1 bad / 1 weird. Zoo ≤Z; full fresh final.
- `rubric` 2 → `references/rubric-mode.md`. Master pins `--expected-sha`. Grade all; missing evidence → poor; poor veto blocks. Log even on revert.
- `blind-review` 3 → both sections of `references/open-and-blind-mode.md`. Seal snapshots including baseline. No reviewers until open ends; anonymize, discard self-votes, rerun winner.

Helpers: `scripts/optimization_modes.py --help`. Cron/runners: `references/substrate-cron.md`. History: `references/lessons.md`.
