# 规范 Harbor 记录与 DAG 任务空洞重构

[English](harbor.md)

`b3ehive v3.5.0` 新增可选、默认开启的 **规范 Harbor（`Harbor 1.0` + `ATIF v2`）**
记录引擎（`bin/b3ehive harbor`、`scripts/harbor_recorder.py`），用于在任务执行全流程
留存不可变原始蓝图、全量原始会话、逐条目执行绑定、DAG 空洞补全后的规范 Harbor 胶囊，
以及冷存归档。

## 1. 五条铁律（`0..4`）

| 规则 | 契约要求 | 机械门禁 |
|---|---|---|
| **0. 可开关、默认开、每任务必问** | `B3_HARBOR=on\|off`（默认 `on`）。每个独立任务开工前，必须询问用户 Harbor 冷存位置：`local`（本机独立目录）、`cf`（Cloudflare R2）、`ssh`（其他 SSH 主机）或 `off`（本次关闭）。 | 非交互模式下若未传 `--storage`，`b3ehive harbor init` 失败关闭（退出码 `3`）并输出结构化询问单。 |
| **1. Harbor 为独立目录** | 存放于独立的 `<harbor_root>/` 目录，绝不污染目标仓库源码或 worker 工作区。 | 拒绝直接在 `.git` 根目录或 `src/`、`lib/`、`tests/` 源码目录内初始化。 |
| **2. 原始蓝图 + 全量 raw sessions** | 冻结不可变的原始蓝图（`blueprint/original_blueprint.md`、`dag.json`、`raw_prompt.md`、`specs/`），并逐字追加所有 agent 与 subagent 的全量原始会话（`rawsessions/`）。 | `rawsessions/` 只追加禁覆写（重复 `session_id` 直接拒收）；`validate` 逐一校验原始蓝图与每份 `raw_transcript.jsonl` 的 SHA-256。 |
| **3. Agents / Subagents 执行具体条目** | 将父 agent 会话、subagent 会话（`parent_session_id`）、工作区快照、解产物、oracle 收据与跨分支灵感表 `inspiration_links.json` 绑定至 `items/<item_id>/`。 | `record-item` 落盘 `execution.json`、`inspiration_links.json` 与带摘要的 `receipts/`。 |
| **4. 整理 Harbor 与 DAG 空洞重构** | 输出标准防剧透 Harbor 胶囊（`capsules/<item_id>/`），并针对执行中产生的 DAG 任务空洞（如 `b3e-math` 跨分支/跨榜引理灵感、跳过的前置节点、孤儿会话）进行补全与重构。 | `audit-holes` 识别全部 5 类空洞；`materialize` 生成 `dag_augmented.json`、注入只读 `/app/context/`、拼接 `ATIF-v2` 因果轨迹、执行防剧透校验并封口 `SHA256SUMS`。 |

## 2. 独立目录结构

```text
<harbor_root>/
├── harbor_manifest.json          # 冷存目标（local|cf|ssh）、开关状态与 SHA-256 锚点
├── blueprint/
│   ├── original_blueprint.md     # 原始蓝图（逐字节不可变）
│   ├── dag.json                  # 原始解析 DAG
│   ├── dag_augmented.json        # 补全后的 DAG（含 inspiration_graft / synthetic_bridge 边）
│   ├── raw_prompt.md             # 原始任务提示词
│   └── specs/                    # 冻结规范、rubric 与栈清单
├── rawsessions/
│   ├── index.jsonl               # 只追加 SHA-256 会话索引
│   └── <session_id>/
│       ├── meta.json             # 角色、父会话 ID、绑定 item_id、模型
│       ├── raw_transcript.jsonl  # 全量原始日志（逐字节不可变）
│       └── atif_v2.json          # 标准化 ATIF v2 轨迹视图
├── items/<item_id>/
│   ├── execution.json            # agent/subagent 会话、工作区基线、oracle 与 reward
│   ├── inspiration_links.json    # 跨分支/外部引理灵感记录
│   └── receipts/                 # 带校验和的 oracle 收据
├── capsules/<item_id>/
│   ├── task.toml                 # Harbor 1.0 配置 + hole_reconstructed 标记
│   ├── instruction.md            # 无剧透题面 + 重构的 /app/context/ 只读前置引用
│   ├── environment/              # Dockerfile + env_manifest.json + 可选 context/（严禁含 tests/ 或 solution/）
│   ├── workspace/                # 条目起始干净工作区
│   ├── solution/solve.sh         # 隔离的参考解脚本
│   ├── tests/test.sh             # 向 ${HARBOR_REWARD_FILE:-/logs/verifier/reward.txt} 写 1/0
│   ├── trajectories/
│   │   ├── trajectory.json       # 重构后的因果连续 ATIF v2 轨迹
│   │   └── hole_reconstruction.json
│   └── result.json
├── dag_holes_report.json
├── instances.jsonl
├── metadata.jsonl
└── SHA256SUMS
```

