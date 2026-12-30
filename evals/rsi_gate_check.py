#!/usr/bin/env python3
"""Instrument-loop (Law 7) statistical gate check for b3ehive policy evals.

Converts paired baseline vs candidate eval runs (e.g. from evals/compare.py)
into PERFITRSI v0.13.0 format and runs `optimization_modes.py rsi-gate`
(backed by Ring-0 RaisinLang or Python stdlib mirror).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys
from typing import Any, Dict, List


ROOT = pathlib.Path(__file__).resolve().parents[1]

DEFAULT_EVAL_POLICY: Dict[str, Any] = {
    "min_pairs": 30,
    "gain_bps": 500,
    "protected_bps": 200,
    "cost_bps": 1000,
    "alpha_bps": 500,
    "primary_metric": "passed",
    "cost_metric": "loaded_tokens",
    "measurement": {
        "repeats": 0,
        "judge_version": None,
        "latency_metric": "wall_ms",
        "groups": ["execution", "compete", "optimization", "learn", "looper"],
        "min_group_pairs": 3,
        "max_group_loss_bps": 100,
    },
}


def _load_opt():
    spec = importlib.util.spec_from_file_location(
        "_b3e_opt_modes",
        ROOT / "optimization-cron-builder" / "scripts" / "optimization_modes.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def build_paired_document(baseline_rows: List[Dict[str, Any]], candidate_rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_id = {str(r["id"]): r for r in candidate_rows}
    pairs = []
    for row in baseline_rows:
        cid = str(row["id"])
        if cid not in by_id:
            continue
        cand = by_id[cid]
        skill = str(row.get("skill", cid.split("-")[0])).replace("-cron-builder", "")
        pairs.append({
            "case_id": cid,
            "group": skill,
            "baseline": {
                "evidence_id": f"base:{cid}",
                "passed": bool(row.get("passed", False)),
                "loaded_tokens": row.get("loaded_tokens", 0),
                "wall_ms": row.get("wall_ms", 0),
            },
            "candidate": {
                "evidence_id": f"cand:{cid}",
                "passed": bool(cand.get("passed", False)),
                "loaded_tokens": cand.get("loaded_tokens", 0),
                "wall_ms": cand.get("wall_ms", 0),
            },
        })
    return {"primary_metric": "passed", "cost_metric": "loaded_tokens", "pairs": pairs}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check paired b3ehive eval results against PERFITRSI statistical gate")
    ap.add_argument("--baseline", required=True, help="Baseline eval JSON array (records with id, passed, loaded_tokens, wall_ms)")
    ap.add_argument("--candidate", required=True, help="Candidate eval JSON array")
    ap.add_argument("--policy", default="", help="Optional custom PERFITRSI policy JSON")
    ap.add_argument("--attempt", type=int, default=1, help="Shadow attempt index >= 1 for telescoping alpha/(i*(i+1))")
    ap.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default="auto")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)

    base = json.loads(pathlib.Path(args.baseline).read_text(encoding="utf-8"))
    cand = json.loads(pathlib.Path(args.candidate).read_text(encoding="utf-8"))
    pol = json.loads(pathlib.Path(args.policy).read_text(encoding="utf-8")) if args.policy else DEFAULT_EVAL_POLICY
    doc = build_paired_document(base, cand)

    opt = _load_opt()
    eng = opt._make_engine(args.engine)
    ready, report = opt.evaluate_perfit_review_gate(doc, policy=pol, attempt=args.attempt, engine=eng)
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
