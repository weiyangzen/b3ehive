# Harbor Normative Recording & DAG-Hole Reconstruction

[中文](harbor.zh-CN.md)

`b3ehive v3.5.0` adds an optional, default-on **Harbor (`Harbor 1.0` + `ATIF v2`)**
recording subsystem (`bin/b3ehive harbor`, `scripts/harbor_recorder.py`) that
captures immutable blueprints, verbatim agent/subagent raw sessions, per-item
execution records, DAG-hole reconstructed Harbor capsules, and cold-storage
archives.

## 1. Five Rules (`0..4`)

| Rule | Contract | Mechanical Enforcement |
|---|---|---|
| **0. Toggle & Per-Task Ask** | `B3_HARBOR=on\|off` (default `on`). Ask the user before **every independent task** where to cold-store Harbor: `local`, `cf` (Cloudflare R2), `ssh` (remote SSH path), or `off`. | `b3ehive harbor init` fails closed (exit `3`) with a structured storage prompt when `--storage` is omitted in non-interactive mode. |
| **1. Standalone Directory** | Store Harbor in an independent directory `<harbor_root>/` outside repository source trees and worker workspaces. | Rejects initializing inside a `.git` repo root or source directory (`src/`, `lib/`, `tests/`). |
| **2. Original Blueprint & Full Raw Sessions** | Freeze verbatim `blueprint/original_blueprint.md` (plus `dag.json`, `raw_prompt.md`, `specs/`) and record complete verbatim transcripts for every agent and subagent in `rawsessions/`. | Append-only `rawsessions/` refuses duplicate `session_id`; `validate` checks SHA-256 immutability of `original_blueprint.md` and every `raw_transcript.jsonl`. |
| **3. Per-Item Agent / Subagent Execution** | Bind parent agent sessions, subagent sessions (`parent_session_id`), workspace snapshots, solution artifacts, oracle receipts, and `inspiration_links.json` to `items/<item_id>/`. | `record-item` persists `execution.json`, `inspiration_links.json`, and checksummed `receipts/`. |
| **4. Harbor Materialization & DAG-Hole Completion** | Organize normative Harbor capsules (`capsules/<item_id>/`) and reconstruct DAG task holes (e.g. `b3e-math` cross-branch lemma inspirations, skipped ancestors, orphan sessions). | `audit-holes` detects all 5 hole classes; `materialize` writes `dag_augmented.json`, stages read-only `/app/context/`, stitches `ATIF-v2` `trajectory.json`, enforces anti-spoiler checks, and seals `SHA256SUMS`. |

## 2. Independent Directory Layout

```text
<harbor_root>/
├── harbor_manifest.json          # Storage target (local|cf|ssh), toggle state, SHA-256 pins
├── blueprint/
│   ├── original_blueprint.md     # Verbatim immutable original blueprint
│   ├── dag.json                  # Original parsed DAG
│   ├── dag_augmented.json        # Reconstructed DAG with typed inspiration_graft / bridge edges
│   ├── raw_prompt.md             # Original task prompt
│   └── specs/                    # Frozen specs, rubrics, stack manifests
├── rawsessions/
│   ├── index.jsonl               # Append-only SHA-256 session index
│   └── <session_id>/
│       ├── meta.json             # Agent role, parent_session_id, item_id, model
│       ├── raw_transcript.jsonl  # Verbatim immutable raw events
│       └── atif_v2.json          # Normalized ATIF v2 view
├── items/<item_id>/
│   ├── execution.json            # Agents/subagents, workspace snapshot, oracle, reward
│   ├── inspiration_links.json    # Cross-branch / external lemma or insight links
│   └── receipts/                 # Checksummed oracle receipts
├── capsules/<item_id>/
│   ├── task.toml                 # Harbor 1.0 config + hole_reconstructed flag
│   ├── instruction.md            # Spoiler-free objective + reconstructed /app/context/ refs
│   ├── environment/              # Dockerfile + env_manifest.json + optional context/ (0 tests/, 0 solution/)
│   ├── workspace/                # Clean pre-item workspace baseline
│   ├── solution/solve.sh         # Isolated reference solution
│   ├── tests/test.sh             # Writes 1/0 to ${HARBOR_REWARD_FILE:-/logs/verifier/reward.txt}
│   ├── trajectories/
│   │   ├── trajectory.json       # Causally stitched ATIF v2 trajectory
│   │   └── hole_reconstruction.json
│   └── result.json
├── dag_holes_report.json
├── instances.jsonl
├── metadata.jsonl
└── SHA256SUMS
```

## 3. DAG Task-Hole Completion (`b3e-math` & Multi-Agent Runs)

During complex campaigns such as `b3e-math`, an agent proving `MATH-002` often
reuses a lemma or tactic discovered in an unlinked sibling branch `MATH-001` or
`lemma_bank/`. Packaging `MATH-002` directly creates a **causal hole**: an
isolated replay agent lacks that prerequisite context.

`b3ehive harbor audit-holes` detects five hole classes:

1. `cross_branch_inspiration`: item cites an inspiration outside its declared `depends_on` transitive closure.
2. `missing_item_session`: DAG node has no linked agent/subagent session.
3. `unmet_dependency_capsule`: declared ancestor has no recorded item/session.
4. `orphan_session`: raw session is unattached to any blueprint item.
5. `missing_replay_surface`: missing standalone `solution/` or `tests/` oracle.

`b3ehive harbor materialize` reconstructs Harbor **without mutating
`original_blueprint.md` or `rawsessions/`**:

- Adds typed `inspiration_graft` / `synthetic_bridge` edges in `blueprint/dag_augmented.json`.
- Stages read-only prerequisite references under `capsules/<id>/environment/context/` (copied to `/app/context/` in `Dockerfile`, never leaking `solution/` or `tests/`).
- Stitches a causally continuous `ATIF-v2` trajectory linking grafted upstream discovery steps (by `source_session_id` + SHA-256) ahead of the item's execution trace.

## 4. Cold Storage Export (`local` / `cf` / `ssh`)

```bash
# Local standalone archive
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage local --dest /Volumes/archive/harbor

# Cloudflare R2 cold storage (wrangler / rclone / aws s3 --endpoint-url)
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage cf --dest r2://b3ehive-harbor/campaigns

# Remote SSH cold storage (rsync --checksum + remote SHA256SUMS verify)
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage ssh --dest ops@archive.example:/srv/harbor
```

Add `--dry-run` to inspect the exact transfer commands without transmitting data.
