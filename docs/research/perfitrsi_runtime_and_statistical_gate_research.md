# PERFITRSI v0.13.0 作为 `b3ehive` 持久化 RSI 控制面、统计闸门与精确早停引擎的集成调研

> **报告日期**：2026-12-30  
> **上游项目**：**PERFITRSI v0.13.0**（[`jamessfbay/PERFITRSI`](https://github.com/jamessfbay/PERFITRSI)，`MIT` 协议，纯 Rust 独立二进制/Crate，零第三方模型 SDK 依赖）  
> **对齐本仓权威文件**：[`README.md`](../../README.md) · [`examples/rsi-prompt.md`](../../examples/rsi-prompt.md) · [`bin/b3ehive`](../../bin/b3ehive) · [`looper-cron-builder/SKILL.md`](../../looper-cron-builder/SKILL.md) · [`optimization-cron-builder/SKILL.md`](../../optimization-cron-builder/SKILL.md) · [`optimization-cron-builder/scripts/optimization_modes.py`](../../optimization-cron-builder/scripts/optimization_modes.py) · [`evals/scenarios.json`](../../evals/scenarios.json)  
> **状态边界**：研究评估与架构设计提案，**不修改** `core v2` 七律、`loop v2` 协议、已同步的 7 项技能或 `scripts/check_all.sh` 现有门禁。

---

## 1. 一句话研判：完美互补的上下游关系

`b3ehive`（v3.3.0）与 `PERFITRSI`（v0.13.0）并非竞争关系，而是高度互补的**“上层多智能体治理协议 × 底层 Rust 持久化执行与统计引擎”**：

- **`b3ehive` 的不可替代优势**：蓝图单一权威（Law 1）、DAG 与甘特图投影、Lean 4 形式化认证（`formal/b3elean/`）、`ngp-boost` `3-Good/1-Bad/1-Weird` 非贪心探索机制、`well-v1` 平方势阱非补偿评分、`b3e-math-macro/micro` 定理证明体系以及跨 9 大 Agent 平台的技能分发。
- **`b3ehive` 当前的机械薄弱点（正好是 `PERFITRSI` 最硬核的能力）**：
  1. `looper-cron-builder` 的租约（Lease）、预算 envelope、副作用闸门和重试对账目前靠为目标仓库生成 shell/python 脚本落盘，在跨进程崩溃、重复投递、租约过期接管与付费作业幂等方面仍依赖模板脚本自律；
  2. [`examples/rsi-prompt.md`](../../examples/rsi-prompt.md) 明确要求对象循环与工具循环（Instrument Loop, Law 7）具备 `paired fresh-process trials`、`interval must exclude zero`、`holdout set`、`shadow-mode compete` 与防刷榜校验，但 [`optimization_modes.py`](../../optimization-cron-builder/scripts/optimization_modes.py) 尚未将这些统计与防泄漏机制完全机械化；
  3. `compete-cron-builder` 在多候选（`lanes`）批量跑回归/通过率测试时，目前全量跑完再比对，缺少零决策损失的精确早停（Exact Early-Stopping）。

**结论**：保留 `b3ehive` 全部上层法则、`well-v1` 势阱、`ngp-boost` 与 `b3elean`，将 `PERFITRSI` 作为可选底层 Rust 执行引擎（`rsi` 二进制），可在四大接口直接把 `b3ehive` 从“提示词+轻量脚本治理”升级到“事务级、密码学防伪、统计严密的工业级 RSI 运行时”。

---

## 2. 四大核心对接面映射

| `b3ehive` 模块 / 法则 | 现有实现与缺口 | `PERFITRSI v0.13.0` 对应能力 | 具体收益 |
| :--- | :--- | :--- | :--- |
| **`looper-cron-builder`**（Law 5 租约、预算与副作用闸门） | 生成 `.b3ehive/looper/` 或 `.cron/` 下的脚本 broker 与本地账本，缺事务锁与单调栅栏 | `rsi runtime` / `rsi worker`（SQLite WAL + 可选 PostgreSQL `advisory lock`、`worker_fence` 单调栅栏、原子配额预扣 `cases/tokens/micros`、`lookup`/`absent` 作业对账） | 单机 1 小时 1,011,987 唯一事件 + 31,625 重投零重复、满盘无状态损坏；多机杜绝双发付费任务 |
| **Instrument Loop (Law 7)** & `evals/scenarios.json` | 靠人工或简单比例门槛判断技能/验证器改版是否可晋升，多轮自改易触发 p-hacking | `rsi review-gate --policy`（精确有理数判优 + 配对符号/Hoeffding 检验 + 第 $i$ 轮 shadow 自动按 $\alpha/(i(i+1))$ 消耗显著性预算）+ `rsi roster` + `study_registry.py`（跨研究锁定 `confirmation_cases_sha256`） | 机械阻断技能改版在验证集上的多次试错假阳性，强制留出确认集单次解盲、不可复用 |
| **`compete-cron-builder`**（`lanes` 多候选竞争） | 每个候选跑完整 oracle 测试集，成本随候选数线性放大 | `rsi search-session-batch`（基于二值 `(required, control)` 精确界限早停 + 跨轮缓存复用 + 批处理请求） | 零决策损失前提下减少 70%–86% 单格评测调用，批处理把宿主 RPC 次数再压缩 14.6× |
| **Law 4（Accept only what you re-run）与盲审收据防伪** | 依赖 master 本地重跑和文本收据校验，缺乏采集端与执行端分离的密码学证明 | 双 Ed25519 签收协议（`source_key` 签原始观测 JSON，`receipt_key` 复签，`source_record_id` 全局去重） | 防止外部 worker 重放历史成功日志或改名刷收据，审计账本保留不可抵赖 SHA-256 哈希链 |

---

## 3. 上游实证参照：精确早停与筛选效率对比（单一大表 + 逐列独立 🏅 🥈 🥉）

以下数据摘自 `PERFITRSI v0.13.0` 公开可复现基准（6 条 BranchCert 公开链 × 8 轮 × 8 候选，每轮 1,500 道 `required` MATH + 1,500 道 `control` MMLU，共 48 轮，所有方法的 384 个准入决策 100% 一致）：

| 筛选方法（48 轮完整同数据集对比） | 新读分数格数 ($\downarrow$) | 占全表比例 ($\downarrow$) | 相对全表节省 ($\uparrow$) | 决策一致率 ($\uparrow$) | 宿主 RPC 请求次数 ($\downarrow$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **PERFITRSI Session Batch（跨轮历史排序 + 复用）** | 🏅 **`178,439`** | 🏅 **`13.77%`** | 🏅 **`86.23%`** | 🏅 `100.0%` | 🏅 **`12,238`** |
| **PERFITRSI Session Scalar（跨轮历史排序 + 复用）** | 🏅 **`178,439`** | 🏅 **`13.77%`** | 🏅 **`86.23%`** | 🏅 `100.0%` | 🥈 `178,439` |
| **PERFITRSI Session（轮内排序 + 复用）** | 🥉 `227,671` | 🥉 `17.57%` | 🥉 `82.43%` | 🏅 `100.0%` | 🥉 `227,671` |
| BranchCert `Σ+H`（8 种读序均值） | `251,117.25` | `19.38%` | `80.62%` | 🏅 `100.0%` | `251,117.25` |
| PERFITRSI Single-Round（含历史候选排序） | `293,112` | `22.62%` | `77.38%` | 🏅 `100.0%` | `293,112` |
| BranchCert `Σ`（8 种读序均值） | `300,229.75` | `23.17%` | `76.83%` | 🏅 `100.0%` | `300,229.75` |
| BranchCert Official `parent_first_exact` | `581,241` | `44.85%` | `55.15%` | 🏅 `100.0%` | `581,241` |
| Full Tables（全量评测，含共享基线） | `1,296,000` | `100.00%` | `0.00%` | 🏅 `100.0%` | `1,296,000` |

*运行时工程压测参考*：单机 SQLite WAL 1 小时压测写入 `1,011,987` 唯一事件 + `31,625` 重复投递，完整性校验通过（单次投递+重投中位耗时 `12.50 ms`，含两次 CLI 启动）；4 容器 PostgreSQL 16 同步复制演练中 8 并发仅触发 1 次付费分发，主库骤停切备库后 `worker_fence` 从 `1 → 2` 无损接管同一作业且不重复扣费。

---

## 4. `b3ehive` 具体对接架构与协议草案

### 4.1 推荐 CLI 扩展边界（可选后端，零破坏现有无依赖特性）

`b3ehive` 主体保持零外部依赖（Python stdlib + bash），将 `PERFITRSI` 作为可选加速与强治理后端（通过环境变量 `B3_RSI_BIN=/abs/path/to/rsi` 注入，版本锁死校验 `rsi 0.13.0`）：

```text
b3ehive (上层编排: core v2 / loop v2 / DAG / ngp-boost / well-v1 / b3elean)
   ├── b3ehive optimize gate        ──► rsi review-gate --policy <policy.json>
   ├── b3ehive optimize study-*     ──► rsi roster / rsi study + study_registry.sqlite
   ├── b3ehive compete --exact-stop ──► rsi search-session-batch (required + control 零损失早停)
   └── looper (durable backend)     ──► rsi worker <db> <tenant> <repo> <profile> <adapter>
```

### 4.2 Instrument Loop（Law 7 技能进化）推荐 `review-gate` 策略配置

用于保护 `evals/scenarios.json` 与技能 token/延迟红线（替代人工拍脑袋判定）：

```json
{
  "min_pairs": 30,
  "gain_bps": 500,
  "protected_bps": 200,
  "cost_bps": 1000,
  "alpha_bps": 500,
  "measurement": {
    "repeats": 3,
    "judge_version": "b3ehive-eval/v3.3",
    "latency_metric": "wall_ms",
    "groups": ["execution", "compete", "optimization", "learn", "looper"],
    "min_group_pairs": 6,
    "max_group_loss_bps": 100
  }
}
```

- 每次技能改版作为 `shadow` 提交，退出码 `0`（`recommend_review`）才允许进入 master 最终确认；退出码 `1` 自动阻断并输出逐例 `fix / regression / tied / unscored` 审计单。
- 关键防退化约束：`cost_bps: 1000` 守住 token 开销不暴涨，`groups` 确保优化 `optimization` 技能时不会让 `execution` 或 `looper` 场景掉点。

---

## 5. 工程边界、合规核查与避坑清单

1. **绝不替代 `b3ehive` 既有核心能力**：
   - `PERFITRSI` 的内置规则生成器（`Generator::Learn`）仅支持 `≤32` 标量特征的简单合取规则，没有多 Agent 协作、没有 `ngp-boost` 机制距离多样性、也没有 `well-v1` 势阱和 Lean 4 形式化证明；探索与生成永远由 `b3ehive` 侧主导。
2. **明确分离两套“审批”语义**：
   - `PERFITRSI` 中 `study` 解盲凭据不能替代 `runtime` 发布审批凭据；在 `b3ehive` 中，前者映射为“确认留出集解盲”，后者映射为 Law 1 的“Master 将 `[_]` 提升为 `[x]`”。
3. **合规与防火墙洁净度**：
   - `PERFITRSI v0.13.0` 采用纯 MIT 协议，Rust 源码与 `Cargo.toml` 零第三方模型 SDK 依赖；如未来在 `b3ehive` 生态中引用，建议仅调用独立编译的 `rsi` 二进制（或仅 vendor `Cargo.toml` + `src/`），不混入其根目录历史评测 JSON。
4. **统计前提防误用**：
   - `review-gate` 与 `study` 的 Clopper-Pearson / Hoeffding 置信界要求独立同分布样本与单次解盲；若在 `evals/scenarios.json` 上反复偷看并微调提示词，必须切分新的未见测试集并以 `rsi roster` 冻结。

---

## 6. 最小可行试点路线（不改动现有已验收条目）

1. **P0（Instrument Loop 统计卡点，1 天）**：在 `evals/` 新增可选脚本 `evals/rsi_gate_check.py`，将 `evals/compare.py` 的配对输出转换为 `perfit-rsi` 格式并跑 `rsi review-gate`，验证 `b3ehive v3.3` 提示词瘦身前后的配对诊断与退化明细。
2. **P1（`compete` 精确早停原型，2 天）**：为 `compete-cron-builder` 的批量单测 oracle 增加 `--search-batch` 试验通道，通过 `rsi search-session-batch` 驱动单测分批执行，在 1 个真实仓库实测对比全量跑与早停跑的耗时及决策一致性。
3. **P2（`looper` 持久化后端选型，3 天）**：在 `looper-cron-builder/references/` 新增可选的 `substrate-perfitrsi.md` 方案，对比现有 cron 脚本与 `rsi worker`（SQLite WAL）在崩溃恢复、重复事件与配额守恒上的表现。
