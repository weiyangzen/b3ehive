# b3ehive Codex & Antigravity 插件

[English](README.md)

五个核心蜂群 skill 外加两个附带且 100% 兼容 `b3ehive` 的 `b3e-math` 形式化数学配套 skill，全部共守一律（`core.md`）、共用一环（`loop.md`），同时提供 Codex（`.codex-plugin/plugin.json`）与 Antigravity（`plugin.json`）原生插件清单。

| Skill | 类型 | 用于 |
|---|---|---|
| `compete-cron-builder` | 核心 | 难抉择、修复搜索、审计、覆盖；oracle 优先择选 |
| `execution-cron-builder` | 核心 | 单份蓝图或三层栈化 DAG；worker 隔离；Lean 4 与 master 验收 |
| `learn-cron-builder` | 核心 | 理解、转换、翻译、建 canon |
| `optimization-cron-builder` | 核心 | 六模式：`measured`、`design`、`open` 开放自检、`ngp-boost` 非贪心探索池、加权 `rubric` 与延后 `blind-review` |
| `looper-cron-builder` | 核心 | 共享 loop 与预算治理 |
| `b3e-math-macro` | 附带（`b3e-math`） | 多榜单 / 大仓 Lean 4 编排（`T1–T7` 聚类、`CatCore` 压缩、统一 `M` 槽池 DAG、引理蒸馏与 master S+ 终验） |
| `b3e-math-micro` | 附带（`b3e-math`） | 单题超难 Lean 4 定理递归拆解（`800–3,500` LOC 多文件树、`CatCore` 微理论、C++/SAT 证人、NGP `3+1+1` 与 S+ 内核 `defeq` 补全校验） |

```bash
codex plugin marketplace add weiyangzen/b3ehive
codex plugin add b3ehive@b3ehive
```

安装后新开 Codex 线程。`skills/` 下为生成副本；改根目录 skill 后运行 `scripts/sync_codex_plugin.sh`。完整说明见仓库 [README](../../README.zh-CN.md)。
