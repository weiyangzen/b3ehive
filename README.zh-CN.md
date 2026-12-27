<div align="center">

# 🐝 b3ehive

**五核编排 + 附带 [`b3e-math-macro`](b3e-math-macro/SKILL.md) 与 [`b3e-math-micro`](b3e-math-micro/SKILL.md) 形式化数学双 Skill。**  
**一律，一环，Lean 4 形式化校验。**

[English](README.md) · [简体中文](README.zh-CN.md) · [开始使用](docs/getting-started.zh-CN.md) · [Skill 选择](docs/skill-selection.zh-CN.md) · [更新日志](CHANGELOG.md)

[![Version: v3.3.0](https://img.shields.io/badge/Version-v3.3.0-brightgreen)](CHANGELOG.md)
[![Skills: 5 核心 + b3e-math-macro & micro](https://img.shields.io/badge/Skills-5%20%E6%A0%B8%E5%BF%83%20%2B%20b3e--math--macro%20%26%20micro-0ea5e9)](#bundled-b3e-math-skills)
[![PutnamBench: 672/672 S+ 已打穿](https://img.shields.io/badge/PutnamBench-672%2F672%20S%2B%20%E5%B7%B2%E6%89%93%E7%A9%BF-16a34a)](#verified-benchmark-results)
[![Lean 4.34](https://img.shields.io/badge/Lean-4.34.0-blueviolet)](formal/b3elean/)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20No%20Claude)-crimson.svg)](LICENSE)

[![Codex](https://img.shields.io/badge/Codex-Skill%20%2B%20Plugin-blue)](https://github.com/openai/codex)
[![Cursor](https://img.shields.io/badge/Cursor-Skill-black)](https://cursor.com)
[![Grok Build](https://img.shields.io/badge/Grok%20Build-Skill-red)](https://x.ai/cli)
[![opencode](https://img.shields.io/badge/opencode-Skill-green)](https://opencode.ai)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Skill-blue)](https://openclaw.ai)
[![Hermes](https://img.shields.io/badge/Hermes-Skill-purple)](https://hermes-agent.nousresearch.com)
[![Antigravity](https://img.shields.io/badge/Antigravity-Skill%20%2B%20Plugin-4285F4)](https://antigravity.google/docs/skills)
[![Pi](https://img.shields.io/badge/Pi-Skill-teal)](https://pi.dev)
[![OMP](https://img.shields.io/badge/OMP-Skill-indigo)](https://github.com/can1357/oh-my-pi)

[五核编排](#五核编排) · [`b3e-math-macro` 与 `b3e-math-micro`](#bundled-b3e-math-skills) · [实证打穿榜单](#verified-benchmark-results) · [结构](#结构) · [七律](#七律) · [循环](#循环) · [安装](#安装) · [使用](#使用) · [检查](#检查)

</div>

---

**b3ehive** 把编码 agent 编成守纪律的蜂群。五个领域无关的核心 skill 覆盖通用工程编排，另附带两个完全兼容 `b3ehive` 逻辑的 Lean 4 形式化数学配套 skill —— **[`b3e-math-macro`](b3e-math-macro/SKILL.md)** 与 **[`b3e-math-micro`](b3e-math-micro/SKILL.md)**。全部七个 skill（五核 + `b3e-math-macro` / `b3e-math-micro`）共守同一部短律（`core v2`），共用同一个尝试循环（`loop v2`），未经 master 复跑一概不收。

## 亮点更新

- **随仓附带 [`b3e-math-macro`](b3e-math-macro/SKILL.md) 与 [`b3e-math-micro`](b3e-math-micro/SKILL.md)（100% 兼容 `b3ehive` 逻辑）。** `b3e-math-macro` 负责多榜单与 Mathlib 级大仓的 Lean 4 战役编排（`T1–T7` 全局聚类、AST `CatCore` 态射压缩、统一 `M` 槽池 DAG 调度、连续升级阶梯与实时引理库蒸馏）；`b3e-math-micro` 负责单题超难定理（`1k–150k+` LOC）的 Contract-First `800–3,500` LOC 多文件递归拆解、`CatCore` 极简微理论、`C++ -O3`/SAT 证人认证、叶节点隔离 NGP `3+1+1` 探测与 **S+ 零争议补全校验**。两者严格绑定 `core v2` 与 `loop v2`，复用同一套安装、同步、lint、doctor 与插件体系。
- **前沿 Lean 4 数学榜单实证战果。** 基于 `b3e-math-macro` 与 `b3e-math-micro`，Zenkit Labs 已在 **S+ 级验证下正式打穿 `PutnamBench`（`672/672`，`100.0%` `lean-nosolution`）**（零题面改动、`246/246` 答案忠实度审查、仅标准公理、Ring-0 `raisin-lean` 独立双核复验），并在另外 **6 个榜单全部刷穿 100% 可证题**（`IMO-LeanProofBench v2`、`FATE-M`、`FATE-H`、`FATE-X`、`CombiBench` 与 `Lean-Eval SV`，新增 `483` 份 Master 零信任终验证明 + `29/29` 份可编译官方题面 Bug `.lean` 反证，正收口最终 S+ 双文件 `defeq` 与官方验证器封包；详见[实证打穿榜单](#verified-benchmark-results)）。
- **入口文本精简 74.5%（`v3.3.0`，由 `gpt-6.3-astra xhigh` 优化）。** 五个核心 skill 入口合计从 **9,047 降至 2,304 tokens**，六种优化模式全部保留。以 `open` 为例，算上共享规则和必读章节，从 4,529 降至 1,784 tokens（[静态输入计量](evals/README.zh-CN.md)）。
- **势阱评分（`well-v1`）与更严验收。** 默认仍为线性评分；若不希望长处掩盖明显短板，可启用 `well-v1`（等权时「中 / 中」与「好 / 差」线性分均为 `50`，势阱分分别为 **`50` 与 `29.29`**，详见 [docs/rubric.zh-CN.md](docs/rubric.zh-CN.md)）。缺证据不得分，与已验证最佳分打平即回退；NGP 在宽限期前先淘汰灾难性探针；盲审隐藏源路径并丢弃自投和重复票。

---

## 五核编排

面向任意代码库与工程任务的五个通用核心 skill：

| Skill | 适用场景 | 编排方式 |
|---|---|---|
| [`compete-cron-builder`](compete-cron-builder/SKILL.md) | 单轮方案比较、根因排查、审计 | 一轮有边界的并行比较；先 oracle，次盲审，再计票（自投作废）；或发现去重取并集 |
| [`execution-cron-builder`](execution-cron-builder/SKILL.md) | 长程实现或多目标矩阵 | 单份 blueprint 或 `master` / `platform` / `leaf` 三层栈化 DAG；奥卡姆最小拆解；worker 隔离；`b3elean` 认证；仅 master 验收 |
| [`learn-cron-builder`](learn-cron-builder/SKILL.md) | 陌生代码、迁移、翻译、外部知识 | 锁定 manifest 一一映射，或建 pinned canon；深度可选 `what`、`how`、`why` |
| [`optimization-cron-builder`](optimization-cron-builder/SKILL.md) | 更快、更小、更省、更简或更高质量 | 六模式：`measured` 冻结测量、`design` 设计研究、`open` 开放自检（`N` 轮）、`ngp-boost` `3好/1坏/1奇怪` 候选池、`rubric` 加权封闭评分（`linear` / `well-v1`）、延后 `blind-review` |
| [`looper-cron-builder`](looper-cron-builder/SKILL.md) | 外挂 loop 粒度或共享治理 | 挂到 item、metric 或 surface 的可选治理层，负责租约、副作用门禁、ROI 与暂停恢复 |

---

<a id="bundled-b3e-math-skills"></a>
## 附带配套 Skill：`b3e-math-macro` 与 `b3e-math-micro`

> **完全兼容 `b3ehive` 逻辑。** `b3e-math-macro` 与 `b3e-math-micro` 是随 `b3ehive` 附带的 Lean 4 形式化数学专精 skill。它们完整继承同一份 `references/core.md`（**core v2**）、`references/loop.md`（**loop v2**）、`references/substrate-cron.md`、动词授权定词表、结构 lint、多平台安装器、`doctor` 与 Codex/Antigravity 插件包，在不改动任何核心律条的前提下将蜂群编排无缝落到数学形式化证明与核级校验场景。

| 附带 Skill | 定位范围 | 复用的 `b3ehive` 核心原语 | 核心能力 |
|---|---|---|---|
| [`b3e-math-macro`](b3e-math-macro/SKILL.md) | 多榜单与 Mathlib 级大仓 Lean 4 战役编排 | `execution` DAG + `looper` 统一 `M` 槽租约 + `learn` canon 蒸馏 | Phase 0 无答案零污染隔离与逐榜契约；Phase 1 全局 `T1–T7` 方向树 × `CatCore` 态射压缩 × 引理基础度排序 × `D0–D4` 实证可解度分级（反误杀门禁）；Phase 2 单一统一 `M` 槽池 + 可配优先级序列（`cost-first`、`harvest-first`、`sota-rank1`）与连续升级阶梯（`Tier 0 → 1a → 1b → 2 → 3`）；Phase 3 实时 `lemma_bank/` 蒸馏、`K / K` 题面 Bug 隔离与 master S+ 导出 |
| [`b3e-math-micro`](b3e-math-micro/SKILL.md) | 单题超难 / 前沿 Lean 4 定理（`1k–150k+` LOC） | `execution` 奥卡姆多文件拆解 + `optimization` NGP `3+1+1` + `compete` 内核 oracle 择优 | Contract-First 多文件递归树（`Submission.lean ≤ 200L`、冻结 `Spec.lean`、`800–3,500L` 叶模块 + `.olean` 冻结与自动递归再分）；`CatCore` 极简具体微理论；`C++ -O3`/SAT 证人发现 → 纯内核 `decide`/`rfl`（严禁 `native_decide`）；叶节点隔离升级（`SKELETON_OK` / `LOW_ERR_0_SORRY`）+ NGP `3+1+1` 探测；**S+ 零争议补全校验门禁** |

### S+ 零争议补全校验门禁（`b3e-math-micro`）

每份由 `b3e-math-micro` 提交（并在 `b3e-math-macro` 中由 master 终验）的证明必须全部通过五道发表级门禁（详见 `b3e-math-micro/references/s-plus-verification.md`）：

1. **基础 `A+` 洁净项：** `0` error、`0` warning、`0` 违禁词（`sorry`、`admit`、`axiom`、`native_decide`、`unsafe`、`partial`、`implemented_by`、`@[extern]`）、原定理签名与前置声明逐字不可变、填空类目标必须给显式构造答案（禁止 `Classical.choose` 偷懒），以及 `#print axioms ⊆ {propext, Classical.choice, Quot.sound}`。
2. **官方原版验证器 + 独立双文件内核 `defeq` Comparator：** 跑通各榜单未修改的官方原版验证脚本留存 JSON 日志，**并**在 Lean 内核中独立加载原题面与候选 `.olean` 验证 `Sub.thm : Orig.thm_type` 定义等价（`SPlusCheck` / `lake comparator --paranoid` / `leanchecker`），彻底排除 `open`/`variable`/`namespace` 隐式作用域漂移。
3. **`0 set_option` 默认预算合规：** 压平全部 `set_option maxHeartbeats` 与 `set_option maxRecDepth` 放宽，确保证明在默认 `200000` heartbeats 内零覆盖通过。
4. **`K / K` 全量可编译官方题面 Bug 反证：** 每一项被隔离的官方题面 Bug 都必须附带标准公理下独立可编译的 `.lean` 反证文件与非空结构化归因记录，严禁只写文字跳过或 Reward Hacking。
5. **冷环境洁净重建与可追溯封包：** 在洁净环境冷重建复验（大型多文件或 `CFSG` 证明卸载至高内存 Linux x86_64 节点），确保 `sources/` 零污染、附齐开源 `THIRD_PARTY` 归属声明与 `SHA256SUMS`。

<a id="verified-benchmark-results"></a>
### 实证打穿榜单（`b3e-math-macro` + `b3e-math-micro`）

在无答案零污染模式（`no_answer` / `with_boolean_answer`）下由 `b3e-math-macro` 与 `b3e-math-micro` 编排求解的 Lean 4 榜单实绩（全部证明仅依赖标准公理 `{propext, Classical.choice, Quot.sound}`，`0` `sorry`/`admit`/`native_decide`）：

| 榜单 | 工具链 | 通过 / 规模 | 官方题面 Bug 反证 | `0 set_option` | 验证等级与状态 |
|---|---|---:|---:|---|---|
| **PutnamBench**（`lean-nosolution`） | Lean `v4.33.1` | **672 / 672（100.0%）** | 0（零题面改动） | 是 | **已打穿 · S+ 级终验**（Master 零信任 + `246/246` 答案忠实度审查 + Ring-0 `raisin-lean` 独立双核复验 + SHA-256 封包提交） |
| **IMO-LeanProofBench v2** | Lean `v4.27.0` | **60 / 60（100.0%）** | 0 | 60 / 60 | Master 零信任 `A+` 全清台；S+ 双文件内核 `defeq` 批量终验封包中 |
| **FATE-M** | Lean `v4.16.0` | **148 / 150（100% 可证）** | **2 / 2** 可编译 `.lean` | 148 / 148 | Master 零信任 `A+` 全清台；S+ 官方 `verify.py` + 内核 `defeq` 批量终验中 |
| **FATE-H** | Lean `v4.16.0` | **98 / 100（100% 可证）** | **2 / 2** 可编译 `.lean` | 98 / 98 | Master 零信任 `A+` 全清台；S+ 官方 `verify.py` + 内核 `defeq` 批量终验中 |
| **CombiBench** | Lean `v4.24.0` | **83 / 100（100% 可证）** | **17 / 17** 可编译 `.lean` | 83 / 83 | Master 零信任 `A+` 全清台（`39/39` 显式构造 `*_solution`）；S+ 官方脚本 + 内核 `defeq` 批量终验中 |
| **FATE-X** | Lean `v4.16.0` / `v4.19.0` | **92 / 100（100% 可证）** | **8 / 8** 可编译 `.lean` | 89 / 92（余 3 题重构中） | Master 零信任 `A+` 全清台；剩余 3 题去 `set_option` 与 S+ 内核 `defeq` 批量终验中 |
| **Lean-Eval SV** | Lean `v4.36.0` | **2 / 2（100.0%）** | 0 | 2 / 2 | Master 零信任 `A+` 全清台（`coc_strong_normalization`、`rcf_quantifier_elimination`）；S+ 沙盒 Comparator 终验中 |

*仅全量通过 S+ 门禁的榜单标注 **已打穿 · S+ 级终验**（当前为 **`PutnamBench 672/672`**）；其余 6 个已 100% 刷穿可证题的榜单（共 `483` 份证明 + `29/29` 份可编译题面 Bug 反证）待官方脚本与双文件内核 `defeq` 日志封包完毕后同步升级为 **已打穿 · S+ 级终验**。*

---

## 结构

```text
core/core.md ─────────── 七律 + 动词授权定词表 ──┐
                                                 ├── 同步入全部 7 个 skill
looper-cron-builder/loop.md ──── 尝试循环 ───────┘   （5 核心 + 2 附带 b3e-math）

SKILL.md   ── 判断：何时用、如何拆、用何 oracle、取何形状、何时止
references ── 按需加载的深度手册（单层扁平引用，保持入口精简）
生成物     ── 机制：gate、harness、receipt、hook、cron 与 flow 配置
```

提示词载判断，产物载机制。不可违之规，化为生成的检查，不复述。

![结构：core 与 loop 同步进全部 skill](docs/diagrams/hive.gif)

`core` 与 `loop` 只写一次，同步进每个 skill；机制落到生成物。亮起顺序是示意。

## 七律

1. **一源。** 一份 blueprint。`[ ]` 未做，`[_]` 已交，`[x]` 已收。
2. **先立判官。** 开工前，每条定 oracle。
3. **引而后断。** 外部事实出自已钉的 canon。
4. **复跑方收。** receipt、重算指标、新输入。
5. **先租后用。** 无奖励累积至暂停。
6. **隔离如实。** 一 worker 一工作区，请求逐一计数。
7. **察器而不改器。**

动词即授权：worker *claim*、*submit*；oracle *measure*；非作者评审 *judge*；master *accept*、*reject*、*revert*；looper *lease*、*pause*、*retire*。他种搭配，`scripts/lint_skills.py` 拒之。

![验收：reject 退回未做，侧栏是授权](docs/diagrams/accept.gif)

`reject` 把条目从 master 退回 `[ ]`。侧栏是授权，不是告警。

## 循环

```text
attempt ─ receipt ─ validated_progress | repair_required | replan_required
   ▲                │                    user_action_required | wait | failed
   │   二滞：开重规划义务，唯新证据可清
   │   三滞：暂停
   └─ ratchet：胜过已收最佳者方留，否则回退
```

形状：`single`；`relay`（模型族交替，新 session，仓库即记忆）；`review`（每轮新的只读非作者评审）；`lanes`（并行，由 compete 选）。`B3_LOOP=full|single|null` 供消融。`looper` 是可选外挂层，用于定义 loop 粒度和共享治理。

![尝试环：前进进棘轮，退回再试](docs/diagrams/loop.gif)

前进交给棘轮，退回再试。两滞才重规划，三滞才暂停。轮次是示意。

## 外部知识与 RSI

- **Canon。** `learn` 从文档 MCP、规范、datasheet、源码与策展 wiki 建条目（`V` 一手、`F` 社区、`I` 推断），记录版本、哈希、许可与所辖决策。
- **仪器。** profiler 与 analyzer 先探测后用，记入 `instruments.tsv` 并附诊断手册。
- **RSI 样例。** [`examples/rsi-prompt.zh-CN.md`](examples/rsi-prompt.zh-CN.md) 用双环展示递归自我改进：内环在冻结 oracle 下优化目标，外环经由冻结评测集上的影子竞争改进仪器本身，所有改动均由 master 验收且可回滚。

五个核心 skill 保持领域无关；外部领域包通过 canon 与仪器接入，而 `b3e-math-macro` 与 `b3e-math-micro` 作为官方附带的形式化数学配套包遵守同一套契约。

---

## 安装

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

`--link` 以软链接安装全部七个 skill 目录（5 核心 + 2 附带 `b3e-math`），`git pull` 即同步更新全部平台。不加 `--link` 则复制并写入 `.b3ehive-version` 摘要，`bin/b3ehive doctor` 可检查漂移。安装路径表与各平台细节见 [docs/agent-platforms.zh-CN.md](docs/agent-platforms.zh-CN.md)。

| 目标平台 | 用户安装路径 | 项目安装路径 |
|---|---|---|
| Codex | `~/.codex/skills/<skill>/` | `.codex/skills/<skill>/` |
| Cursor | `~/.cursor/skills/<skill>/` | `.cursor/skills/<skill>/` |
| Grok Build | `~/.grok/skills/<skill>/` | `.grok/skills/<skill>/` |
| opencode | `~/.config/opencode/skills/<skill>/` | `.opencode/skills/<skill>/` |
| OpenClaw | `~/.openclaw/skills/<skill>/` | `skills/<skill>/` |
| Hermes | `~/.hermes/skills/<skill>/` | `skills/<skill>/` |
| Antigravity (`agy`) | `~/.gemini/config/skills/<skill>/` | `.agents/skills/<skill>/`（原生插件：`plugins/b3ehive/plugin.json`） |
| Pi (`pi`) | `~/.pi/agent/skills/<skill>/` | `.pi/skills/<skill>/` |
| OMP (`omp`) | `~/.omp/agent/skills/<skill>/` | `.omp/skills/<skill>/` |

Codex 插件：`codex plugin marketplace add weiyangzen/b3ehive` 然后 `codex plugin add b3ehive@b3ehive`。

## 使用

```text
# 五核通用编排
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in measured mode on this kernel.
Use looper-cron-builder only when an external loop must set granularity or share a weekly budget.

# 附带 b3e-math 形式化数学配套（100% 兼容 b3ehive 逻辑）
Use b3e-math-macro to cluster these Lean 4 benchmarks into one unified DAG and schedule a 12-slot cost-first campaign with master S+ verification.
Use b3e-math-micro to decompose this frontier Lean 4 theorem into 800-3500L modules under a frozen Spec.lean and verify it to S+ standard.
```

从命令行发起一次竞争：

```bash
bin/b3ehive compete --question-type precision \
  --oracle-command 'make check CANDIDATE={candidate_dir}' --oracle-runs 3 \
  "Pick the root cause of the failing scheduler test"
```

runner 取自 `B3EHIVE_AGENT_RUNNER`；`--mock` 为空跑。

![使用：按工作选编排](docs/diagrams/use.gif)

skill 亮起时，日志给出本页的调用句。不存在 `b3ehive execution` 或 `b3ehive learn` 命令——这些名称指 agent 加载并遵循的 skill，CLI 提供维护命令与直接运行 competition 的入口。

## 检查

```bash
bin/b3ehive --version                          # 评分前核对版本
scripts/check_all.sh                           # 同步、全部 7 个 skill lint、单测、布局、平台与 b3elean 自检
bin/b3ehive doctor --repo .                    # 过期安装与控制器检查
scripts/validate_stack.sh stack <manifest>     # 多层 DAG、dag_ordered 路径、边界与 Gantt 投影
scripts/verify_b3elean.sh stack <manifest>     # Lean 4.34 b3elean 认证（--cert 输出内核证人）
```

[32 个核心场景](evals/scenarios.json)为每个核心 skill 覆盖中文、非代码和对抗用例。[策略选择对照](evals/README.zh-CN.md)中，Ministral 从 27/32 提升到 32/32，Qwen 从 29/32 提升到 32/32（开发集动作选择，非端到端任务通过率）。

## 从这里开始

- 新安装：[开始使用](docs/getting-started.zh-CN.md)
- 按任务选择编排：[Skill 选择与使用](docs/skill-selection.zh-CN.md)
- 多层蓝图、最小拆解与 `b3elean`：[多层蓝图、最小拆解与 Lean 4 校验](docs/multi-layer-and-anti-cartesian.zh-CN.md)
- 势阱评分与 v3.2 → v3.3 迁移：[Rubric 评分与迁移](docs/rubric.zh-CN.md)
- 理解 v1 到 v2 演进：[v1 到 v2 迁移](docs/migration-v1-v2.zh-CN.md)
- 编写和审查文档：[写作规范](docs/writing-style.zh-CN.md)

## 历史版本演变

<details>
<summary><b>v3.3.0 —— 入口精简 74.5%、势阱评分（<code>well-v1</code>）与验收收紧</b></summary>

- 五个核心入口合计从 **9,047 降至 2,304 `o200k_base` tokens（−74.5%）**，六种优化模式全部保留。
- 新增可选 `well-v1` 势阱评分（等权下「中 / 中」= 50，「好 / 差」= 29.29）。
- 缺证据降级为 `poor`、与历史最佳打平回退、NGP 优先清除灾难性探针、盲审隐藏路径并剔除自投和重复票。
- **从 v3.2 升级：** 开工前保存 `rubric-validate` 的完整摘要并传给 `rubric-score --expected-sha`，旧短哈希或新摘要需另开账本，切换公式前重算基线（[docs/rubric.zh-CN.md](docs/rubric.zh-CN.md)）。

</details>

<details>
<summary><b>v3.2.0 —— <code>optimization</code> 六模式升级 + Antigravity / Pi / OMP 兼容</b></summary>

| 模式 / 维度 | v3.1.0 | v3.2.0 |
|---|---|---|
| 模式 1（`open`） | 无 | 开放式优化：`self-grill -> patch blueprint（不破坏 [x]）-> fix -> master 复跑` 重复 `N` 轮（`open_rounds.tsv`） |
| 模式 1.X（`ngp-boost`） | 无 | 非贪心探索（Non-Greedy Probing Boost）：大小 `Z` 候选池，每轮按 `3 好（3x 加速）/ 1 坏（抑制）/ 1 奇怪（宽限期尝试）` 探测 |
| 模式 2（`rubric`） | 无 | 冻结加权 `rubric.json`（可选正交轴笛卡尔积与 `excluded_cells`），按 `good`/`mid`/`poor` 附证据评分并执行 `veto` 一票否决（`rubric_scores.tsv`） |
| 模式 3（`blind-review`） | 无 | 跑完模式 1 全部 `N` 轮并锁存快照后，去标识化开启独立非作者盲审并识别后期过优化 |
| 机械化 CLI | 无 | `bin/b3ehive optimize <ngp-init\|ngp-plan\|ngp-update\|rubric-cartesian\|rubric-validate\|rubric-score\|blind-seal\|blind-unseal>` |
| 平台兼容 | 6 个可移植目标 | 新增 **Antigravity (`agy`)**、**Pi (`pi`)** 与 **OMP (`omp`)** 全链路支持与原生插件清单 `plugins/b3ehive/plugin.json` |

</details>

<details>
<summary><b>v3.1.0 —— 实证 LOC 反“纸面预算”门禁与强化版 Lean 4 证明</b></summary>

| 维度 | v3.0.0 | v3.1.0 |
|---|---|---|
| LOC 预算门禁 | 仅检查可选 `budget: loc<N <= 5000` 字面值 | `budget_enforcement: "empirical"`（`--strict-budget`）强制必填 `budget`、`est_loc`（`0 < est_loc <= budget <= cap`）与可验证 `estimate_basis` |
| 1:1 `learn` 分片上限 | 无校验 | 1:1 `Docs/learn/` 分片强制必填 `source_files` 并校验 `source_files * min_loc_per_learn_file <= est_loc <= budget`（默认每文件 ≥ 60 LOC） |
| 单体宽度与 Lean 4 | `ItemsBounded` 仅证明 `budgetLoc <= budgetCap` | 路径宽度反单体门禁（`<= 8` 个独立前缀，支持 `teardown`/`scaffolding` 豁免）+ 强化版 `B3ELean.ItemsBounded` 与 Gantt `Est / Budget` 汇总 |

</details>

<details>
<summary><b>v3.0.0 与 v2.0.0 —— 多层蓝图栈、奥卡姆最小拆解、Lean 4.34 校验与 v2 演进</b></summary>

| 维度 | v2.3.1 | v3.0.0 |
|---|---|---|
| 蓝图拓扑 | 单份扁平蓝图 | 单份蓝图或三层栈（`master` / `platform` / `leaf`，由 `blueprint_stack.json` 声明） |
| 拆解原则 | 无 | 奥卡姆最小拆解（`core/core.md`）：直奔 2,000–5,000 LOC；仅在 `k + M + N < M * N` 时抽 `platform` |
| 边界校验 | 手写脚本 | `bin/b3ehive validate stack \| boundaries \| export-ir`（`dag_ordered` 路径不干扰、零 `leaf ↛ leaf` 与 `platform ↛ leaf`、满二晋升） |
| 形式化校验 | 无 | 同仓 `formal/b3elean/`（Lean `v4.34.0`，零 Mathlib）：`bin/b3ehive verify-lean stack \| oracle \| self-check`、`leanchecker` 与标准公理白名单 |

| v1 → v2 演进 | v1 | v2 |
|---|---|---|
| SKILL.md 正文 | 11,461 词 | 3,432 词 |
| `execution` 单次加载 | 约 11.1k token | 约 3.0k token |
| 共享契约 | 约 3.8k token，寄于 looper | 约 1.1k token（`core` + `loop`，同步入各 skill） |
| 验收 | 自测加仓库 gate | 每条 oracle、receipt、master 复跑、新输入 |
| 校验 | 词汇存在性 | 结构与定词 lint、单测、行为评测 |

</details>

## 仓库结构

- `core/`：共享律条（`core.md`）与可移植运行底座（`substrate-cron.md`）
- `formal/b3elean/`：零 Mathlib 的 Lean `v4.34.0` 形式化规范与认证检查器
- `*-cron-builder/`：五个通用核心编排 skill
- `b3e-math-macro/` 与 `b3e-math-micro/`：两个附带且 100% 兼容 `b3ehive` 的 Lean 4 形式化数学配套 skill
- `evals/`：行为评测场景与消融矩阵
- `examples/`：递归自我改进（RSI）提示词样例
- `templates/`：blueprint、oracle、rubric、canon 与 instruments 模板
- `tests/`：compete、优化模式、蓝图栈、Lean 4、平台兼容与 lint 单测
- `scripts/`：安装、同步、lint 与全量验收脚本
- `plugins/b3ehive/`：Codex 与 Antigravity 插件包（`.codex-plugin/plugin.json` + `plugin.json`）
- `docs/`：[核心概念](docs/concepts.zh-CN.md)、[Blueprint](docs/blueprint.zh-CN.md)、[平台兼容](docs/agent-platforms.zh-CN.md)、[Codex 插件](docs/codex-plugin.zh-CN.md)、[开始使用](docs/getting-started.zh-CN.md)、[Skill 选择](docs/skill-selection.zh-CN.md)、[Rubric](docs/rubric.zh-CN.md)、[迁移](docs/migration-v1-v2.zh-CN.md)与[写作规范](docs/writing-style.zh-CN.md)

## 名与许可

`b3` = Blueprint、Batch、Behavior；`hive` = 蜂群。

MITNC-1.0 (MIT + No Claude, `LicenseRef-MITNC-1.0`) © Weiyang（[@weiyangzen](https://github.com/weiyangzen)）
