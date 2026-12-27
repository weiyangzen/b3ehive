# Skill 选择与使用

[English](skill-selection.md)

按要解决的问题选择 skill。五个 skill 不是五个必经阶段。一个 skill 足够
时只使用一个；任务需要多种编排时再组合。

```mermaid
flowchart TD
    A[Task] --> B{主要问题是什么？}
    B -->|单轮并行比较| C[compete]
    B -->|执行长期实现| D[execution]
    B -->|理解或转换 source scope| E[learn]
    B -->|串行测量改进或设计| F[optimization]
    B -->|外挂粒度或共享治理| G[looper]
    B -->|多榜或大仓 Lean 4 形式化数学战役| H[b3e-math-macro]
    B -->|单题超难 Lean 4 定理 + S+ 校验| I[b3e-math-micro]
```

这张图只用于快速选择。每个 skill 的输入、输出和验收规则见下文。

## `compete-cron-builder`

`compete` 执行一次有边界的比较轮。它让多个 candidate 并行回答同一个冻结
问题，再选择结果或合并 findings。

### 适用场景

- 多个方案可以解决同一个问题；
- 需要查找根因；
- 需要做审计或覆盖检查；
- 需要选择 blueprint 或 execution plan。

### 不适用场景

- 正确实现已经清楚；
- 任务需要长期实现，而不是做选择；
- 没有 oracle 或 review protocol。

### 最小输入

- 冻结的问题；
- `precision`、`coverage`、`audit`、`repair`、`blueprint` 或
  `execution_choice` 等 question type；
- 候选数量和选择数量；
- oracle command 或 review protocol；
- agent runner。

### 主要输出

run 会产生 candidates、receipts、measurements、selection evidence，以及
选中的 proposal 或去重后的 findings。

### Prompt

```text
Use compete-cron-builder.
Question: find the root cause of the failing scheduler test.
Question type: precision.
Oracle: make check CANDIDATE={candidate_dir}.
Run the oracle three times and select one repair.
Do not count a candidate's own vote.
```

### 验收

先运行 oracle，再进行 blind review 和投票。没有 reproduction 的 audit
finding 无效。

### 常见误用

不要按 candidate id 顺序选择。不要把未经验证的意见集合称为 coverage
结果。

## `execution-cron-builder`

### 适用场景

- 任务有多个相互依赖的实现项；
- worker 需要隔离 workspace；
- run 需要 claim、receipt、checkpoint 或 repair generation；
- 任务需要长期运行。

### 不适用场景

- 一个 agent 可以安全完成的小修改；
- 目标或验收规则不清楚；
- 任务没有稳定的 specification。

### 最小输入

- 目标和 repository scope；
- blueprint path 和 item grammar；
- dependencies 和 owned paths；
- 每个 item 的 oracle；
- platform、substrate、lifecycle、budget 和 stop condition。

### 主要输出

run 会产生 authoritative blueprint、隔离的 claims、worker submissions、
receipts、integration records、acceptance evidence 和只读状态投影。

### Prompt

```text
Use execution-cron-builder for this repository.
First inspect the repository instructions and dirty state.
Create a frozen blueprint for the implementation.
Every item must declare depends_on, owned_paths, oracle, tier, and budget.
Use a bounded lifecycle. Workers may submit; only the master may accept.
Re-run each oracle after integration.
```

### 验收

master 集成 submission，在要求的 tier 上重新运行 item 的 oracle，并记录
evidence 后，才能把 item 改为 `[x]`。

### 常见误用

不要在 specification 冻结前启动 worker。不要让 worker 修改 canonical
blueprint，也不要让 worker 验收自己的 submission。

## `learn-cron-builder`

### 适用场景

- source scope 陌生；
- 需要转换代码或 schema；
- 需要保持结构对应地翻译文档；
- 需要把外部文档变成 pinned canon。

### 不适用场景

- source scope 已经理解；
- 一个短回答已经足够；
- 任务需要开放式研究，但没有 locked scope。

### 最小输入

- frozen source scope；
- `source_manifest.tsv`；
- target contract；
- route decision；
- traceability 规则。

### 主要输出

输出可以是一对一学习笔记、转换后的文件、翻译文档，或带 excerpts 和
hashes 的 canon manifest。

### Prompt

```text
Use learn-cron-builder in understand mode.
Lock the source scope to src/ and preserve its file and folder shape.
Create a source manifest before writing notes.
Every note must trace to a source row.
Leave source files unchanged.
```

