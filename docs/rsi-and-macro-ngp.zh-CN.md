# 统一多轮 RSI 与宏观 NGP（`6好3坏1奇怪`）+ PERFITRSI + RaisinLang

[English](rsi-and-macro-ngp.md)

`b3ehive v3.5.0` 将 `ngp-boost` 与递归自我改进（`rsi`）优雅合并为同一套可开关引擎，
融合**宏观 NGP 理念（`6好3坏1奇怪`）**、**PERFITRSI v0.13.0** 严格统计闸门与精确早停，
以及 Ring-0 **RaisinLang（`.rsn`）** 原生校验内核（`formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn`）。

## 1. 为什么 RSI 与 NGP 可以优雅合并

在 v3.3 中，`ngp-boost` 仅做单环 `3:1:1` 候选池探测与普通 z-score，而 RSI 仅以样例提示词
（`examples/rsi-prompt.zh-CN.md`）存在。在 `v3.5.0` 中，两者统一为同一状态机：

```text
单轮宏观 NGP  = 6好 / 3坏 / 1奇怪 候选池探测 + MAD 鲁棒优势估计
多轮 RSI      = 多轮宏观 NGP
              + PERFITRSI 精确统计审核闸门与 alpha/(i*(i+1)) 显著性预算分配
              + 零决策损失 (required, control) 精确早停筛选
              + 确认留出集单次解盲锁（防复用刷榜）
              + 第 7 律仪器自进化循环（每 K 轮验收对象自动触发）
```

每一项子能力均为独立开关，单轮 `ngp-boost`、微观 `3:1:1` 消融、纯 Python 运行与工业级多轮
RSI 可无缝切换。

## 2. 开关矩阵

| 开关 | 可选值 | `rsi` 默认值 | `ngp-boost` 默认值 | 作用 |
|---|---|---|---|---|
| `B3_MACRO_NGP` / `--macro-ngp` | `on` \| `off` | `on`（`6:3:1`） | `off`（`3:1:1`） | 宏观 NGP `6好3坏1奇怪` + MAD/Huber 截断鲁棒优势（`[-3.5, +3.5]`）+ 3 锚点正交排斥 |
| `B3_RSI_GATE` / `--rsi-gate` | `on` \| `off` | `on` | `off` | PERFITRSI 统计闸门 + $\alpha/(i(i+1))$ 递减分配 + Clopper-Pearson / Hoeffding 置信区间 + 分组/成本/延迟守卫 |
| `B3_EXACT_EARLY_STOP` / `--early-stop` | `on` \| `off` | `on` | `off` | 零决策损失 `(required, control)` 精确早停与跨轮 `SessionHistory` 缓存 |
| `B3_RAISIN_ENGINE` / `--engine` | `auto` \| `raisin` \| `python` \| `off` | `auto` | `auto` | Ring-0 原生 RaisinLang Mach-O/ELF 内核与纯 Python 等价镜像（实测最大差 `< 1e-11`） |
| `--instrument-cadence` | 整数 `K >= 0` | `3` | `0` | 每验收 `K` 轮对象循环后，自动切入一轮第 7 律 `instrument` 仪器进化 |

## 3. 宏观 NGP（`6好3坏1奇怪`）如何提升鲁棒性

1. **6 好（`60%`）**：兼顾领跑者 3× 加速、次优正交探索、多赢家权重/补丁重组（Soup）、
   `winners - 3bad` 对比外推、瓶颈精修与抗退化加固，避免单脉脆弱。
2. **3 坏（`30%`）**：同步维护 3 个正交负锚点（主失败边界、过拟合/分组退化哨兵、正交排斥锚），
   杜绝多轮 RSI 在相邻失败盆地间反复震荡。
3. **1 奇怪（`10%`）**：保留高机制距离的非贪心跃迁通道，附 `grace_rounds` 宽限期并在
   `subprime_overtake` 时自动晋升。
4. **MAD/Huber 截断鲁棒优势**：在 Ring-0 Raisin 内核中用中位数 + `1.4826 * MAD` 替代脆弱均值/方差，
   即使某个异常探针报出 `+1e6` 离群分，也不会把正常赢家的优势压成负值。

## 4. Ring-0 RaisinLang 内核与 PERFITRSI 深度融合

`formal/raisin_ngp_rsi/ngp_rsi_kernel.rsn` 零外部导入、零 libc、零系统调用（`0 svc #0`）：

- 内嵌 **12 条 `RaisinTT` 形式化定理**（`raisin prove` 微秒级验证，可 1:1 导出 Lean 4）。
- 支持 `raisin-arm64`（Apple Silicon Mach-O `.dylib`）与 `raisin`（Linux x86-64 ELF `.so`）原生编译，
  与 Python 镜像实测差分误差 `1.39e-17`（`< 1e-11` 门禁）。
- 完整实现上游调研报告 [`docs/research/perfitrsi_runtime_and_statistical_gate_research.md`](research/perfitrsi_runtime_and_statistical_gate_research.md)
  中的核心机制：Clopper-Pearson Bonferroni 95% 配对置信区间（与 SciPy beta 分位数误差 `< 2e-12`）、
  多重复评判 Hoeffding 上界、无限轮 $\alpha_i = \frac{\alpha}{i(i+1)}$ 显著性预算守恒，以及零决策损失精确早停。

## 5. 命令行速览

```bash
# 验证 Ring-0 RaisinLang 内核与 Python 差分一致性
bin/b3ehive verify-raisin

# 初始化统一多轮 RSI（宏观 NGP 6:3:1 + PERFITRSI + RaisinLang）
bin/b3ehive optimize rsi-init --zoo-size 8 --instrument-cadence 3 --out rsi_state.json

# 规划第 1 轮（输出 6好/3坏/1奇怪 槽位、object/instrument 轨道与本轮 alpha_i）
bin/b3ehive optimize rsi-plan --state rsi_state.json --round 1 --out r1_plan.json

# 零决策损失精确早停候选筛选（跨轮缓存复用）
bin/b3ehive optimize rsi-screen --panel panel.json --session-cache cache.json --verify-exact

# 推进一轮：MAD 鲁棒池更新 + PERFITRSI 统计闸门验收
bin/b3ehive optimize rsi-step --state rsi_state.json --results r1_results.json --paired-eval r1_pairs.json

# 确认留出集单次解盲锁
bin/b3ehive optimize rsi-study-lock --registry study.json --action register --study-id s1 --cases-file holdout.json
bin/b3ehive optimize rsi-study-lock --registry study.json --action unblind --study-id s1
```
