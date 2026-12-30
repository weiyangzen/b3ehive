# b3ehive Docs

[中文](README.zh-CN.md)

Public documentation uses paired Markdown files:

- `*.md` is the default English canonical page.
- `*.zh-CN.md` is the Simplified Chinese page.
- Each pair links to its counterpart at the top.
- Keep technical names in English: `blueprint`, `DAG`, `skill`, `worker`,
  `master lane`, `validation gate`, `LooperLog`, and command names.

## Start Here

| Need | Page |
|---|---|
| Install b3ehive and make a first call | [Getting Started](getting-started.md) |
| Choose a skill for a task | [Skill Selection and Use](skill-selection.md) |
| Understand the v1 to v2 change | [v1 to v2 Migration](migration-v1-v2.md) |
| Write and review b3ehive documentation | [Writing Style](writing-style.md) |

Animated explainers live in [`diagrams/`](diagrams/). English pages use the
`.en.gif` files; Chinese pages use the others. Highlight order is illustrative,
not a real run.

## Documents

| English | 中文 |
|---|---|
| [Core Concepts](concepts.md) | [核心概念](concepts.zh-CN.md) |
| [Blueprint](blueprint.md) | [Blueprint 蓝图](blueprint.zh-CN.md) |
| [Harbor Archival & DAG-Hole Completion](harbor.md) | [Harbor 记录与 DAG 空洞重构](harbor.zh-CN.md) |
| [Unified RSI & Macro-NGP (6:3:1) + RaisinLang](rsi-and-macro-ngp.md) | [统一多轮 RSI、宏观 NGP 与 RaisinLang](rsi-and-macro-ngp.zh-CN.md) |
| [Multi-Layer, Factoring & Lean 4](multi-layer-and-anti-cartesian.md) | [多层蓝图、最小拆解与 Lean 4](multi-layer-and-anti-cartesian.zh-CN.md) |
| [Codex Plugin](codex-plugin.md) | [Codex Plugin](codex-plugin.zh-CN.md) |
| [Agent Platform Compatibility](agent-platforms.md) | [Agent 平台兼容性](agent-platforms.zh-CN.md) |
| [Getting Started](getting-started.md) | [开始使用](getting-started.zh-CN.md) |
| [Skill Selection and Use](skill-selection.md) | [Skill 选择与使用](skill-selection.zh-CN.md) |
| [Rubric Scoring and Migration](rubric.md) | [Rubric 评分与迁移](rubric.zh-CN.md) |
| [v1 to v2 Migration](migration-v1-v2.md) | [v1 到 v2 迁移](migration-v1-v2.zh-CN.md) |
| [Writing Style](writing-style.md) | [写作规范](writing-style.zh-CN.md) |

## Language Contract

- Add public-facing documents as language pairs.
- Link to the same-language page when possible.
- Complete a temporarily single-language topic before release.
- Keep each body in one language and use the top language link for its paired
  translation.