### 验收

manifest 必须精确覆盖 scope。每个输出都必须追溯到 source row。翻译必须
保留 headings、anchors、links、code blocks、tables 和 glossary decisions。

### 常见误用

不要用读完后才选择的文件列表替换 locked manifest。不要把 broad summary
当作一对一覆盖的证明。

## `optimization-cron-builder`

`optimization` 按验证面提供六种模式：

- `measured`：冻结 oracle 合同下的串行基准比较（`B3_STATS` 成对交替试验）；
- `design`：按既定 design philosophy 产出架构研究（`Stage_*_AR`）；
- `open`（模式 1）：开放式优化，`self-grill -> patch blueprint -> fix` 重复 `N` 轮；
- `ngp-boost`（模式 1.X）：开放式 Non-Greedy Probing Boost，维护大小 `Z` 的候选池（zoo），每轮按 **3 好（3 倍加速）/ 1 坏（抑制）/ 1 奇怪（宽限期尝试）** 探测；
- `rubric`（模式 2）：封闭式优化，冻结加权 `rubric.json`（内部可用正交轴笛卡尔积生成），按 **好/中/差（`good`/`mid`/`poor`）** 附证据评分并记录 `N` 轮分数轨迹；
- `blind-review`（模式 3）：在模式 1 全部 `N` 轮跑完并锁存快照后，才去标识化开启独立非作者盲审，选出真正最优轮次。

### 适用场景

- 目标是更快、更小、更省、更简或更高质量；
- 有 benchmark、加权 rubric 或非回归门禁可验证改进；
- 需要多轮开放式自检、非贪心候选池探索或延后独立盲审；
- 需要按照明确的 design philosophy 改进设计。

### 不适用场景

- 没有任何 objective、rubric 或非回归门禁；
- 任务只是一轮方案比选（用 `compete`）；
- 单次正确性修复没有多轮优化目标。

### 最小输入

- `measured`：oracle contract、workload、baseline、tolerance、测量方法、instrument 与 budget。
- `design`：design philosophy 与 stage blueprint。
- `open` / `blind-review`：目标仓库、非回归门禁、轮次上限 `N`（模式 3 另附独立盲审协议）。
- `ngp-boost`：目标仓库、隔离 scout oracle、轮次上限 `N` 与候选池上限 `Z`。
- `rubric`：冻结的加权 `rubric.json`（或笛卡尔积 `axes.json`，含好/中/差锚点）与轮次上限 `N`。冻结摘要前选择[线性或势阱评分](rubric.zh-CN.md)。

### 主要输出

- `measured`：before/after receipts、`hypotheses.tsv` 与被接受的修改。
- `design`：authoritative AR blueprint 与每个 accepted item 的 research document。
- `open`：`open_rounds.tsv`、增量追加的蓝图条目与 master 复跑验收的修复。
- `ngp-boost`：`ngp_zoo_state.json`、`ngp_zoo_ledger.tsv`、抑制账本与 `oracle.full` 复验胜出修复。
- `rubric`：跨 `N` 轮的 `rubric_scores.tsv` 分数轨迹与棘轮验收修复。
- `blind-review`：每轮不可变快照、`blind_selection.json` 与 master 复跑验收的最优轮次。

### Prompt

```text
Use optimization-cron-builder in ngp-boost mode (N=4, zoo Z=5).
Run self-grill and 3-good (3x accelerate) / 1-bad (inhibit) / 1-weird (grace)
probing on the disjoint scout oracle, patch the blueprint, and fix cleanly.
Finalize on fresh oracle.full inputs before master acceptance.
```

### 验收

baseline 必须可复现；冻结的 rubric 与合同不得漂移（`rubric_sha256`）；无证据的
`good`/`mid` 评分自动降级为 `poor`；模式 3 盲审仅在 `open_phase_complete: true`
后封包开启；只有 master 复跑通过才能验收 `[x]`。
用 `--expected-sha` 传入原始完整摘要。只与同一摘要下已验证的最高分比较，平分记账后回退。
按公开别名另行准备匿名副本；`blind-seal` 不复制文件，也不对内容脱敏。

### 常见误用

不要把单次本地运行或自吹摘要当作优化证据。不要在看到中间结果后篡改 benchmark 或
rubric。不要把轮次号或 self-grill 说明泄露给模式 3 盲审评审员。

## `looper-cron-builder`