## 3. DAG 任务空洞检测与 Harbor 重构（以 `b3e-math` 为例）

在 `b3e-math` 等复杂多分支战役中，证明 `MATH-002` 的 agent 往往借用了另一条未声明依赖的分支
`MATH-001` 或 `lemma_bank/` 的引理灵感。若直接按原始 DAG 打包，`MATH-002` 的独立沙盒便存在
**因果空洞**，无法自洽复现。

`b3ehive harbor audit-holes` 自动检出 5 类任务空洞：

1. `cross_branch_inspiration`：当前 item 借用了其 `depends_on` 传递闭包之外的分支/外部灵感。
2. `missing_item_session`：DAG 节点没有绑定任何 agent/subagent 执行会话。
3. `unmet_dependency_capsule`：声明的前置祖先没有对应执行记录或胶囊。
4. `orphan_session`：存在未归属到任何蓝图条目的原始会话。
5. `missing_replay_surface`：缺少独立的 `solution/` 或 `tests/` oracle。

`b3ehive harbor materialize` 在**严格保持 `original_blueprint.md` 与 `rawsessions/` 不可变**的前提下完成重构：

- 在 `blueprint/dag_augmented.json` 中补全带类型的 `inspiration_graft` / `synthetic_bridge` 依赖边。
- 将只读前置引理签名或上下文置入 `capsules/<id>/environment/context/`（映射到 `/app/context/`），严禁将 `solution/` 或 `tests/` 渗入 `environment/`。
- 在 `trajectories/trajectory.json` 中把上游灵感步骤（附原始 `source_session_id` 与 SHA-256 锚点）与当前 item 执行轨迹拼接为连续的 `ATIF-v2` 轨迹，并落盘 `hole_reconstruction.json`。

## 4. 后训练规范落地要求（Harbor 1.0 RL 与 ATIF SFT）

为确保归档的 Harbor 胶囊可直接对接 `laude-institute/harbor`、SkyRL、NeMo Gym 等容器化 RL 评测/训练框架及 SFT 管线：

- **标准分段 `task.toml`（Harbor 1.0）**：每个胶囊强制输出 `version = "1.0"` 与 `[metadata]`、`[agent]`、`[environment]`、`[verifier]` 四大配置段（由 `validate` 机械门禁强制检查）。
- **逐题独立且可构建/可验证**：多题或榜单战役须按单题粒度落胶囊，传入真实 `--workspace-dir`、`--dockerfile-file`、`--solution-file`、`--test-script`（在 `/app/workspace` 内实跑编译器/测试套件，严禁依赖宿主机路径或仅检查宿主机 receipt）。对后训练数据集须通过 `bin/b3ehive harbor validate --harbor-dir <DIR> --strict-posttrain`，自动拦截 `README.txt` 占位工作区与 `echo`/`true` 桩脚本。
- **无损 ATIF 轨迹规范化**：`record-session` 保持 `raw_transcript.jsonl` 逐字节不可变，同时自动兼容 Antigravity（`created_at`、`thinking`、`MODEL`、`type: GENERIC` 工具返回、字符串化参数、顶层 token 统计）、Codex rollout JSONL（`response_item` / `function_call` / `function_call_output` / `reasoning`）及 OpenAI JSONL，无损映射为标准 ATIF（`source ∈ {system,user,agent}`、`reasoning_content`、结构化 `tool_calls`、配对 `observation.results` 及 `prompt`/`completion`/`cached` token 汇总）。
- **一键 SFT 导出**：支持 `bin/b3ehive harbor export-sft --harbor-dir <DIR> --out sft.jsonl --exclude-task-kind formalization_bug_disproof --mask-path-prefix /Users/...`，导出带路径脱敏与任务类型过滤的 OpenAI Chat/Tool-Call 训练语料（注意评测集防污染红线）。

## 5. 冷存导出（`local` / `cf` / `ssh`）

```bash
# 本机独立目录冷存
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage local --dest /Volumes/archive/harbor

# Cloudflare R2 冷存（自动适配 wrangler / rclone / aws s3 --endpoint-url）
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage cf --dest r2://b3ehive-harbor/campaigns

# 其他 SSH 位置冷存（rsync --checksum + 远端 SHA256SUMS 校验）
bin/b3ehive harbor archive --harbor-dir ./harbor/run1 --storage ssh --dest ops@archive.example:/srv/harbor
```

附加 `--dry-run` 可预览完整冷存命令而不实际传输。
