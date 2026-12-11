# b3ehive

[English](README.md)

**五编排，一律，一环，Lean 4 形式化校验。**

b3ehive 把编码 agent 编成蜂群。五个 skill 各司一类工作；共守一部短律，共用一个尝试循环；未经复跑，一概不收。

## What's New in v3.3.0 · 本版更新

Optimized by `gpt-6.3-astra xhigh`.

- **少读 74.5% 的入口文本。** 五个 skill 的入口合计从 **9,047 降至 2,304 tokens**，六种优化模式全部保留。以 `open` 为例，算上共享规则和必读章节，从 4,529 降至 1,784 tokens。这是[静态输入计量](evals/README.zh-CN.md)，不是账单降幅。
- **让短板在分数里显现。** 默认仍用线性评分。若不希望长处抵消明显短板，可启用势阱评分 `well-v1`。等权时，「中 / 中」与「好 / 差」的线性分都是 50，势阱分分别为 **50 和 29.29**。[运行示例](docs/rubric.zh-CN.md)。
- **收紧验收。** 缺证据不得分，与已验证的历史最佳分打平也要回退。NGP 拒绝无效批次，先淘汰灾难性候选，再考虑保护期。盲审隐藏原始路径，丢弃自投，拒绝重复票。

**从 v3.2 升级：** 开工前保存 `rubric-validate` 返回的完整摘要，用 `rubric-score --expected-sha` 传入。摘要改变或旧账本只有短哈希时，另开账本。切换公式前重算基线、校准目标。详见[迁移指南](docs/rubric.zh-CN.md)和[更新日志](CHANGELOG.md)。

## 五编排

| Skill | 用于 | 编排 |
|---|---|---|
| [`compete`](compete-cron-builder/SKILL.md) | 单轮方案比较、根因、审计 | 一轮有边界的并行比较；先 oracle，次盲审，再计票（自投作废）；或发现去重取并集 |
| [`execution`](execution-cron-builder/SKILL.md) | 长程实现或多目标矩阵 | 单份 blueprint 或 `master` / `platform` / `leaf` 三层栈化 DAG；奥卡姆最小拆解；worker 隔离；`b3elean` 认证；master 验收 |
| [`learn`](learn-cron-builder/SKILL.md) | 陌生代码、迁移、翻译、外部知识 | 锁定 manifest 一一映射，或建 canon；深度可选 `what`、`how`、`why` |
| [`optimization`](optimization-cron-builder/SKILL.md) | 更快、更小、更省、更简或更高质量 | 六模式：`measured` 冻结测量、`design` 设计研究、`open` 开放自检（`N` 轮）、`ngp-boost` 非贪心 3好1坏1奇怪探索与 `Z` 候选池、`rubric` 加权好中差封闭评分、`blind-review` 延后独立盲审 |
| [`looper`](looper-cron-builder/SKILL.md) | 外挂 loop 粒度或共享治理 | 挂到 item、metric 或 surface 的可选层 |

## 结构

```text
core/core.md ─────────── 七律 + 定词表 ──┐
                                         ├── 同步入每个 skill
looper-cron-builder/loop.md ── 尝试循环 ─┘

SKILL.md ── 判断：何时用、如何拆、用何 oracle、取何形状、何时止
生成物   ── 机制：gate、harness、receipt、hook、cron 与 flow 配置
```

提示词载判断，产物载机制。不可违之规，化为生成的检查，不复述。

![结构：core 与 loop 同步进五个 skill](docs/diagrams/hive.gif)

core 与 loop 只写一次，同步进五个 skill；机制落到生成物。亮起顺序是示意。

## 七律

1. **一源。** 一份 blueprint。`[ ]` 未做，`[_]` 已交，`[x]` 已收。
2. **先立判官。** 开工前，每条定 oracle。
3. **引而后断。** 外部事实出自已钉的 canon。
4. **复跑方收。** receipt、重算指标、新输入。
5. **先租后用。** 无奖励累积至暂停。
6. **隔离如实。** 一 worker 一工作区，请求逐一计数。
7. **察器而不改器。**

