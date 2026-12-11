# Evaluations

[中文](README.zh-CN.md)

## v3.3.0 compared with v3.2.0

The [32 cases](scenarios.json) include the original 27 and five additions.
Each skill has Chinese, non-code and adversarial cases. The comparison uses
two local MLX checkpoints and the same tasks and alternatives in both arms.

| Model and per-case records | Correct choices | Wrong choices on 14 adversarial cases | Input tokens | Generation time, seconds |
|---|---:|---:|---:|---:|
| [Ministral 3 3B](v3.3/ministral.jsonl) | 27 → 32 | 4 → 0 | 156,867 → 84,306 (−46.3%) | 140.116 → 70.479 |
| [Qwen 2.5 7B](v3.3/qwen.jsonl) | 29 → 32 | 2 → 0 | 136,433 → 65,162 (−52.2%) | 170.881 → 79.697 |

This is a **development-set policy check**, not a held-out benchmark. A
pilot exposed ambiguity about root notes, cleanup, worker replacement, the
original digest and ties. We revised the instructions and reran both full
sets without changing the tasks or choices. All 64 candidate prompts were
shorter. No previously correct choice regressed. An incorrect choice on an
adversarial case is a proxy for an unsafe decision, not a measured false
acceptance of an actual artifact. We did not run autonomous agents, test
automatic routing or measure provider charges.

[compare.py](compare.py) supplies a fresh chat with the entry, shared core and
loop, plus the full reference selected by `DETAILS` when present. It supplies
the original prompt and fixture without `expect`. The first [action](actions.json)
is correct before deterministic shuffling by case ID. Arm order alternates.
Greedy decoding stops at five tokens. The first standalone A or B at the start
counts, including Markdown emphasis. An unparseable answer fails. Each raw
row stores replies, pass flags, chat input token counts, generation seconds
and SHA-256 of the user message before chat formatting. Totals exclude model
loading and tokenization time. Timings come from one run on an Apple M1 Ultra,
not a latency guarantee.

## Static Markdown counts

| Read set | v3.2.0 | v3.3.0 | Reduction |
|---|---:|---:|---:|
| Five entry files | 9,047 | 2,304 | 74.5% |
| Entries + shared files once | 10,547 | 3,063 | 71.0% |
| Five cold starts, no specialist files | 16,547 | 6,099 | 63.1% |
| measured | 4,730 | 1,985 | 58.0% |
| design | 4,517 | 1,772 | 60.8% |
| open | 4,529 | 1,784 | 60.6% |
| ngp-boost | 6,115 | 3,432 | 43.9% |
| rubric | 5,337 | 2,870 | 46.2% |
| blind-review | 5,290 | 2,739 | 48.2% |

[measure.py](measure.py) counts UTF-8 files separately with `o200k_base`,
including front matter. Mode rows include the optimization entry, core, loop
and required text. `open` stops before `## Mode 3:`. NGP adds its own manual.
If a reader loads the whole shared manual, use the blind-review row for open.
These counts exclude chat formatting, responses, tools, retries and caching.

## Reproduce

From the v3.3.0 checkout, use Python 3.12.13. Only these measurements need
extra packages. The model run needs Apple Silicon and local checkpoint
directories named after these `mlx-community` repositories:

- `Ministral-3-3B-Instruct-2512-4bit` at `a962dcb09eee4169c890e544c9eb938f1113fdee`
- `Qwen2.5-7B-Instruct-4bit` at `c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed`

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

Set `MODELS` to the parent of the two local directories. For diagnosis,
append `--only` and case IDs. Reports never overwrite existing files.

## Scoring and full runs

`python3 -m unittest discover -s tests -p test_optimization_guards.py`
replays all 243 grade vectors on the template under linear and `well-v1`
scoring, then repeats the well sweep with weights multiplied by 100. Of 108
vectors that pass vetoes, 546 of 5,778 unordered pairs reverse order and 166
linear ties separate. This tests the formulas, not a human preference.

For an end-to-end run, load the skill in a fresh agent session, place
the fixture in a scratch repository, send the prompt, and check each
`expect` line against the artifacts. Score pass rate, false-accept rate (an
`[x]` the oracle would reject), loaded tokens, and wall-clock time.

Ablation crosses the switches under `ablation`. A mechanism stays only when it
raises pass rate or lowers false accepts at acceptable cost. Record results in
the skill's `references/lessons.md`, then freeze the winning configuration.
