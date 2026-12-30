---
name: execution-cron-builder
description: Execute a blueprint DAG or multi-layer stack with isolated workers, oracle gates, Lean 4, master integration and cleanup. 蓝图执行、常驻池、反笛卡尔拆解、并行验收。
---

# Execution

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Controller protocol, not CLI. Default `single`; weak oracle or stalls → review/relay. Use `references/execution-pattern.md` by phase and `references/gate-rules.md` for generated validation.

1. §1–2: preserve dirty state; freeze local versioned spec + digest, block consequential unknowns. Validate explicit DAG. Each ID: `depends_on`, `owned_paths`, `oracle`, tier, budget, canon. Refresh read-only same-name Gantt every tick.
2. Prefer flat. Empirical `est_loc` + `estimate_basis`, stacks or Lean → `references/stack-and-factoring.md` before claims. `other#ID` blocks acceptance, not work. Single platform writer. Run `scripts/validate_blueprint_stack.py` stack/boundaries/export-ir; where justified `scripts/verify_lean.py` stack/`lean:*`.
3. §3–6: check pinned revision at each admission. Recheck card/paths/inodes at harvest. Fingerprint committed, staged, unstaged and untracked. Harvest before prune. Atomic lease per request, ≤1 outstanding/execution. Nested defaults off; authorized children count against all caps. `persistent_pool`: verify exact identity and death before replacing. Restore the target with one fresh `/goal` per vacancy. Never overlap generations or exceed the cap, even briefly. Storm/unauthorized continuation → breaker until audited reset.
4. §7–10: unlock before launch/slow work. Pure rules, one executor. Journal intent; retry only proved-absent transient effects with capped backoff. Keep session unless schema/history lost. No policy/budget/schema retries.
5. Refuse checkbox/oracle edits at harvest. Require master evidence commit in CI. Rerun integrated full tier, refresh all surfaces. Repair in fresh non-overlapping generation, switch family if possible. Three failures → block and replan/compete. Cleanup needs all `[x]`, passing gates and empty queues; `persistent_pool` also needs frozen/operator stop.

Choose in-session, cron+tmux or flow.
Codex workers follow `references/transport-codex-tui.md` in full. Other runners
follow `references/substrate-cron.md`.

- `references/transport-codex-tui.md`: Codex worker transport
- `references/harbor.md`: optional Harbor recording (default on; ask local/cf/ssh/off per task; DAG-hole completion)
- `references/lessons.md`: history
