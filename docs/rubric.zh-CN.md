# Rubric 评分与迁移

[English](rubric.md) · [模式 2 协议](../optimization-cron-builder/references/rubric-mode.md)

如果不同项的收益可以相互抵消，选默认的**线性评分**。如果更关心剩下的最大缺口，选**势阱评分 `well-v1`**。绝不能失败的要求应设为 **`veto`**，不能只靠提高权重。

## 用同一批等级对照两种公式

在仓库根目录执行下列命令。示例使用合成的评审证据，只演示计算，不代表验收。也可以在本地打开[交互试算页](rubric-well.html?lang=zh)，调整权重和等级。

```bash
sample=examples/rubric
bin/b3ehive optimize rubric-validate --rubric "$sample/well.json"
```

先核对输出摘要是否与示例的冻结值一致。实际运行时，master 在 worker 工作区之外保存原始摘要。不能每轮都从待检查的文件重新生成锁。

```bash
pin=a934be190bed0832155f6372ec9b1960c5ccd16bab92b7ff5aaaea7fa644b7f7
bin/b3ehive optimize rubric-score --rubric "$sample/well.json" \
  --grades "$sample/split.json" --round 0 --expected-sha "$pin"
bin/b3ehive optimize rubric-score --rubric "$sample/well.json" \
  --grades "$sample/balanced.json" --round 1 --expected-sha "$pin" --best-score 29.2893
```

| 安装 / 恢复 | 线性对照分 `linear_score` | 势 `potential` | 势阱分 `weighted_score` |
|---|---:|---:|---:|
| 好 / 差 | 50 | 0.5 | 29.2893 |
| 中 / 中 | 50 | 0.25 | 50 |

## 计算方法

把每项等级归一化为 `u = (当前值 − 差) / (好 − 差)`。默认差、中、好对应 0、0.5、1。权重必须是有限正数。

- 线性：`100 × Σ(w × u) / Σw`。
- 势阱：先算 `Φ = Σ(w × (1 − u)²) / Σw`，再算 `100 × (1 − √Φ)`。

若加权均值为 `μ`，则势等于 `(1 − μ)² + 加权方差`。均值相同时，缺口越集中，势阱分越低。各项同档时，分数与线性一致。分轴得分在组内按同一公式重算，不能把轴分再平均当作总分。

先处理失败的否决项，再按未舍入的损失排序。线性用加权缺口，势阱用加权缺口的平方项 `w × (1 − u)²`。权重 70% 的「中」损失为 0.175，权重 30% 的「差」损失为 0.30，优先修后者。这里假设每项一次修到好的成本相同。

## 从 v3.2 迁移

1. 保留旧评分表、证据和账本。不写 `scoring` 仍按线性评分。要用新公式，在另一份评分表或笛卡尔积轴文件里先写入 `"scoring": "well-v1"`，再验证。核对回执的 `scoring`，旧工具可能忽略该字段。
2. 用同一批历史证据分别回放两种评分，无法还原证据就复跑。检查排名翻转，重新校准目标。例如其余项全好时，只要有 1% 权重为差，势阱分就降至 90。冻结最终目标后再跑基线。
3. 用 `--expected-sha` 传入完整摘要。每个摘要使用独立的 `--ledger`，旧版短哈希不够。仅线性模式可改用可信的评分文件字段 `rubric_sha256`。多个锁必须一致。
4. 基线之后传入 `--best-score`。它是同一摘要下 master 已验证的最高分，精确到四位小数，不是上轮分数或线性对照分。CLI 不能凭一个数证明其来源。
5. 每项恰好给一个等级。没有证据的好或中降为差。否决项失败优先于保护项退化，两者都阻止验收。平分或下降也记账并回退。`keep` 仍需 master 复跑门禁、核对独立评审证据。CLI 只检查是否有文本，不判断引文真假。
