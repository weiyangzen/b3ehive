# Optional Durable PERFITRSI Substrate for Looper

On-demand option for `looper-cron-builder` when a repository requires
transactional SQLite WAL or PostgreSQL advisory-lock durability beyond local
shell/Python cron scripts.

## When To Use

- Multi-host or crash-sensitive paid execution queues where duplicate delivery
  or stale workers must never double-spend an external budget envelope.
- Long-running RSI campaigns needing monotonic `worker_fence` takeover, atomic
  `cases`/`tokens`/`micros` quota pre-reservation, and cryptographic receipt
  chaining (Ed25519 `source_key` + `receipt_key`).

## Boundary With `b3ehive`

- `b3ehive` keeps all upper-layer authority (`core v2`, `loop v2`, DAG,
  Macro-NGP `6:3:1`, `well-v1`, Lean 4, and Harbor).
- `PERFITRSI` (`B3_RSI_BIN=/abs/path/to/rsi`, pinned version) runs strictly as
  an optional durable worker & reconciliation backend:
  - `looper` leases map to atomic `rsi worker` quota reservations + `worker_fence`.
  - `SideEffectGate` maps to `lookup` / `absent` job reconciliation before retry.
  - Study unblind credentials remain strictly separate from master `[x]`
    acceptance (Law 1).

## Fallback

When `B3_RSI_BIN` is unset, `looper-cron-builder` uses its standard
zero-dependency generated cron/flock broker (`references/substrate-cron.md`).
