"""Count static Markdown inputs, not model calls or billed tokens."""
import argparse
from pathlib import Path

import tiktoken


def measure(root, encoding):
    def count(path, section=False):
        text = (root / path).read_text(encoding="utf-8")
        if section:
            text, marker, _ = text.partition("## Mode 3:")
            if not marker:
                raise ValueError(f"Missing blind-review boundary in {path}")
        return len(encoding.encode_ordinary(text))

    names = ("compete", "execution", "learn", "looper", "optimization")
    rows = {name: count(f"{name}-cron-builder/SKILL.md") for name in names}
    rows["five entries"] = sum(rows.values())
    shared = count("core/core.md") + count("looper-cron-builder/loop.md")
    rows["entries + shared once"] = rows["five entries"] + shared
    rows["five cold starts"] = rows["five entries"] + len(names) * shared
    start = rows["optimization"] + shared
    refs = Path("optimization-cron-builder/references")
    combined = refs / "open-and-blind-mode.md"
    rows["open"] = start + count(combined, section=True)
    rows["blind-review"] = start + count(combined)
    rows["ngp-boost"] = rows["open"] + count(refs / "ngp-boost-mode.md")
    for mode in ("measured", "design", "rubric"):
        rows[mode] = start + count(refs / f"{mode}-mode.md")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    tokenizer = tiktoken.get_encoding("o200k_base")
    base = measure(args.baseline, tokenizer)
    candidate = measure(args.candidate, tokenizer)
    print("input\tbase\tcandidate\treduction")
    for name, before in base.items():
        after = candidate[name]
        print(f"{name}\t{before}\t{after}\t{1 - after / before:.1%}")