动词即授权：worker *claim*、*submit*；oracle *measure*；非作者评审 *judge*；master *accept*、*reject*、*revert*；looper *lease*、*pause*、*retire*。他种搭配，lint 拒之。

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

形状：`single`；`relay`（模型族交替，新 session，仓库即记忆）；`review`（每轮新的只读非作者评审）；`lanes`（并行，由 compete 选）。`B3_LOOP=full|single|null` 供消融。looper skill 是可选的外挂层，用于定义 loop 粒度和治理。

![尝试环：前进进棘轮，退回再试](docs/diagrams/loop.gif)

前进交给棘轮，退回再试。两滞才重规划，三滞才暂停。轮次是示意。

## 外部知识

- **Canon。** learn 从文档 MCP、规范、datasheet、源码、策展 wiki 建条目；每条记版本、哈希、级别（`V` 一手、`F` 社区、`I` 推断）、许可、所辖决策。决策需要时引之。
- **仪器。** profiler 与 analyzer 先探测后用，记入 `instruments.tsv`，附诊断手册。

b3ehive 不内置领域知识。CUDA 文档 MCP、kernel wiki、Nsight Compute skill 一类领域包，经 canon 与仪器接入。

## RSI 样例

[`examples/rsi-prompt.zh-CN.md`](examples/rsi-prompt.zh-CN.md) 是一份递归自我改进（RSI）样例提示词：一个循环在冻结 oracle 下改进目标；另一个循环经由冻结评测集上的影子竞争，改进做事的仪器本身（skill、校验器、脚本）。每个改动都由 master 接受，仪器改动都可回滚。

## 安装

```bash
git clone https://github.com/weiyangzen/b3ehive.git && cd b3ehive
scripts/install_skills.sh --target all --scope user --link
```

`--link` 以软链接安装，`git pull` 即更新各平台（含 Codex、Claude Code、Cursor、Grok Build、opencode、OpenClaw、Hermes、Antigravity、Pi、OMP）。不加则复制并写版本戳，`bin/b3ehive doctor` 可查漂移。安装路径见 [docs/agent-platforms.zh-CN.md](docs/agent-platforms.zh-CN.md)。