`looper` 是可选的外挂层。它把 loop 挂到 item、metric 或 surface，并定义 loop
的粒度。选中的 skill 通常已经内化最小工作单元，不需要为每个最小动作单独定义
一个 looper。只有 loop 需要明确的 budget、side-effect policy、共享资源边界，
或需要挂在不同粒度上时，才使用 `looper`。

### 适用场景

- loop 需要在明确粒度上挂到 item、metric 或 surface；
- 目标需要重复尝试；
- 多个 loop 共享预算；
- 尝试需要 lease、side-effect gate、ROI 或 pause 规则；
- 长期运行的进程需要受控恢复。

### 不适用场景

- 一次 bounded attempt 已经足够；
- 选中的 skill 已经处理最小工作单元；
- 没有预算或 stop condition；
- 任务只是简单实现或审查。

### 最小输入

- target 和 oracle 或 monitoring source；
- budget envelope；
- lease policy；
- attempt shape；
- side-effect 规则；
- pause 和 resume 条件。

### 主要输出

run 会产生 loop specifications、leases、attempts、evidence rows、side
effect decisions，以及 `continue`、`pause`、`split`、`escalate` 或 `retire`
等治理决策。

### Prompt

```text
Use looper-cron-builder to govern this benchmark improvement loop.
Each attempt needs a lease for time and tokens.
Pause after three stalled attempts.
Do not repeat the same strategy without new evidence.
Gate network, publish, delete, and protected-path side effects.
```

### 验收

每个 attempt 都有 lease 和 evidence。新 lease 前先处理 pending operator
signals。暂停的 loop 必须有新 budget 和新 strategy 才能恢复。

### 常见误用

不要用 loop 隐藏不清楚的目标。不要重复运行同一个失败 strategy，直到预算
耗尽。

## `b3e-math-macro` *（附带配套 Skill）*

`b3e-math-macro` 是随 `b3ehive` 附带、100% 兼容 `core v2` 与 `loop v2` 的 Lean 4 形式化数学战役编排 skill，用于从单一统一 `M` 槽池调度 $N$ 个榜单或大型定理库：

- Phase 0：冻结只读 `sources/`、执行无答案零污染模式、逐个预热工具链并建立 `<50ms` 本地声明索引。
- Phase 1：按 `T1–T7` 数学方向、`CatCore` 态射等价族、引理基础度与 `D0–D4` 实证可解度全局聚类（严禁把实证可解题误判为缺失 Mathlib 而跳过）。
- Phase 2：在全局统一并发上限 `M` 下按可配优先级序列（`cost-first`、`harvest-first`、`sota-rank1`）派发，保持跨榜防饥饿下限与严格按生命周期升级。
- Phase 3：持续蒸馏 `lemma_bank/` 引理库、以 `K / K` 全量可编译 `.lean` 反证隔离题面 Bug，并由 master 完成 S+ 级终验导出。

## `b3e-math-micro` *（附带配套 Skill）*

`b3e-math-micro` 是随 `b3ehive` 附带、100% 兼容 `core v2` 与 `loop v2` 的单题超难 Lean 4 定理递归拆解与 S+ 校验 skill（覆盖 `1,000–150,000+` LOC 前沿定理）：

- Contract-First 多文件递归树（`Submission.lean ≤ 200L`、先编通 0-error 的 `Spec.lean`、`800–3,500L` 叶模块冻结 `.olean` 并对卡壳模块自动递归再分）。
- `CatCore` 极简具体微理论，以及 `C++ -O3`/SAT 证人发现 → 纯内核 `decide`/`rfl` 认证（严禁 `native_decide`）。
- 叶节点隔离升级（`SKELETON_OK` / `LOW_ERR_0_SORRY` 洁净交接）与针对卡壳叶节点的 NGP `3+1+1` 探测。
- 强制 **S+ 零争议补全校验**：基础 `A+` 洁净项、官方原版验证器 + 独立双文件 Lean 内核 `defeq` Comparator、`0 set_option` 默认预算合规、`K / K` 全量可编译题面 Bug 反证与冷环境洁净重建。

## 组合 skill

使用与任务匹配的最小组合：

```text
learn → execution
compete → execution
optimization → execution
looper → 为 compete、execution 或 optimization run 增加外挂粒度或治理
b3e-math-macro → b3e-math-micro（多榜战役 DAG 将 D3/D4 前沿定理分派给单题递归求解与 S+ 校验）
```

组合是 workflow 选择，不要求每次都加载五个 skill。
