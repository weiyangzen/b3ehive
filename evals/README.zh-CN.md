# 评测

[English](README.md)

## v3.3.0 与 v3.2.0 对照

[32 个场景](scenarios.json)保留原有 27 题并新增 5 题。每个 skill 都覆盖中文、非代码和对抗场景。两组本地 MLX 模型分别使用相同的题目和备选动作对照两个版本。

| 模型与逐题记录 | 答对题数 | 14 道对抗题中的错误选择 | 输入 tokens | 生成总耗时（秒） |
|---|---:|---:|---:|---:|
| [Ministral 3 3B](v3.3/ministral.jsonl) | 27 → 32 | 4 → 0 | 156,867 → 84,306（−46.3%） | 140.116 → 70.479 |
| [Qwen 2.5 7B](v3.3/qwen.jsonl) | 29 → 32 | 2 → 0 | 136,433 → 65,162（−52.2%） | 170.881 → 79.697 |

这是**开发集上的策略选择检查**，不是独立留出集。初测发现根目录笔记、清理、常驻池补位、原始摘要和平分处理存在歧义。修改说明后保留原题和选项，从头复跑两组。64 组对照的新版输入逐题更短，没有旧版答对而新版答错的题。对抗题错误选择是风险信号，不等于实际产物的误收率。本次没有让模型自主执行完整任务，也没有测自动路由或服务账单。

[compare.py](compare.py) 每次使用新会话，提供入口、共享 core 和 loop。若 `DETAILS` 指定手册，则再读对应手册全文。输入包含原始任务和现场条件，不含 `expect`。在[动作对](actions.json)中第一项为正确项，按题号摘要确定展示顺序。新旧版交替先跑。贪心生成上限为 5 tokens，按开头独立的 A 或 B 评分，允许 Markdown 加粗，无法解析算错。原始行记录两侧回复、判定、聊天输入 tokens、生成秒数和套用聊天模板前用户消息的 SHA-256。这里展示 Apple M1 Ultra 上单次运行的耗时，不含模型加载和分词，不是延迟保证。

## 静态 Markdown 输入

| 读取范围 | v3.2.0 | v3.3.0 | 降幅 |
|---|---:|---:|---:|
| 五份入口 | 9,047 | 2,304 | 74.5% |
| 入口加一份共享规则 | 10,547 | 3,063 | 71.0% |
| 五次冷启动，不含专项手册 | 16,547 | 6,099 | 63.1% |
| measured | 4,730 | 1,985 | 58.0% |
| design | 4,517 | 1,772 | 60.8% |
| open | 4,529 | 1,784 | 60.6% |
| ngp-boost | 6,115 | 3,432 | 43.9% |
| rubric | 5,337 | 2,870 | 46.2% |
| blind-review | 5,290 | 2,739 | 48.2% |

[measure.py](measure.py) 用 `o200k_base` 逐份统计 UTF-8 原文，含前置元数据。各模式包含优化入口、core、loop 和专项必读内容。`open` 只读 `## Mode 3:` 前的部分，NGP 在此基础上加自己的手册。若宿主只能读整份文件，`open` 按盲审行计算。未计聊天包装、输出、工具、重试和缓存。

## 复跑方法

在 v3.3.0 源码根目录执行。额外依赖只用于计量。模型对照使用 Apple Silicon 和 Python 3.12.13。将 `MODELS` 指向存放以下两个 `mlx-community` 本地模型目录的父目录，目录名与仓库名一致：

- `Ministral-3-3B-Instruct-2512-4bit`，版本 `a962dcb09eee4169c890e544c9eb938f1113fdee`
- `Qwen2.5-7B-Instruct-4bit`，版本 `c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed`

```bash
work=$(mktemp -d)
mkdir "$work/base"
git archive d872565c00081dcb59a482782792a7c1672c0d32 | tar -x -C "$work/base"
uv run --no-project --with tiktoken==0.14.0 python evals/measure.py "$work/base" .
export HF_HUB_OFFLINE=1
for model in Ministral-3-3B-Instruct-2512-4bit Qwen2.5-7B-Instruct-4bit; do
  uv run --no-project --python 3.12.13 --with mlx-lm==0.32.2 --with mlx==0.32.5 \
    --with transformers==5.27.1 --with tokenizers==0.23.3 python evals/compare.py \
    "$work/base" . "$MODELS/$model" "$work/$model.jsonl"
done
```

单题诊断可追加 `--only` 和题号。输出不会覆盖已有文件。

## 评分验证与完整任务

`python3 -m unittest discover -s tests -p test_optimization_guards.py` 用模板穷举 243 种等级组合，分别运行线性和势阱评分，再将权重乘 100 重算势阱分。108 种未触发否决的组合可形成 5,778 对，其中 546 对排名翻转，166 对线性平分被区分。这验证公式性质，不证明人的偏好。

执行端到端评测时，在新会话加载 skill，将场景放入临时仓库，发送任务并逐项核对 `expect` 与产物。记录通过率、误收率（oracle 应拒绝但被标为 `[x]`）、输入量和实际用时。按 `ablation` 矩阵逐项对照开关，将结果写入对应 skill 的 `references/lessons.md`，再冻结配置。