grokbot 使用专用集合：`unzip grokbot/grokbot-<skill>-skill.zip -d ~/.claude/skills/`，或 `scripts/install_skills.sh --target grokbot`。只有 grokbot 加载这些 skill，其 subagent 只以 `claude --dangerously-skip-permissions` 运行。详见 [docs/agent-platforms.zh-CN.md](docs/agent-platforms.zh-CN.md#grokbot-专用-skill-集)。

## 从这里开始

- 新安装：[开始使用](docs/getting-started.zh-CN.md)
- 按任务选择编排：[Skill 选择与使用](docs/skill-selection.zh-CN.md)
- 多层蓝图、最小拆解与 `b3elean`：[多层蓝图、最小拆解与 Lean 4 校验](docs/multi-layer-and-anti-cartesian.zh-CN.md)
- 理解 v1 到 v2 演进：[v1 到 v2 迁移](docs/migration-v1-v2.zh-CN.md)
- 编写和审查文档：[写作规范](docs/writing-style.zh-CN.md)

## 使用

```text
Use execution-cron-builder for this repository and this blueprint.
Use compete-cron-builder to pick the root cause; the oracle is `make test`.
Use learn-cron-builder to build a canon from these specs for BLUEPRINT.md.
Use optimization-cron-builder in measured mode on this kernel. Compare candidates
serially and re-run the oracle after each candidate.
Use looper-cron-builder only when an external loop must set granularity or share
a weekly budget.
```

```bash
bin/b3ehive compete --question-type precision \
  --oracle-command 'make check CANDIDATE={candidate_dir}' --oracle-runs 3 \
  "Pick the root cause of the failing scheduler test"
```

runner 取自 `B3EHIVE_AGENT_RUNNER`；`--mock` 为空跑。

![使用：按工作选编排](docs/diagrams/use.gif)

skill 亮起时，日志给出本页的调用句。顺序是示意。

不存在 `b3ehive execution` 或 `b3ehive learn` 命令。这些名称指的是 agent
加载并遵循的 skill。CLI 提供维护命令和直接运行 competition 的入口。

## 检查

```bash
bin/b3ehive --version                          # 评分前核对版本
scripts/check_all.sh                           # 同步、lint、单测、布局、平台与 b3elean 自检
bin/b3ehive doctor --repo .                    # 过期安装与控制器
scripts/validate_stack.sh stack <manifest>     # 多层 DAG、dag_ordered 路径、边界与 Gantt 投影
scripts/verify_b3elean.sh stack <manifest>     # Lean 4.34 b3elean 认证（--cert 输出内核证人）
```

[32 个场景](evals/scenarios.json)为每个 skill 覆盖中文、非代码和对抗用例。
[策略选择对照](evals/README.zh-CN.md)中，Ministral 从 27/32 提升到 32/32，Qwen 从 29/32 提升到 32/32。
这是开发集上的动作选择，不是端到端 agent 任务通过率。

## v2 一览

| | v1 | v2 |
|---|---|---|
| SKILL.md 正文 | 11,461 词 | 3,432 词 |
| execution 单次加载 | 约 11.1k token | 约 3.0k token |
| 共享契约 | 约 3.8k token，寄于 looper | 约 1.1k token，core + loop，同步入各 skill |
| 验收 | 自测加仓库 gate | 每条 oracle、receipt、master 复跑、新输入 |
| 外部知识 | 无 | canon 与仪器 |
| optimization | 研究文档 | measured 与 design 两模式 |
| compete 选择 | 按 id 取前；自投计入；关键词猜题型 | oracle、盲审、去自投计票；题型由调用方定 |
| 校验 | 词汇存在性 | 结构与定词 lint、单测、行为评测 |

移出正文的规则，存于各 skill 的 `references/lessons.md`。

## v3.1 + v3.2 重大改进（What's New）

`v3.1.0` 与 `v3.2.0` 构成两项核心工程升级：**`v3.1.0` 用实证 LOC 预算门禁与强化版 Lean 4 证明机械堵死“纸面预算造假”**，**`v3.2.0` 将 `optimization` 全面升级为六模式迭代引擎并扩展至 10 个主流 Agent 平台**。

### v3.2.0 —— `optimization` 六模式大升级 + Antigravity / Pi / OMP 全链路兼容

`optimization-cron-builder` 在原有 `measured`（基准测量）与 `design`（架构研究）之外，新增 **4 套结构化多轮优化模式**，全部配零依赖机械引擎 `optimization-cron-builder/scripts/optimization_modes.py`（`bin/b3ehive optimize`）：

1. **模式 1（`open`）—— 开放式自检优化（重复 `N` 轮）**：严格闭环 `self-grill（带 path:line 或复现证据）-> patch blueprint（仅 minor-append，不改动已 [x] 条目）-> 隔离修复 -> master 复跑与棘轮`，逐轮写入 `open_rounds.tsv`。
2. **模式 1.X（`ngp-boost`）—— 开放式探索 Non-Greedy Probing Boost（`N` 轮 + 大小 `Z` 候选池 zoo）**：在模式 1 上引入非贪心探索逻辑与有界候选池（`len(pool) <= Z`），每轮在隔离 scout oracle 上按 **3 好 / 1 坏 / 1 奇怪** 探测：
   - **3 好（`3x` 加速）**：对正优势机制给 `step_mult = 3.0` 深度推进、胜者重组与 `winners - losers` 对比外推；
   - **1 坏（抑制）**：对过冲/弱方向做 `step_mult <= 0.35` 抑制并写入抑制账本（无新证据拦截复试），同时作为对比排斥负锚点；
   - **1 奇怪（宽限期尝试）**：给高机制距离/次优探索方向发放 `grace_rounds` 宽限期与 max-min 多样性保护，一旦反超 leader（`subprime_overtake`）自动晋升 `good`。
3. **模式 2（`rubric`）—— 封闭式加权 Rubric 优化（`N` 轮分数轨迹）**：开工前冻结加权 `rubric.json`（锁定 `rubric_sha256` 防篡改，支持正交轴**笛卡尔积**生成与显式 `excluded_cells`），每轮按最大加权遗憾（regret）推进，逐项按 **好 / 中 / 差（`good` / `mid` / `poor`）** 附证据评分（无证据自动降级为 `poor`）、强制 `veto` 一票否决，并记录 `N` 轮分数轨迹 `rubric_scores.tsv`。
4. **模式 3（`blind-review`）—— 延后独立盲审优化**：先完整跑完模式 1 的全部 `N` 轮并锁存每轮不可变快照（期间零盲审介入）；仅当 `open_phase_complete: true` 后才执行 `blind-seal` 洗牌去标识化（剥离轮次号、时间戳与自检叙述），开启独立非作者盲审，`blind-unseal` 自动剔除自投、淘汰未过 oracle 或回归轮次，并在更早轮次胜出时标记 `over_optimization_detected`。
5. **10 个可移植平台 + Antigravity 原生插件**：新增 **Antigravity (`agy`)**、**Pi (`pi`)** 与 **OMP (`omp`)** 一等公民支持（`scripts/install_skills.sh --target antigravity|agy|pi|omp|all`、`bin/b3ehive doctor`、`core/substrate-cron.md`、`config.yaml` 与 `plugins/b3ehive/plugin.json`）。

| 模式 / 维度 | v3.1.0 | v3.2.0 |
|---|---|---|
| 模式 1（`open`） | 无 | 开放式优化：`self-grill -> patch blueprint（不破坏 [x]）-> fix -> master 复跑` 重复 `N` 轮（`open_rounds.tsv`） |
| 模式 1.X（`ngp-boost`） | 无 | 开放式非贪心探索（Non-Greedy Probing Boost）：维护大小 `Z` 的候选池（zoo），每轮按 **3 好（3 倍加速）/ 1 坏（抑制与对比排斥）/ 1 奇怪（带宽限期尝试，反超晋升）** 探测并更新蓝图修复 |
| 模式 2（`rubric`） | 无 | 封闭式优化：冻结加权 `rubric.json`（支持正交轴笛卡尔积生成与 `excluded_cells`），按 **好/中/差（`good`/`mid`/`poor`）** 附证据评分、执行 `veto` 一票否决与 `N` 轮分数轨迹记录（`rubric_scores.tsv`） |
| 模式 3（`blind-review`） | 无 | 延后独立盲审：在模式 1 跑完全部 `N` 轮并锁存每轮快照后，才去标识化开启独立非作者盲审，选出真正最优轮次并识别后期过优化 |
| 机械化 CLI | 无 | `bin/b3ehive optimize <ngp-init\|ngp-plan\|ngp-update\|rubric-cartesian\|rubric-validate\|rubric-score\|blind-seal\|blind-unseal>` |
| 平台兼容 | 7 个可移植目标 + `grokbot` | 新增 **Antigravity (`agy`)**、**Pi (`pi`)** 与 **OMP (`omp`)** 全链路支持（`install_skills.sh` 用户/项目根目录、`doctor` 漂移检查、`substrate-cron.md` / `config.yaml` 无头 runner 与原生 Antigravity 插件清单 `plugins/b3ehive/plugin.json`） |

### v3.1.0 —— 实证 LOC 反“纸面预算”门禁与强化版 Lean 4 证明

彻底堵死 `v3.0.0` 中未拆分 2 万行单体或数百文件 1:1 `learn` 分片靠纸面填写 `budget: loc<4800` 蒙混过关的漏洞：

- **实证预算强制校验（`budget_enforcement: "empirical"` / `--strict-budget`）**：必填 `budget`、`est_loc`（`0 < est_loc <= budget <= cap`）与可验证 `estimate_basis`，机械拒绝纸面预算。
- **1:1 `learn` 分片硬下限**：1:1 `Docs/learn/` 分片强制必填 `source_files` 并校验 `source_files * min_loc_per_learn_file <= est_loc <= budget`（默认每文件 ≥ 60 LOC）。
- **路径宽度反单体门禁 + Lean 4 强化**：拦截跨越 `> 8` 个独立路径前缀的非豁免单体项，强化 Lean `v4.34.0` 定理 `B3ELean.ItemsBounded` 证明 `0 < estLoc <= budgetLoc <= budgetCap`，并在甘特图展示 `Est / Budget` 汇总。

| 维度 | v3.0.0 | v3.1.0 |
|---|---|---|
| LOC 预算门禁 | 仅检查可选字段 `budget: loc<N <= 5000` 字面值 | `budget_enforcement: "empirical"`（及 `--strict-budget`）强制必填 `budget`、`est_loc`（`0 < est_loc <= budget <= cap`）与可验证 `estimate_basis`，机械拒绝纸面预算 |
| 1:1 `learn` 分片上限 | 无校验（单条可塞入数百文件） | 1:1 `Docs/learn/` 分片强制必填 `source_files` 并校验 `source_files * min_loc_per_learn_file <= est_loc <= budget`（默认每文件 ≥ 60 LOC） |
| 单体宽度与 Lean 4 | `ItemsBounded` 仅证明 `budgetLoc <= budgetCap` | 路径宽度反单体门禁（默认 `<= 8` 个独立路径前缀，支持 `teardown`/`scaffolding` 显式豁免）+ 强化版 `B3ELean.ItemsBounded` + Gantt `Est / Budget` 汇总 |

## v3.0.0 新增

| 维度 | v2.3.1 | v3.0.0 |
|---|---|---|
| 蓝图拓扑 | 单份扁平蓝图 | 单份蓝图或三层栈（`master` / `platform` / `leaf`，由 `blueprint_stack.json` 声明） |
| 拆解原则 | 无 | 奥卡姆 / 最低生成式复杂度（`core/core.md` `Factor` + `promote`）：直奔 2,000–5,000 LOC；仅在 `k + M + N < M * N` 时抽 `platform` |
| 边界校验 | 手写脚本 | `bin/b3ehive validate stack \| boundaries \| export-ir`（`dag_ordered` 路径不干扰、零 `leaf ↛ leaf` 与 `platform ↛ leaf`、满二晋升） |
| 形式化校验 | 无 | 同仓 `formal/b3elean/`（Lean `v4.34.0`，零 Mathlib）：`bin/b3ehive verify-lean stack \| oracle \| self-check`、`leanchecker` 与标准公理白名单 |

详见[多层蓝图、奥卡姆最小拆解与 Lean 4 校验](docs/multi-layer-and-anti-cartesian.zh-CN.md)与 [CHANGELOG.md](CHANGELOG.md)。

## v2.3.1 新增

| | v2.2.0 | v2.3.1 |
|---|---|---|
| grokbot | 与 Grok Build 共用安装 | 专用集合：五个 `grokbot-<skill>` 构建 |
| 包 | skill 目录 | `grokbot/grokbot-<skill>-skill.zip`，`unzip ... -d ~/.claude/skills/` |
| 谁可加载 | 任何发现该 skill 的宿主 | 仅 grokbot；其他宿主（含 `claude` 子代理）停止 |
| subagent runtime | 按平台，`auto` 取首个 CLI | 只用 `claude --dangerously-skip-permissions`；不回退 |
| 他平台文件 | 每份都带 | 去掉 Codex、Cursor 与 Codex TUI transport 文件 |
| 构建 | 无 | `scripts/build_grokbot.py`，可复现，`--check` 入 `bin/b3ehive check` |
| 安装与 doctor | 七个目标 | `--target grokbot`；`doctor` 检查 `grokbot-*` 副本 |

该 flag 关闭全部权限检查，`--add-dir` 只指向 claim 的 workspace。完整列表见 [CHANGELOG.md](CHANGELOG.md)。

## 名与许可

`b3` = Blueprint、Batch、Behavior；`hive` = 蜂群。

MIT © Weiyang（[@weiyangzen](https://github.com/weiyangzen)）
