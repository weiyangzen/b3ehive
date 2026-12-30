---
name: learn-cron-builder
description: Learn a frozen source set at what/how/why depth, transform code, translate documents or pin a canon. 学习代码库、动机、迁移、翻译、规范子集、经验。
---

# Learn

First `references/core.md` (core v2) + `references/loop.md` (loop v2). Before claims lock scope, explicit or fuzzy subset and `Docs/learn/source_manifest.tsv` per `references/coverage-contract.md`. No credit without a row. Freeze target contract. Log `learn_depth` (default what; optional glob `depth_map`) and route in `route_decision.md` per `references/depth.md` and `references/route-policy.md`. Why requires high reasoning and independent review; unsupported V → I or reject.

- `understand`: mirror `files/<source_path>_learn.md` per file. Folder notes = subfolders + 1 mandatory root note. If even one file note is missing, leave its row `[ ]` and refuse cleanup. Neither a group summary nor a passing folder index replaces it. Empirical shards: `source_files * min_loc_per_learn_file <= est_loc <= budget`.
- `transform`: preserve source, trace mappings. `translate`: preserve structure, glossary and meaning. Both use mirrored rationale. Read `references/transform-contract.md` by mode for these three; include runtime/repair as needed.
- `canon`: `references/canon.md`. Pin MCP snapshots, licenses, shared contracts and `lean-toolchain` when applicable. Search `scripts/find_lesson.py` before acting; validate before adding, activate by recall. Record applied and helpful separately.

Keep `learn_checklist.md`, `todos_YYYYMMDD.md`, `file_learn_index.tsv`, `folder_learn_index.tsv`. Cleanup only after all `[x]`, exact coverage, indexes, mode checks and `scripts/check_depth.py --depth <level> [--map depth_map.tsv] <dir>` pass. Cron: `references/substrate-cron.md`. Harbor: `references/harbor.md` (default on; ask local/cf/ssh/off per task). History: `references/lessons.md`.
