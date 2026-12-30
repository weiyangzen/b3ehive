# b3ehive Harbor Protocol (`B3_HARBOR=on|off`, default `on`)

Optional normative Harbor recording (`Harbor 1.0` + `ATIF v2`) for verifiable
task archival, replay, and RL/evaluation distillation.

## Five Rules (`0..4`)

0. **Toggleable, default ON, ask per independent task.** `B3_HARBOR` defaults
   to `on`. Before starting every independent task, ask the user where to
   cold-store this task's Harbor archive:
   - `local`: standalone local directory (e.g. `./harbor/<task_id>`)
   - `cf`: Cloudflare R2 cold storage (`r2://<bucket>/<prefix>`)
   - `ssh`: remote SSH archive (`user@host:/path/to/harbor`)
   - `off`: disable Harbor recording for this task (`B3_HARBOR=off`)
   Freeze the decision in `harbor_manifest.json` (`DECIDE harbor_storage=...`).
   `bin/b3ehive harbor init` fails closed (exit `3`) if storage is not set.
1. **Independent standalone directory.** Store Harbor in its own directory
   `<harbor_root>/` outside repository source trees and worker workspaces.
2. **Immutable original blueprint + full raw sessions.** Freeze the verbatim
   original blueprint (`blueprint/original_blueprint.md`, `dag.json`,
   `raw_prompt.md`, `specs/`) and append every agent and subagent transcript
   verbatim under `rawsessions/<session_id>/raw_transcript.jsonl` + `atif_v2.json`.
   Never edit or prune `original_blueprint.md` or `rawsessions/`.
3. **Item execution linkage.** Bind each blueprint item's parent agent sessions,
   subagent sessions, workspace baseline, oracle receipts, solution artifacts,
   and cross-branch `inspiration_links.json` under `items/<item_id>/`.
4. **Normative Harbor capsules + DAG-hole completion.** Materialize clean,
   spoiler-free capsules under `capsules/<item_id>/` (`task.toml`,
   `instruction.md`, `environment/Dockerfile`, `workspace/`, `solution/solve.sh`,
   `tests/test.sh` writing `1`/`0` to `$HARBOR_REWARD_FILE`,
   `trajectories/trajectory.json`, `result.json`).
   When real execution creates **DAG task holes** — such as `b3e-math` proofs
   borrowing a lemma or inspiration from another branch/board (`cross_branch_inspiration`),
   hollow skipped ancestors (`missing_item_session` / `unmet_dependency_capsule`),
   or missing replay surfaces — run `audit-holes` and `materialize` to:
   - write `blueprint/dag_augmented.json` with typed `inspiration_graft` /
     `synthetic_bridge` edges while keeping `original_blueprint.md` intact;
   - stage read-only prerequisite context under `environment/context/` (never
     copying `solution/` or `tests/` into `environment/`);
   - stitch a causally continuous `ATIF-v2` trajectory (`trajectories/trajectory.json`)
     and `trajectories/hole_reconstruction.json` pointing by SHA-256 into `rawsessions/`;
   - seal `instances.jsonl`, `metadata.jsonl`, and `SHA256SUMS`, pass `validate`,
     and archive to the frozen `local` / `cf` / `ssh` cold-storage target.

## CLI (`bin/b3ehive harbor`)

```bash
bin/b3ehive harbor prompt-storage --task-id <ID> [--interactive]
bin/b3ehive harbor init --task-id <ID> --harbor-dir <DIR> --storage local|cf|ssh|off [--dest <DEST>] --blueprint <BP.md>
bin/b3ehive harbor record-session --harbor-dir <DIR> --session-id <SID> [--parent-session-id <PID>] --item-id <ITEM> --transcript <FILE>
bin/b3ehive harbor record-item --harbor-dir <DIR> --item-id <ITEM> --agent-session <SID> [--inspiration-json <INSP.json>] ...
bin/b3ehive harbor audit-holes --harbor-dir <DIR>
bin/b3ehive harbor materialize --harbor-dir <DIR>
bin/b3ehive harbor validate --harbor-dir <DIR>
bin/b3ehive harbor archive --harbor-dir <DIR> [--dry-run]
```
