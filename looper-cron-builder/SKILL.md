---
name: looper-cron-builder
description: Attach an external loop to an item, metric or surface; govern leases, shared capacity, effects, reward and ROI. 循环粒度、预算、收益、暂停恢复。
---

# Looper

First `references/core.md` (core v2) + `loop.md` (loop v2). Use only for explicit granularity or governance. Inspect DAG, metrics, oracles and limits. Attach to target + oracle/monitor (`<blueprint_id>#<item_id>` for stacks). Read only applicable objects in `references/schemas.md`.

1. Operator signals precede leases; cancel/drain/pause block. Reclaim expired/dead leases; refill DAG before attempts and heavy reports. One global envelope. Rank by priority, ROI, reward recency and urgency. Nested spend rolls up.
2. Apply SideEffectGate before publishing, spend/network, broad writes/deletes, protected paths, secret exposure or identity writes; not ordinary owned edits/reads. Lean proof errors → `repair_required`.
3. Parent classifies evidence. Primary reward clears no-reward count; secondary lowers it (new evidence IDs/keys, not renames/replay); negative/empty raises it. No state transition → record no-spend closeout. Never repeat unrewarded strategy. Replan before stall pause; unresolved third stall pauses.
4. Sanitize `Docs/looper/`; private state only ignored `.b3ehive/looper/` or `.cron/`. Generate broker, allocator, gates, signals, runner, ledgers, ROI, space guard, installer and cleanup per `references/substrate-cron.md`. Validate schemas, `VALIDATE_ONLY=1`, tiny manual tick, budget and `references/privacy-checklist.md` before install. Cleanup only after leases, spend, nested work, attachments and signals settle.

`B3_LOOPER_GOVERNANCE=off`: leases only. Durable PERFITRSI backend: `references/substrate-perfitrsi.md`. Harbor: `references/harbor.md` (default on; ask local/cf/ssh/off per task). History: `references/lessons.md`.
