<div align="center">

# 🐝 b3ehive

**守纪律的多智能体蜂群编排：内置后训练就绪 Harbor 1.0 归档、统一宏观 NGP + PERFITRSI + RaisinLang RSI 引擎与 Lean 4 形式化校验。**  
**一律（`core v2`），一环（`loop v2`），唯 master 复跑方收。**

[English](README.md) · [简体中文](README.zh-CN.md) · [开始使用](docs/getting-started.zh-CN.md) · [Harbor 指南](docs/harbor.zh-CN.md) · [统一 RSI 与宏观 NGP](docs/rsi-and-macro-ngp.zh-CN.md) · [更新日志](CHANGELOG.md)

[![Version: v3.5.1](https://img.shields.io/badge/Version-v3.5.1-brightgreen)](CHANGELOG.md)
[![Skills: 5 核心 + 2 b3e-math](https://img.shields.io/badge/Skills-5%20%E6%A0%B8%E5%BF%83%20%2B%202%20b3e--math-0ea5e9)](#4-skill-目录)
[![Kernels: Lean 4.34 + RaisinLang](https://img.shields.io/badge/Kernels-Lean%204.34%20%2B%20RaisinLang-8b5cf6)](#7-形式化校验与实证榜单)
[![Harbor: Harbor 1.0 + ATIF v2](https://img.shields.io/badge/Harbor-Harbor%201.0%20%2B%20ATIF%20v2-f59e0b)](#6-规范-harbor-归档)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0%20(MIT%20No%20Claude)-crimson.svg)](LICENSE)

[v3.5.1 新特性](#1-v351-核心新特性) · [快速上手](#2-快速上手) · [核心架构](#3-核心架构) · [Skill 目录](#4-skill-目录) · [RSI 与宏观 NGP](#5-统一-rsi-与宏观-ngp) · [Harbor 归档](#6-规范-harbor-归档) · [校验与榜单](#7-形式化校验与实证榜单) · [CLI 与门禁](#8-cli-参考与质量门禁) · [文档与版本](#9-文档结构与版本历史)

</div>

---

**b3ehive** 将编码 agent 组织成可验证的蜂群，跨九大平台运行（Codex、Cursor、Grok Build、opencode、OpenClaw、Hermes、Antigravity、Pi、OMP）。五个领域无关的核心 skill 覆盖通用工程，两个随仓附带的配套 skill（`b3e-math-macro` 与 `b3e-math-micro`）以同一契约专精 Lean 4 形式化数学。全部七个 skill 共守 `core v2` 与 `loop v2`，支持可选规范 **Harbor 1.0** 归档，未经 master 复跑一概不收。

---

## 1. v3.5.1 核心新特性

| 支柱 | 核心亮点 | 开关与参考 |
|---|---|---|
| **后训练就绪 Harbor 1.0** | 默认开启的独立目录归档：每任务必问冷存位置（`local` / `cf` / `ssh` / `off`）、标准分段 Harbor 1.0 `task.toml`、无损 Antigravity/Codex/OpenAI `ATIF v2` 规范化、DAG 空洞胶囊重构、`--strict-posttrain` 严检与 `export-sft` JSONL 导出。 | `B3_HARBOR=on\|off` · [§6](#6-规范-harbor-归档) · [docs/harbor.zh-CN.md](docs/harbor.zh-CN.md) |
| **统一 RSI 与宏观 NGP（`6:3:1`）** | 将 `ngp-boost` 与 `rsi` 合并为同一可开关多轮引擎，融合宏观 NGP `6好3坏1奇怪` + MAD/Huber 鲁棒优势、PERFITRSI v0.13.0 精确统计闸门 / 零损失早停 / 留出集锁，以及 Ring-0 RaisinLang（`.rsn`）原生内核。 | `B3_MACRO_NGP` · `B3_RSI_GATE` · `B3_EXACT_EARLY_STOP` · `B3_RAISIN_ENGINE` · [§5](#5-统一-rsi-与宏观-ngp) · [docs/rsi-and-macro-ngp.zh-CN.md](docs/rsi-and-macro-ngp.zh-CN.md) |
| **实证工程门禁基线** | `78` 项单测与差分一致性测试、`35` 个策略评测场景（`evals/rsi_gate_check.py`）、`10` 条 Lean 4.34 定理、`12` 条 `RaisinTT` 定理（原生库与 Python 误差 `1.39e-17`）、五核入口仅 `2.3k` tokens，以及可选持久化 PERFITRSI `looper` 底座。 | `bin/b3ehive check` · [§7](#7-形式化校验与实证榜单) · [§8](#8-cli-参考与质量门禁) |

---

## 2. 快速上手

1. **安装全部 7 个 Skill（5 核心 + 2 附带 `b3e-math`）：**

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

使用 `--link` 通过软链接安装，`git pull` 即可同步更新全部平台；省略 `--link` 则复制带版本摘要的副本，供 `bin/b3ehive doctor` 检查漂移。  
**Codex 插件：** `codex plugin marketplace add weiyangzen/b3ehive && codex plugin add b3ehive@b3ehive`。  
**支持九大平台：** Codex、Cursor、Grok Build、opencode、OpenClaw、Hermes、Antigravity（`agy` + 原生 `plugins/b3ehive/plugin.json`）、Pi、OMP（[安装路径与平台细节](docs/agent-platforms.zh-CN.md)）。

2. **在 Agent 中调用 Skill：**

```text
# 五核通用工程编排
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in rsi mode (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang) on this target.
Use looper-cron-builder when an external loop must govern shared budget or durable leases.

# 附带 Lean 4 形式化数学配套
Use b3e-math-macro to cluster these Lean 4 benchmarks into one unified M-slot DAG with S+ master verification.
Use b3e-math-micro to decompose this frontier Lean 4 theorem into 800-3500L modules and verify it to S+ standard.
```

3. **校验本机安装与仓库全量门禁：**

```bash
bin/b3ehive doctor && bin/b3ehive check
```

> **Skill 与 CLI 边界：** Skill 是供编码 agent 加载遵循的编排手册，不存在 `b3ehive execution` 或 `b3ehive learn` 命令行。`bin/b3ehive` CLI 提供机械化引擎与维护命令（`compete`、`optimize`、`harbor`、`validate`、`gantt`、`verify-lean`、`verify-raisin`、`doctor`、`sync`、`lint`、`check`）。

---

## 3. 核心架构

```text
core/core.md ─────────────── 七律 + 动词授权定词表 ───┐
looper-cron-builder/loop.md ─── 尝试循环 ─────────────┼── 同步入全部 7 个 skill
core/harbor.md ────────────── 规范 Harbor 契约 ───────┘   （5 核心 + 2 附带 b3e-math）

SKILL.md     ── 极简判断入口（五核合计 2.3k tokens）
references/  ── 单层扁平按需手册（零冗余加载）
scripts/     ── 零依赖 Python stdlib CLI + Lean 4.34 与 RaisinLang Ring-0 内核
```

提示词载判断，生成物与机械脚本载机制。

### 七律（`core v2`）

1. **一源。** 一份 `blueprint`（`[ ]` 未做，`[_]` 已交，`[x]` 已收）。
2. **先立判官。** 开工前冻结每条的 `oracle` 或评审协议。
3. **引而后断。** 外部事实出自已钉的 `canon`（`V` / `F` / `I`）。
4. **复跑方收。** 核验 `receipt`、重算原始指标与新留出输入。
5. **先租后用。** 无奖励累积至暂停；仅 `looper` 或操作员暂停运行。
6. **隔离如实。** 一 `worker` 一工作区，进程与请求逐一计数。
7. **察器而不改器。** 仪器改动须独立可回滚，并在冻结评测集上验证。

动词即授权：`worker` *claim*、*submit*；`oracle` *measure*；非作者评审 *judge*；`master` *accept*、*reject*、*revert*；`looper` *lease*、*pause*、*retire*。`scripts/lint_skills.py` 拒绝其他搭配。

### 尝试循环（`loop v2`）

```text
attempt ─ receipt ─ validated_progress | repair_required | replan_required
   ▲                │                    user_action_required | wait | failed
   │   二滞：开重规划义务，唯新证据可清
   │   三滞：暂停（恢复须同时提供新预算与新策略）
   └─ ratchet：仅保留胜过已收最佳者的验证改进，否则回退
```

支持形状：`single`、`relay`（跨模型族交替新会话）、`review`（每轮新只读非作者评审）、`lanes`（并行尝试，由 `compete` 择优）。消融开关：`B3_LOOP=full|single|null`。

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/diagrams/use.gif" alt="使用：按工作选编排" width="100%" /><br />
      <sub><b>按工作选编排</b> —— 将任务匹配到对应 skill</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/diagrams/hive.gif" alt="结构：core 与 loop 同步进全部 skill" width="100%" /><br />
      <sub><b>共享契约</b> —— <code>core v2</code>、<code>loop v2</code> 与 <code>harbor.md</code> 同步入每个 skill</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/diagrams/accept.gif" alt="验收：reject 退回未做，侧栏是授权" width="100%" /><br />
      <sub><b>唯 master 验收</b> —— reject 将条目退回 <code>[ ]</code></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/diagrams/loop.gif" alt="尝试环：前进进棘轮，退回再试" width="100%" /><br />
      <sub><b>尝试循环</b> —— 已验进展进入棘轮，需修项继续重试</sub>
    </td>
  </tr>
</table>

---

## 4. Skill 目录

### 五个通用核心 Skill

| Skill | 适用场景 | 编排方式 |
|---|---|---|
| [`compete-cron-builder`](compete-cron-builder/SKILL.md) | 单轮方案择优、根因排查或审计 | 有边界并行比较（`oracle → 盲审 → 去自投计票 → 稳定 ID`）、覆盖/审计去重并集，或精确早停筛选（`rsi-screen`）。 |
| [`execution-cron-builder`](execution-cron-builder/SKILL.md) | 长程实现或多目标工程栈 | 扁平 `blueprint` 或 `master` / `platform` / `leaf` 三层栈 DAG（`blueprint_stack.json`）、奥卡姆拆解（`k + M + N < M * N`）、实证 LOC 门禁、隔离 worker、`b3elean`、同名 Gantt、仅 master 标 `[x]`。 |
| [`learn-cron-builder`](learn-cron-builder/SKILL.md) | 陌生代码、迁移、翻译或外部规范 | 1:1 镜像清单学习（`what` / `how` / `why` 深度），或建 pinned `canon/` 与经验库（`scripts/find_lesson.py`）。 |
| [`optimization-cron-builder`](optimization-cron-builder/SKILL.md) | 更快、更小、更省、更简或自我改进 | 七模式：`measured`、`design`、`open`、`ngp-boost`（宏观 `6:3:1` / 微观 `3:1:1`）、`rubric`（`linear` / `well-v1`）、延后 `blind-review` 与统一多轮 `rsi`。 |
| [`looper-cron-builder`](looper-cron-builder/SKILL.md) | 外挂循环粒度、租约或共享预算治理 | 租约、副作用门禁、ROI、暂停恢复，以及可选持久化 `PERFITRSI` worker 底座（`references/substrate-perfitrsi.md`）。 |

### 两个随仓附带配套 Skill（`b3e-math`）

两个配套 skill 共享 `core v2`、`loop v2`、`harbor.md` 及全套安装、lint 与插件体系：

| 附带 Skill | 范围 | 核心能力 |
|---|---|---|
| [`b3e-math-macro`](b3e-math-macro/SKILL.md) | 多榜单与 Mathlib 级大仓 Lean 4 战役 | Phase 0 无答案零污染隔离；Phase 1 全局 `T1–T7` 聚类 × `CatCore` 态射压缩 × `D0–D4` 实证分级（反误杀门禁）；Phase 2 统一 `M` 槽池（`cost-first` / `harvest-first` / `sota-rank1`）与连续升级；Phase 3 `lemma_bank/` 蒸馏、`K / K` 题面 Bug 反证、Harbor DAG 空洞归档与 master S+ 终验。 |
| [`b3e-math-micro`](b3e-math-micro/SKILL.md) | 单题超难 / 前沿 Lean 4 定理（`1k–150k+` LOC） | Contract-First 多文件递归树（`Submission.lean ≤ 200L`、冻结 `Spec.lean`、`800–3,500L` `.olean` 冻结叶模块）；具体 `CatCore` 微理论；`C++ -O3`/SAT 证人 → 纯内核 `decide`/`rfl`；叶节点隔离升级（`SKELETON_OK` / `LOW_ERR_0_SORRY`）；**S+ 零争议补全校验门禁**。 |

**S+ 零争议校验五道门禁**（[`b3e-math-micro/references/s-plus-verification.md`](b3e-math-micro/references/s-plus-verification.md)）：
1. `A+` 洁净（`0` error/warning、`0` `sorry`/`admit`/`axiom`/`native_decide`、显式构造答案、仅标准公理）。
2. 官方原版验证器 + 双文件内核 `defeq` comparator（`Sub.thm : Orig.thm_type`）。
3. `0 set_option` 默认预算合规。
4. `K / K` 独立可编译官方题面 Bug `.lean` 反证。
5. 冷环境洁净重建 + `SHA256SUMS`。

---

## 5. 统一 RSI 与宏观 NGP

`ngp-boost` 与 `rsi` 共用同一套可开关多轮状态机（[详细指南](docs/rsi-and-macro-ngp.zh-CN.md)、[PERFITRSI 调研报告](docs/research/perfitrsi_runtime_and_statistical_gate_research.md)）：

```text
单轮宏观 NGP（6好 3坏 1奇怪）
  ├── 6 好（60%，3× 加速）：领跑者深挖、次优正交探索、多赢家 Soup 重组、
  │                         winners-3bad 对比外推、瓶颈精修、抗退化加固
  ├── 3 坏（30%，抑制）   ：主失败边界锚、过拟合/分组退化哨兵、正交排斥锚
  └── 1 奇怪（10%，宽限） ：高机制距离非贪心跃迁（subprime_overtake 自动晋升）
        + MAD/Huber 截断鲁棒优势 [-3.5, +3.5]（免疫单个极端离群探针污染）

多轮 RSI  =  多轮宏观 NGP
          +  PERFITRSI v0.13.0 精确统计审核闸门（Clopper-Pearson CI / Hoeffding / alpha/(i*(i+1))）
          +  零决策损失精确早停（required + control 双切分，SessionHistory 跨轮复用）
          +  确认留出集单次解盲锁（confirmation_cases_sha256 防刷榜）
          +  第 7 律仪器循环（每验收 K 轮对象循环自动触发一轮仪器自进化）
```

### 独立开关矩阵（`config.yaml` / 环境变量 / CLI）

| 开关 | `rsi` 默认 | `ngp-boost` 默认 | 作用 |
|---|---|---|---|
| `B3_MACRO_NGP` / `--macro-ngp` | `on`（`6:3:1`） | `off`（`3:1:1`） | 切换宏观 NGP `6:3:1` + MAD 鲁棒优势 + 3 排斥锚，或兼容微观 `3:1:1`。 |
| `B3_RSI_GATE` / `--rsi-gate` | `on` | `off` | 开启 PERFITRSI 统计闸门 + $\alpha/(i(i+1))$ 显著性预算 + 分组/成本/延迟守卫。 |
| `B3_EXACT_EARLY_STOP` / `--early-stop` | `on` | `off` | 开启零决策损失 `(required, control)` 精确早停筛选（`rsi-screen`，节省 70–86% 评测调用）。 |
| `B3_RAISIN_ENGINE` / `--engine` | `auto` | `auto` | `auto`（优先调用 Ring-0 `.rsn` 原生动态库，无编译器自动回退 Python）、`raisin`（严格原生）、`python` 或 `off`。 |
| `--instrument-cadence` | `3` | `0` | 每验收 `K` 轮对象循环后切入第 7 律仪器进化（`loop_track: "instrument"`）。 |

```bash
bin/b3ehive optimize rsi-init --zoo-size 8 --instrument-cadence 3 --out rsi_state.json
bin/b3ehive optimize rsi-plan --state rsi_state.json --round 1 --out r1_plan.json
bin/b3ehive optimize rsi-screen --panel panel.json --session-cache cache.json --verify-exact
bin/b3ehive optimize rsi-step --state rsi_state.json --results r1_results.json --paired-eval r1_pairs.json
bin/b3ehive optimize rsi-gate --input pairs.json --policy templates/perfitrsi-policy.json --attempt 1
bin/b3ehive optimize rsi-study-lock --registry study.json --action register --study-id s1 --cases-file holdout.json
```

*（同时完整保留模式 2 `rubric` 线性 / `well-v1` 势阱评分与模式 3 延后 `blind-review`；详见 [docs/rubric.zh-CN.md](docs/rubric.zh-CN.md)。）*

---

## 6. 规范 Harbor 归档

`bin/b3ehive harbor` 记录可复现、后训练就绪的 **Harbor 1.0 + 无损 ATIF v2** 数据集（[完整指南](docs/harbor.zh-CN.md)）：

| 规则 | 契约 |
|---|---|
| **0. 可开关、默认开、每任务必问** | `B3_HARBOR=on\|off`（**默认 `on`**）。每个独立任务开工前必须询问用户冷存位置：**`local`**（本机独立目录）、**`cf`**（Cloudflare R2 `r2://...`）、**`ssh`**（`user@host:/path`）或 **`off`**（本次关闭）；未指定则失败关闭（退出码 `3`）。 |
| **1. 独立目录** | 存放于独立 `<harbor_root>/` 目录，拒绝在 `.git` 根目录或 `src/`、`lib/`、`tests/` 源码目录初始化。 |
| **2. 不可变原始蓝图与无损会话** | 冻结不可变 `blueprint/original_blueprint.md`、`dag.json` 与 `raw_prompt.md`。只追加保存逐字节一致的 `rawsessions/<sid>/raw_transcript.jsonl`，并将 Antigravity、Codex rollout JSONL 与 OpenAI JSONL 无损规范化为严格 `atif_v2.json`（`reasoning_content`、结构化 `tool_calls`、配对 `observation.results` 与 token 统计）。 |
| **3. 逐条目执行绑定** | 在 `items/<item_id>/` 下绑定父/子 agent 会话、逐题资源参数（`--task-kind`、`--dockerfile-file`、`--cpus`、`--memory`、`--storage-size`、`--verifier-timeout-sec`）、工作区基线、解产物、receipt 与 `inspiration_links.json`。 |
| **4. DAG 空洞审计与后训练物化** | 自动检出跨分支灵感（如 `b3e-math` 借用未声明依赖分支的引理）、跳过节点、缺失祖先与孤儿会话；在不改动 `original_blueprint.md` 与 `rawsessions/` 的前提下重构防剧透 Harbor 1.0 胶囊（`capsules/<id>/{task.toml,instruction.md,environment/,workspace/,solution/solve.sh,tests/test.sh,trajectories/trajectory.json,result.json}`）、`dag_augmented.json`、只读 `/app/context/` 与 `SHA256SUMS`。通过 `--strict-posttrain` 严检并以 `export-sft` 导出 OpenAI Chat/Tool-Call SFT JSONL。 |

```bash
bin/b3ehive harbor init --task-id run_01 --harbor-dir ./harbor/run_01 --storage local --blueprint BLUEPRINT.md
bin/b3ehive harbor record-session --harbor-dir ./harbor/run_01 --session-id s1 --item-id ITEM-1 --transcript raw.jsonl
bin/b3ehive harbor record-item --harbor-dir ./harbor/run_01 --item-id ITEM-1 --agent-session s1 --workspace-dir ./ws --dockerfile-file ./Dockerfile --solution-file ./sol.patch --test-script ./verify.py
bin/b3ehive harbor audit-holes --harbor-dir ./harbor/run_01
bin/b3ehive harbor materialize --harbor-dir ./harbor/run_01
bin/b3ehive harbor validate --harbor-dir ./harbor/run_01 --strict-posttrain
bin/b3ehive harbor export-sft --harbor-dir ./harbor/run_01 --out ./harbor/run_01.sft.jsonl --mask-path-prefix /Users/me
bin/b3ehive harbor archive --harbor-dir ./harbor/run_01 --storage cf --dest r2://my-bucket/harbor --dry-run
```

---

## 7. 形式化校验与实证榜单

### 双校验内核

| 内核 | 路径 | 覆盖范围与证据 | 校验命令 |
|---|---|---|---|
| **Lean 4.34 蓝图栈与 Oracle 校验器** | [`formal/b3elean/`](formal/b3elean/) | 零 Mathlib Lean `v4.34.0`：10 条定理认证全局 DAG 无环、`dag_ordered` 路径不干扰、层边界、奥卡姆拆解、实证 LOC 预算，并经 `leanchecker` 检查标准公理白名单。 | `bin/b3ehive verify-lean self-check` |
| **Ring-0 RaisinLang NGP + PERFITRSI 内核** | [`formal/raisin_ngp_rsi/`](formal/raisin_ngp_rsi/) | 零导入、零 libc、零系统调用 `.rsn`：内嵌 12 条 `RaisinTT` 定理（`refl`、`bv_norm`、`dbm_decide`），原生编译 Apple Silicon Mach-O `.dylib` / x86-64 ELF `.so`，与 Python 镜像最大误差 `1.39e-17`（`< 1e-11`）。 | `bin/b3ehive verify-raisin` |

### 实证打穿 Lean 4 榜单（`b3e-math-macro` + `b3e-math-micro`）

无答案零污染模式（`no_answer` / `with_boolean_answer`），全部证明仅依赖标准公理 `{propext, Classical.choice, Quot.sound}`，`0` `sorry`/`admit`/`native_decide`：

| 榜单 | 工具链 | 通过 / 规模 | 官方题面 Bug 反证 | `0 set_option` | 验证等级与状态 |
|---|---|---:|---:|---|---|
| **PutnamBench**（`lean-nosolution`） | Lean `v4.33.1` | **672 / 672（100.0%）** | 0（零题面改动） | 是 | **已打穿 · S+ 级终验**（Master 零信任 + `246/246` 答案忠实度 + Ring-0 `raisin-lean` 双核复验 + SHA-256） |
| **IMO-LeanProofBench v2** | Lean `v4.27.0` | **60 / 60（100.0%）** | 0 | 60 / 60 | Master 零信任 `A+` 全清台；S+ 双文件 `defeq` 终验封包中 |
| **FATE-M** | Lean `v4.16.0` | **148 / 150（100% 可证）** | **2 / 2** | 148 / 148 | Master 零信任 `A+` 全清台；S+ 官方 `verify.py` + `defeq` 终验中 |
| **FATE-H** | Lean `v4.16.0` | **98 / 100（100% 可证）** | **2 / 2** | 98 / 98 | Master 零信任 `A+` 全清台；S+ 官方 `verify.py` + `defeq` 终验中 |
| **CombiBench** | Lean `v4.24.0` | **83 / 100（100% 可证）** | **17 / 17** | 83 / 83 | Master 零信任 `A+` 全清台（`39/39` 显式构造 `*_solution`）；S+ 终验中 |
| **FATE-X** | Lean `v4.16.0` / `v4.19.0` | **92 / 100（100% 可证）** | **8 / 8** | 89 / 92 | Master 零信任 `A+` 全清台；余 3 题去 `set_option` 与 S+ `defeq` 终验中 |
| **Lean-Eval SV** | Lean `v4.36.0` | **2 / 2（100.0%）** | 0 | 2 / 2 | Master 零信任 `A+` 全清台；S+ 沙盒 Comparator 终验中 |

---

## 8. CLI 参考与质量门禁

| 命令 | 用途 |
|---|---|
| `bin/b3ehive --version` | 输出当前版本（`3.5.1`）。 |
| `bin/b3ehive compete --question-type TYPE [--mock] "task"` | 运行有边界方案竞争（`B3EHIVE_AGENT_RUNNER` 或 `--mock`）。 |
| `bin/b3ehive optimize <ngp-*\|rsi-*\|rubric-*\|blind-*>` | 执行宏观 NGP `6:3:1`、PERFITRSI 统计闸门/精确早停/留出集锁、rubric（`linear`/`well-v1`）或盲审封包。 |
| `bin/b3ehive harbor <prompt-storage\|init\|record-session\|record-item\|audit-holes\|materialize\|validate\|export-sft\|archive\|status>` | 规范 Harbor 记录、DAG 空洞审计、Harbor 1.0 + ATIF v2 胶囊物化、严检（`--strict-posttrain`）、SFT 导出与 `local`/`cf`/`ssh` 冷存归档。 |
| `bin/b3ehive validate <stack\|boundaries\|export-ir> MANIFEST` | 校验多层蓝图栈、边界、实证 LOC 与导出标准 JSON IR。 |
| `bin/b3ehive gantt MANIFEST [--check]` | 生成或检查只读同名 `*_Gantt.md` 投影。 |
| `bin/b3ehive verify-lean <stack\|oracle\|self-check>` | 调用 `formal/b3elean/` 与 `leanchecker` 认证蓝图栈或 Lean oracle。 |
| `bin/b3ehive verify-raisin` | 检查 `formal/raisin_ngp_rsi/`、证明 12 条 `RaisinTT` 定理并校验原生 FFI 差分一致性。 |
| `bin/b3ehive doctor [--repo PATH]` | 检查过期 skill 安装或旧版控制器。 |
| `bin/b3ehive sync` / `bin/b3ehive lint` / `bin/b3ehive check` | 同步共享契约与插件、检查全部 7 个 skill lint，或运行全量验收门禁（`scripts/check_all.sh`）。 |

验证门禁覆盖：**`78` 项单测与差分一致性测试**（`tests/`）、**`35` 个策略评测场景**（[`evals/scenarios.json`](evals/scenarios.json) + `evals/rsi_gate_check.py`）、**`10` 条 Lean 4.34 定理**与 **`12` 条 `RaisinTT` 定理**。

---

## 9. 文档、结构与版本历史

### 文档导航

| 主题 | 文档 |
|---|---|
| **入门** | [开始使用](docs/getting-started.zh-CN.md) · [Skill 选择与使用](docs/skill-selection.zh-CN.md) · [核心概念](docs/concepts.zh-CN.md) |
| **v3.5 新特性** | [Harbor 记录与 DAG 空洞重构](docs/harbor.zh-CN.md) · [统一多轮 RSI、宏观 NGP 与 RaisinLang](docs/rsi-and-macro-ngp.zh-CN.md) · [PERFITRSI 调研报告](docs/research/perfitrsi_runtime_and_statistical_gate_research.md) |
| **工程与评分** | [Blueprint 蓝图](docs/blueprint.zh-CN.md) · [多层蓝图、最小拆解与 Lean 4](docs/multi-layer-and-anti-cartesian.zh-CN.md) · [Rubric 评分（`linear` 与 `well-v1`）](docs/rubric.zh-CN.md) |
| **平台与规范** | [Agent 平台兼容性（9 平台）](docs/agent-platforms.zh-CN.md) · [Codex 插件](docs/codex-plugin.zh-CN.md) · [v1 到 v2 迁移](docs/migration-v1-v2.zh-CN.md) · [写作规范](docs/writing-style.zh-CN.md) |

### 仓库结构

```text
core/                   共享契约（core.md、harbor.md、substrate-cron.md），同步入全部 7 个 skill
formal/b3elean/         零 Mathlib Lean v4.34.0 形式化校验器（10 条定理）
formal/raisin_ngp_rsi/  Ring-0 RaisinLang（.rsn）宏观 NGP + PERFITRSI 内核（12 条 RaisinTT 定理）
*-cron-builder/         五个通用核心编排 skill（compete、execution、learn、optimization、looper）
b3e-math-{macro,micro}/ 两个附带 Lean 4 形式化数学配套 skill
bin/ & scripts/         统一 CLI、harbor_recorder.py、verify_raisin.sh、同步/安装/lint/全量检查脚本
evals/ & tests/         35 个策略场景、rsi_gate_check.py 与 78 项单测及差分一致性测试
templates/ & examples/  蓝图、多层栈、oracle、rubric、PERFITRSI 策略模板与 RSI 样例提示词
plugins/b3ehive/        Codex 与 Antigravity 原生插件包
docs/                   中英配对文档与架构调研报告
```

### 版本历史

<details>
<summary><b>v3.5.1 —— 后训练就绪 Harbor 1.0（分段 <code>task.toml</code>、无损 Antigravity/Codex/OpenAI ATIF v2、<code>--strict-posttrain</code> 与 <code>export-sft</code>）</b></summary>

- 升级 `scripts/harbor_recorder.py` 与 `core/harbor.md`：胶囊强制输出标准分段 Harbor 1.0 `task.toml`（`version = "1.0"`、`[metadata]`、`[agent]`、`[environment]`、`[verifier]`），`record-item` 支持逐题粒度的 `--task-kind`、`--dockerfile-file`、`--cpus`、`--memory`、`--storage-size` 与 `--verifier-timeout-sec`。
- 升级 `record-session`：在保持 `raw_transcript.jsonl` 逐字节不可变前提下，无损规范化 Antigravity、Codex rollout JSONL 与 OpenAI JSONL 为标准 ATIF v2（`reasoning_content`、结构化 `tool_calls`、配对 `observation.results` 与 `prompt`/`completion`/`cached` token 汇总）。
- 新增 `harbor validate --strict-posttrain`（拦截占位工作区与桩脚本）和 `harbor export-sft`（支持 `--exclude-task-kind` 与 `--mask-path-prefix` 路径脱敏的 OpenAI Chat/Tool-Call SFT JSONL 导出）。

</details>

<details>
<summary><b>v3.5.0 —— 规范 Harbor 归档（DAG 空洞重构）、统一宏观 NGP（6:3:1）+ PERFITRSI + RaisinLang RSI</b></summary>

- 新增可开关、默认开启的 `Harbor 1.0` + `ATIF v2` 引擎（`bin/b3ehive harbor`、`core/harbor.md`）：每个独立任务必问 `local`/`cf`/`ssh`/`off` 冷存，独立目录保存不可变原始蓝图与全量 `rawsessions/`，自动审计并重构 DAG 任务空洞。
- 优雅合并 `ngp-boost` 与 `rsi` 为可开关多轮统一引擎（`B3_MACRO_NGP`、`B3_RSI_GATE`、`B3_EXACT_EARLY_STOP`、`B3_RAISIN_ENGINE`）：宏观 NGP `6好3坏1奇怪` + MAD 鲁棒优势 + PERFITRSI 统计闸门 / 精确早停 / 单次解盲锁 + Ring-0 RaisinLang 原生内核（`formal/raisin_ngp_rsi/`）。
- 新增双语专题文档与 `tests/test_harbor.py`、`tests/test_rsi_ngp_raisin.py`。

</details>

<details>
<summary><b>v3.3.0 —— 入口精简 74.5%、势阱评分（<code>well-v1</code>）与附带 <code>b3e-math</code> 双 Skill</b></summary>

- 五核入口由 9,047 降至 2,304 `o200k_base` tokens（−74.5%）；新增可选 `well-v1` 势阱评分（等权「中/中」= 50，「好/差」= 29.29）；收紧缺证据、平分回退、NGP 灾难清除与盲审防泄漏。
- 随仓附带 `b3e-math-macro` 与 `b3e-math-micro` 及五道 S+ 校验门禁（`PutnamBench 672/672` S+ 打穿）。

</details>

<details>
<summary><b>v3.2.0 —— 六模式优化引擎 + Antigravity / Pi / OMP 全平台兼容</b></summary>

- 新增 `open`、`ngp-boost`（`3:1:1`）、`rubric` 与延后 `blind-review` 模式（`optimization_modes.py`），并新增 Antigravity（`agy`）、Pi 与 OMP 原生支持。

</details>

<details>
<summary><b>v3.1.0、v3.0.0 与 v2.0.0 —— 实证 LOC 门禁、多层蓝图栈、奥卡姆拆解、Lean 4.34 校验与 v2 演进</b></summary>

- `v3.1.0`：实证 `est_loc` / `estimate_basis` / `source_files` 反纸面预算门禁与强化版 `B3ELean.ItemsBounded`。
- `v3.0.0`：`master` / `platform` / `leaf` 三层栈、奥卡姆最小拆解、`formal/b3elean/` Lean `v4.34.0` 校验器。
- `v2.0.0`：统一 `core v2` + `loop v2`、oracle 先行、结构定词 lint 与 `b3ehive doctor`。

</details>

---

## 名与许可

`b3` = Blueprint、Batch、Behavior；`hive` = 蜂群。

MITNC-1.0 (MIT + No Claude, `LicenseRef-MITNC-1.0`) © Weiyang（[@weiyangzen](https://github.com/weiyangzen)）
