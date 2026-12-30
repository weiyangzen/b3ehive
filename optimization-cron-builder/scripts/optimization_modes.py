#!/usr/bin/env python3
"""Mechanical helpers for b3ehive v3.5.0 optimization & unified RSI modes.

Zero-dependency stdlib CLI (with optional Ring-0 RaisinLang native acceleration) backing:
- Mode 1.X (ngp-boost) & Mode 4 (rsi — unified Multi-Round Macro-NGP + PERFITRSI):
  bounded candidate zoo (size Z), switchable Macro-NGP 6-good / 3-bad / 1-weird
  (or Micro-NGP 3-good / 1-bad / 1-weird) probing planner, MAD-guarded Huberized
  robust advantage, PERFITRSI v0.13.0 exact review-gate with telescoping alpha-spending,
  Clopper-Pearson Bonferroni paired intervals, Hoeffding bounds, exact zero-loss
  (required, control) early-stopping screen, single-unblind holdout study registry,
  and Law-7 instrument-loop cadence.
- Mode 2 (rubric): Cartesian-product weighted rubric builder, sha256 validator,
  and linear or quadratic-well scoring with veto and ratchet ledger.
- Mode 3 (blind-review): deferred post-hoc blind-review sealer (fails closed
  until open_phase_complete=true) and independent verdict unsealer.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import os
import pathlib
import random
import secrets
import statistics
import subprocess
import sys
import time
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def _load_raisin_bridge():
    bridge_path = pathlib.Path(__file__).resolve().parent / "raisin_bridge.py"
    spec = importlib.util.spec_from_file_location("_b3e_raisin_bridge", bridge_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


_RB = _load_raisin_bridge()

DEFAULT_PERFIT_POLICY: Dict[str, Any] = {
    "min_pairs": 30,
    "gain_bps": 500,
    "protected_bps": 200,
    "cost_bps": 1000,
    "alpha_bps": 500,
    "primary_metric": "passed",
    "cost_metric": None,
    "protected_metrics": [],
    "measurement": {
        "repeats": 0,
        "judge_version": None,
        "latency_metric": None,
        "groups": [],
        "min_group_pairs": 6,
        "max_group_loss_bps": 100,
    },
}


GRADE_ALIASES = {
    "good": "good",
    "mid": "mid",
    "medium": "mid",
    "poor": "poor",
    "bad": "poor",
    "好": "good",
    "中": "mid",
    "差": "poor",
}

DEFAULT_GRADE_SCALE = {"good": 1.0, "mid": 0.5, "poor": 0.0}
RUBRIC_COLUMNS = [
    "round", "rubric_sha256", "weighted_score", "best_score_before", "delta",
    "good_count", "mid_count", "poor_count", "downgraded_missing_evidence",
    "veto_failed", "decision", "notes",
]


def _finite_number(value: Any) -> bool:
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False


def _text(value: Any) -> str:
    return value.strip() if isinstance(value, str) else ""


def _read_json(path: pathlib.Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: pathlib.Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _append_tsv(path: pathlib.Path, header: Sequence[str], row: Sequence[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.is_file() and path.stat().st_size > 0
    clean = [str(v).replace("\t", " ").replace("\n", " ").replace("\r", " ") for v in row]
    with path.open("a", encoding="utf-8") as fh:
        if not exists:
            fh.write("\t".join(header) + "\n")
        fh.write("\t".join(clean) + "\n")


def _canonical_sha256(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


# =============================================================================
# Mode 1.X (NGP-Boost) & Mode 4 (Unified Multi-Round Macro-NGP + PERFITRSI RSI)
# =============================================================================

MACRO_GOOD_DIRECTIVES = [
    "leader_exploit_3x_accelerate",
    "runnerup_orthogonal_exploit_3x",
    "soup_recombination_multi_winner",
    "contrastive_extrapolation_winners_minus_3bad",
    "precision_bottleneck_refinement",
    "robustness_and_anti_regression_hardening",
]

MICRO_GOOD_DIRECTIVES = [
    "leader_exploit_3x_accelerate",
    "runnerup_or_soup_recombination_3x",
    "contrastive_extrapolation_winners_minus_losers_3x",
]

MACRO_BAD_DIRECTIVES = [
    "inhibit_primary_negative_boundary_control",
    "overfit_and_group_regression_sentinel",
    "orthogonal_contrastive_repulsion_anchor",
]


def _parse_switch(value: Optional[str], default: bool) -> bool:
    if value is None or value == "":
        return default
    low = str(value).strip().lower()
    if low in ("on", "true", "1", "yes"):
        return True
    if low in ("off", "false", "0", "no"):
        return False
    raise ValueError(f"invalid switch value '{value}' (expected on|off)")


def _make_engine(engine_mode: Optional[str] = None):
    mode = engine_mode or os.environ.get("B3_RAISIN_ENGINE", "auto")
    return _RB.NgpRsiEngine(mode)


def _token_set(cand: Dict[str, Any]) -> set[str]:
    tokens = set()
    for field in ("mechanism", "lineage"):
        val = str(cand.get(field, "")).strip().lower()
        if val:
            tokens.update(t for t in val.replace("-", "_").replace("/", " ").split() if t)
    for tag in cand.get("tags", []) or []:
        t = str(tag).strip().lower()
        if t:
            tokens.add(t)
    return tokens or {str(cand.get("id", "")).lower()}


def _mechanism_distance(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    sa, sb = _token_set(a), _token_set(b)
    union = sa | sb
    if not union:
        return 0.0
    return 1.0 - (len(sa & sb) / len(union))


def _allocate_role_counts(
    budget: int,
    macro_mode: bool = False,
    engine: Optional[Any] = None,
) -> Tuple[int, int, int]:
    """Allocate Macro-NGP 6:3:1 or Micro-NGP 3:1:1 slot counts via Raisin/Python engine."""
    eng = engine or _make_engine()
    return eng.allocate_slots(budget, macro_mode=macro_mode)


def _resolve_profile(args: argparse.Namespace, default_macro: bool) -> Tuple[str, bool]:
    macro_flag = getattr(args, "macro_ngp", None)
    profile_arg = getattr(args, "profile", None)
    if macro_flag is not None:
        is_macro = _parse_switch(macro_flag, default_macro)
        return ("macro-6-3-1" if is_macro else "micro-3-1-1", is_macro)
    if profile_arg is not None:
        if profile_arg == "macro-6-3-1":
            return ("macro-6-3-1", True)
        if profile_arg == "micro-3-1-1":
            return ("micro-3-1-1", False)
        raise ValueError(f"unknown profile '{profile_arg}'")
    return ("macro-6-3-1" if default_macro else "micro-3-1-1", default_macro)


def _init_ngp_rsi_state(args: argparse.Namespace, default_macro: bool, default_rsi_gate: bool) -> int:
    if args.grace_rounds < 1:
        print("ERROR: --grace-rounds must be positive", file=sys.stderr)
        return 2
    if not all(math.isfinite(value) and value >= 0 for value in
               (args.subprime_tol, args.catastrophe_tol, args.good_accel, args.bad_inhibit)):
        print("ERROR: tolerances and multipliers must be finite and non-negative", file=sys.stderr)
        return 2
    if args.zoo_size < 2:
        print("ERROR: --zoo-size Z must be >= 2", file=sys.stderr)
        return 2
    min_zoo = args.min_zoo if args.min_zoo is not None else min(args.zoo_size, max(2, args.zoo_size // 2))
    if min_zoo < 1 or min_zoo > args.zoo_size:
        print("ERROR: --min-zoo must satisfy 1 <= min_zoo <= zoo_size", file=sys.stderr)
        return 2
    try:
        profile, is_macro = _resolve_profile(args, default_macro=default_macro)
        rsi_gate_on = _parse_switch(getattr(args, "rsi_gate", None), default_rsi_gate)
        early_stop_on = _parse_switch(getattr(args, "early_stop", None), default_rsi_gate)
        engine = _make_engine(getattr(args, "engine", None))
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    cadence = int(getattr(args, "instrument_cadence", 0) or 0)
    if cadence < 0:
        print("ERROR: --instrument-cadence must be >= 0", file=sys.stderr)
        return 2

    probe_ratio = {"good": 6, "bad": 3, "weird": 1} if is_macro else {"good": 3, "bad": 1, "weird": 1}
    default_probe_budget = 10 if is_macro else 5
    perfit_policy = {
        "min_pairs": int(getattr(args, "min_pairs", DEFAULT_PERFIT_POLICY["min_pairs"])),
        "gain_bps": int(getattr(args, "gain_bps", DEFAULT_PERFIT_POLICY["gain_bps"])),
        "protected_bps": int(getattr(args, "protected_bps", DEFAULT_PERFIT_POLICY["protected_bps"])),
        "cost_bps": int(getattr(args, "cost_bps", DEFAULT_PERFIT_POLICY["cost_bps"])),
        "alpha_bps": int(getattr(args, "alpha_bps", DEFAULT_PERFIT_POLICY["alpha_bps"])),
        "primary_metric": str(getattr(args, "primary_metric", DEFAULT_PERFIT_POLICY["primary_metric"])),
        "cost_metric": getattr(args, "cost_metric", None),
        "protected_metrics": list(getattr(args, "protected_metrics", None) or []),
        "measurement": dict(DEFAULT_PERFIT_POLICY["measurement"]),
    }

    state = {
        "schema": "b3ehive.ngp_rsi.v2" if (is_macro or rsi_gate_on or cadence > 0) else "b3ehive.ngp_zoo.v1",
        "config": {
            "profile": profile,
            "macro_ngp": is_macro,
            "macro_robust_advantage": is_macro,
            "default_probe_budget": default_probe_budget,
            "zoo_size": args.zoo_size,
            "min_zoo": min_zoo,
            "curr_zoo_budget": args.zoo_size,
            "probe_ratio": probe_ratio,
            "good_accel_mult": args.good_accel,
            "bad_inhibit_mult": args.bad_inhibit,
            "grace_rounds": args.grace_rounds,
            "subprime_tol": args.subprime_tol,
            "catastrophe_tol": args.catastrophe_tol,
            "rsi_gate": rsi_gate_on,
            "exact_early_stop": early_stop_on,
            "instrument_cadence": cadence,
            "engine_mode": engine.requested_mode,
            "perfit_policy": perfit_policy,
        },
        "anchor_sha": args.anchor_sha or "",
        "round": 0,
        "shadow_attempt": 0,
        "object_accepted_count": 0,
        "object_accepted_since_instrument": 0,
        "instrument_accepted_count": 0,
        "best_leader_id": None,
        "best_score": None,
        "master_accepted_leader_id": None,
        "master_accepted_score": None,
        "subprime_overtakes": 0,
        "pool": [],
        "inhibited_lineages": {},
        "repulsion_anchors": [],
        "last_contrastive_hint": {"push_toward": [], "push_away_from": []},
        "last_rsi_gate": None,
    }
    _write_json(pathlib.Path(args.out), state)
    print(json.dumps({
        "status": "initialized",
        "schema": state["schema"],
        "profile": profile,
        "macro_ngp": is_macro,
        "rsi_gate": rsi_gate_on,
        "exact_early_stop": early_stop_on,
        "instrument_cadence": cadence,
        "zoo_size": args.zoo_size,
        "engine": engine.info(),
        "out": args.out,
    }))
    return 0


def cmd_ngp_init(args: argparse.Namespace) -> int:
    return _init_ngp_rsi_state(args, default_macro=False, default_rsi_gate=False)


def cmd_rsi_init(args: argparse.Namespace) -> int:
    return _init_ngp_rsi_state(args, default_macro=True, default_rsi_gate=True)


def cmd_ngp_plan(args: argparse.Namespace) -> int:
    state = _read_json(pathlib.Path(args.state))
    cfg = state["config"]
    is_macro = bool(cfg.get("macro_ngp", False))
    if getattr(args, "macro_ngp", None) is not None:
        try:
            is_macro = _parse_switch(args.macro_ngp, is_macro)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    try:
        engine = _make_engine(getattr(args, "engine", None) or cfg.get("engine_mode"))
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    default_budget = 10 if is_macro else 5
    probe_budget = args.probe_budget if args.probe_budget is not None else int(cfg.get("default_probe_budget", default_budget))
    n_good, n_bad, n_weird = _allocate_role_counts(probe_budget, macro_mode=is_macro, engine=engine)

    pool = [candidate for candidate in state.get("pool", [])
            if candidate.get("lineage") not in state.get("inhibited_lineages", {})]
    good_parents = [c for c in pool if c.get("oracle_passed") is True]
    good_parents.sort(key=lambda c: float(c.get("score", float("-inf"))), reverse=True)
    weird_parents = [c for c in pool if c.get("role") == "weird" or c.get("grace_left", 0) > 0]
    inhibited = sorted(state.get("inhibited_lineages", {}).keys())
    repulsion_anchors = list(state.get("repulsion_anchors", []))

    good_directives = MACRO_GOOD_DIRECTIVES if is_macro else MICRO_GOOD_DIRECTIVES
    bad_directives = MACRO_BAD_DIRECTIVES if is_macro else ["suppress_and_record_negative_boundary_for_contrastive_repulsion"]

    slots: List[Dict[str, Any]] = []
    idx = 1
    for g in range(n_good):
        parent = good_parents[g % len(good_parents)]["id"] if good_parents else "anchor"
        slots.append({
            "slot_id": f"r{args.round}_slot_{idx}",
            "role": "good",
            "policy": "accelerate_3x",
            "step_mult": cfg["good_accel_mult"],
            "parent_id": parent,
            "directive": good_directives[g % len(good_directives)],
        })
        idx += 1

    for b in range(n_bad):
        slots.append({
            "slot_id": f"r{args.round}_slot_{idx}",
            "role": "bad",
            "policy": "inhibit_negative_control",
            "step_mult": cfg["bad_inhibit_mult"],
            "parent_id": "anchor",
            "directive": bad_directives[b % len(bad_directives)],
            "do_not_retry_without_new_evidence": inhibited,
        })
        idx += 1

    for w in range(n_weird):
        parent = weird_parents[w % len(weird_parents)]["id"] if weird_parents else "anchor"
        slots.append({
            "slot_id": f"r{args.round}_slot_{idx}",
            "role": "weird",
            "policy": "non_greedy_trial",
            "step_mult": 1.0,
            "grace_rounds": cfg["grace_rounds"],
            "parent_id": parent,
            "directive": "high_mechanism_distance_subprime_exploration_with_grace",
        })
        idx += 1

    cadence = int(cfg.get("instrument_cadence", 0) or 0)
    since_inst = int(state.get("object_accepted_since_instrument", 0) or 0)
    loop_track = "instrument" if (cadence > 0 and since_inst >= cadence) else "object"

    rsi_gate_on = bool(cfg.get("rsi_gate", False))
    next_attempt = int(state.get("shadow_attempt", 0)) + 1
    alpha_bps = int((cfg.get("perfit_policy") or DEFAULT_PERFIT_POLICY).get("alpha_bps", 500))
    alpha_allocated = engine.alpha_spend(alpha_bps, next_attempt) if rsi_gate_on else None

    plan = {
        "schema": "b3ehive.ngp_plan.v2" if (is_macro or rsi_gate_on) else "b3ehive.ngp_plan.v1",
        "round": args.round,
        "profile": "macro-6-3-1" if is_macro else "micro-3-1-1",
        "loop_track": loop_track,
        "zoo_size_cap": cfg["zoo_size"],
        "counts": {"good": n_good, "bad": n_bad, "weird": n_weird},
        "rsi_gate": {
            "enabled": rsi_gate_on,
            "exact_early_stop": bool(cfg.get("exact_early_stop", False)),
            "next_shadow_attempt": next_attempt if rsi_gate_on else None,
            "alpha_allocated": alpha_allocated,
        },
        "engine": engine.info(),
        "contrastive_hint": state.get("last_contrastive_hint", {"push_toward": [], "push_away_from": []}),
        "repulsion_anchors": repulsion_anchors,
        "inhibited_lineages": inhibited,
        "slots": slots,
    }
    if args.out:
        _write_json(pathlib.Path(args.out), plan)
    print(json.dumps(plan, indent=2, ensure_ascii=False))
    return 0


def _merge_perfit_policy(base: Optional[Dict[str, Any]], override: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    pol = json.loads(json.dumps(DEFAULT_PERFIT_POLICY))
    for src in (base, override):
        if not isinstance(src, dict):
            continue
        for k, v in src.items():
            if k == "measurement" and isinstance(v, dict):
                pol["measurement"].update(v)
            elif v is not None:
                pol[k] = v
    return pol


def evaluate_perfit_review_gate(
    doc: Dict[str, Any],
    policy: Optional[Dict[str, Any]] = None,
    attempt: Optional[int] = None,
    engine: Optional[Any] = None,
) -> Tuple[bool, Dict[str, Any]]:
    """Evaluate a PERFITRSI v0.13.0 statistical admission gate via Ring-0 Raisin/Python kernel."""
    eng = engine or _make_engine()
    pol = _merge_perfit_policy(policy, None)
    if attempt is not None and (type(attempt) is not int or attempt < 1):
        raise ValueError("attempt must be a positive integer")

    pairs = doc.get("pairs")
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("pairs: expected non-empty array")

    meas = pol["measurement"]
    repeats = int(meas.get("repeats", 0) or 0)
    if repeats < 0 or repeats > 128:
        raise ValueError("measurement.repeats must be in [0, 128]")
    judge_version = meas.get("judge_version")
    if repeats > 1 and not judge_version:
        raise ValueError("measurement.judge_version is required when repeats > 1")

    primary = str(doc.get("primary_metric") or pol.get("primary_metric") or "passed")
    cost_metric = doc.get("cost_metric") if "cost_metric" in doc else pol.get("cost_metric")
    protected_metrics = list(doc.get("protected_metrics") or pol.get("protected_metrics") or [])
    groups_cfg = list(meas.get("groups") or [])
    min_group_pairs = int(meas.get("min_group_pairs", 6) or 0)
    max_group_loss_bps = int(meas.get("max_group_loss_bps", 100) or 0)
    latency_metric = meas.get("latency_metric")

    def _extract_score(rec: Dict[str, Any]) -> Optional[float]:
        if judge_version and rec.get("judge_version") != judge_version:
            raise ValueError(f"judge_version mismatch: expected {judge_version}, got {rec.get('judge_version')}")
        raw = rec.get(primary)
        if raw is None:
            return None
        if repeats == 0:
            if not isinstance(raw, bool):
                raise ValueError(f"expected boolean primary metric '{primary}'")
            return 1.0 if raw else 0.0
        vals = [raw] if repeats == 1 else raw
        if not isinstance(vals, list) or len(vals) != repeats:
            raise ValueError(f"expected {repeats} judge repeats for '{primary}'")
        nums: List[float] = []
        for item in vals:
            if item is None:
                return None
            if not _finite_number(item) or not (0.0 <= float(item) <= 1.0):
                raise ValueError("graded score must be a finite number in [0, 1]")
            nums.append(float(item))
        return math.fsum(nums) / len(nums)

    wins = 0
    losses = 0
    ties = 0
    deltas: List[float] = []
    case_audit: List[Dict[str, Any]] = []
    group_stats: Dict[str, List[float]] = {g: [] for g in groups_cfg}
    lat_base: List[float] = []
    lat_cand: List[float] = []
    cost_base = 0.0
    cost_cand = 0.0
    cost_pairs = 0
    prot_deltas: Dict[str, List[float]] = {m: [] for m in protected_metrics}
    vetoes: List[str] = []
    missing_fields: List[str] = []

    for idx, pair in enumerate(pairs):
        if not isinstance(pair, dict) or not isinstance(pair.get("baseline"), dict) or not isinstance(pair.get("candidate"), dict):
            raise ValueError(f"pairs[{idx}] must contain baseline and candidate objects")
        base = pair["baseline"]
        cand = pair["candidate"]
        case_id = str(pair.get("case_id", f"case_{idx:04d}"))

        a = _extract_score(base)
        b = _extract_score(cand)

        if repeats == 0:
            before = None if a is None else (a > 0.5)
            after = None if b is None else (b > 0.5)
            if before is False and after is True:
                outcome = "fix"
                wins += 1
                deltas.append(1.0)
            elif before is True and after is False:
                outcome = "regression"
                losses += 1
                deltas.append(-1.0)
            elif before is True and after is True:
                outcome = "both_passed"
                ties += 1
                deltas.append(0.0)
            elif before is False and after is False:
                outcome = "both_failed"
                ties += 1
                deltas.append(0.0)
            else:
                outcome = "unscored"
            case_audit.append({
                "case_id": case_id,
                "snapshot_id": pair.get("snapshot_id"),
                "baseline_evidence_id": base.get("evidence_id"),
                "candidate_evidence_id": cand.get("evidence_id"),
                "baseline_primary": before,
                "candidate_primary": after,
                "outcome": outcome,
            })
        else:
            if a is not None and b is not None:
                d = b - a
                deltas.append(d)
                if d > 1e-15:
                    outcome = "fix"
                    wins += 1
                elif d < -1e-15:
                    outcome = "regression"
                    losses += 1
                else:
                    outcome = "tied"
                    ties += 1
            else:
                outcome = "unscored"
            case_audit.append({
                "case_id": case_id,
                "snapshot_id": pair.get("snapshot_id"),
                "baseline_evidence_id": base.get("evidence_id"),
                "candidate_evidence_id": cand.get("evidence_id"),
                "baseline_primary": a,
                "candidate_primary": b,
                "outcome": outcome,
            })

        if groups_cfg:
            gname = _text(pair.get("group"))
            if gname not in group_stats:
                raise ValueError(f"undeclared group '{gname}' in pair {case_id}")
            if a is not None and b is not None:
                group_stats[gname].append(b - a)

        if latency_metric:
            la = base.get(latency_metric)
            lb = cand.get(latency_metric)
            if _finite_number(la) and _finite_number(lb) and float(la) >= 0 and float(lb) >= 0:
                lat_base.append(float(la))
                lat_cand.append(float(lb))
            else:
                missing_fields.append(f"{case_id}.{latency_metric}")

        if cost_metric:
            ca = base.get(cost_metric)
            cb = cand.get(cost_metric)
            if _finite_number(ca) and _finite_number(cb) and float(ca) >= 0 and float(cb) >= 0:
                cost_base += float(ca)
                cost_cand += float(cb)
                cost_pairs += 1
            else:
                missing_fields.append(f"{case_id}.{cost_metric}")

        for pm in protected_metrics:
            pa = base.get(pm)
            pb = cand.get(pm)
            if isinstance(pa, bool) and isinstance(pb, bool):
                prot_deltas[pm].append((1.0 if pb else 0.0) - (1.0 if pa else 0.0))
            elif _finite_number(pa) and _finite_number(pb):
                prot_deltas[pm].append(float(pb) - float(pa))

    # Group non-regression guard
    groups_report: Dict[str, Any] = {}
    for gname, gdeltas in group_stats.items():
        gn = len(gdeltas)
        enough = gn >= min_group_pairs
        if not enough:
            missing_fields.append(f"group {gname} needs {min_group_pairs} pairs (has {gn})")
        mean_d = (math.fsum(gdeltas) / gn) if gn else None
        breach = bool(enough and mean_d is not None and mean_d < -(float(max_group_loss_bps) / 10000.0))
        if breach:
            vetoes.append(f"primary score regressed in group {gname}")
        groups_report[gname] = {"pairs": gn, "mean_delta": mean_d, "breach": breach}

    # Latency p95/p99 guard
    latency_report: Dict[str, Any] = {}
    cost_bps = int(pol["cost_bps"])
    if latency_metric and lat_base and len(lat_base) == len(pairs) and len(lat_cand) == len(pairs):
        lat_base.sort()
        lat_cand.sort()
        for q in (95, 99):
            idx_q = max(0, ((len(lat_base) * q + 99) // 100) - 1)
            breach = lat_cand[idx_q] > lat_base[idx_q] * (1.0 + cost_bps / 10000.0)
            latency_report[f"p{q}"] = {
                "metric": latency_metric,
                "baseline": lat_base[idx_q],
                "candidate": lat_cand[idx_q],
                "breach": breach,
            }
            if breach:
                vetoes.append(f"{latency_metric} p{q} exceeded cost_bps={cost_bps} allowance")

    # Cost guard
    cost_report: Optional[Dict[str, Any]] = None
    if cost_metric and cost_pairs > 0:
        ratio_ok = cost_cand <= cost_base * (1.0 + cost_bps / 10000.0) if cost_base > 0 else cost_cand == 0.0
        cost_report = {
            "metric": cost_metric,
            "baseline_total": cost_base,
            "candidate_total": cost_cand,
            "breach": not ratio_ok,
        }
        if not ratio_ok:
            vetoes.append(f"{cost_metric} exceeded cost_bps={cost_bps} cap")

    # Protected metrics guard
    protected_report: Dict[str, Any] = {}
    prot_bps = int(pol["protected_bps"])
    for pm, pds in prot_deltas.items():
        if pds:
            mean_pd = math.fsum(pds) / len(pds)
            breach = mean_pd < -(float(prot_bps) / 10000.0)
            protected_report[pm] = {"pairs": len(pds), "mean_delta": mean_pd, "breach": breach}
            if breach:
                vetoes.append(f"protected metric '{pm}' regressed beyond protected_bps={prot_bps}")

    guards_ok = (len(vetoes) == 0 and len(missing_fields) == 0)
    total_pairs = len(pairs)
    comparable_pairs = len(deltas)
    mean_gain = (math.fsum(deltas) / comparable_pairs) if comparable_pairs > 0 else 0.0

    flags, metrics = eng.perfit_review_gate(
        wins=wins,
        losses=losses,
        comparable_pairs=comparable_pairs,
        min_pairs=int(pol["min_pairs"]),
        gain_bps=int(pol["gain_bps"]),
        alpha_bps=int(pol["alpha_bps"]),
        attempt=int(attempt or 0),
        graded=(repeats > 0),
        graded_mean_gain=mean_gain,
        guards_ok=guards_ok,
    )

    reasons: List[str] = []
    if flags & 1:
        reasons.append(f"comparable_pairs ({comparable_pairs}) < min_pairs ({pol['min_pairs']})")
    if flags & 2:
        reasons.append(f"absolute_gain ({metrics['absolute_gain']:.6f}) below required gain_bps ({pol['gain_bps']})")
    if flags & 4:
        reasons.append(
            f"Insufficient paired evidence at allocated one-sided alpha={metrics['alpha']:.6g} (p={metrics['p_value']:.6g})."
        )
    if flags & 8:
        reasons.extend(vetoes)
        for mf in missing_fields:
            reasons.append(f"missing required guard observation: {mf}")

    ready = (flags == 0)
    verdict = "recommend_review" if ready else ("insufficient_evidence" if flags == 4 else "blocked")
    missing_primary = total_pairs - comparable_pairs
    net = wins - losses

    admission: Dict[str, Any] = {
        "method": "one_sided_paired_hoeffding_fixed_n/v1" if repeats > 0 else "one_sided_paired_sign_fixed_n/v1",
        "policy": pol,
        "shadow_attempt": attempt,
        "alpha": metrics["alpha"],
        "p_value": metrics["p_value"],
        "significant": bool((flags & 4) == 0),
        "paired_ci_95": [metrics["ci_low"], metrics["ci_high"]],
        "paired_ci_method": "paired_hoeffding_fixed_n" if (repeats > 0 or comparable_pairs > 1_000_000) else "paired_discordance_clopper_pearson_bonferroni_fixed_n",
        "engine": eng.info(),
    }
    if repeats == 0:
        admission["missing_primary_net_bounds"] = [net - missing_primary, net + missing_primary]

    report = {
        "schema": "perfit-rsi-review-gate/v1",
        "status": "ready_for_human_review" if ready else "blocked",
        "case_audit": case_audit,
        "review": {
            "verdict": verdict,
            "decision": {"passed": ready, "reasons": reasons},
            "reasons": reasons,
            "admission": admission,
            "score_diagnostics": {
                "primary_metric": primary,
                "total_pairs": total_pairs,
                "comparable_pairs": comparable_pairs,
                "counts": {"improved": wins, "regressed": losses, "tied": ties},
                "absolute_gain": metrics["absolute_gain"],
            },
            "guards": {
                "groups": groups_report,
                "latency": latency_report,
                "cost": cost_report,
                "protected": protected_report,
                "vetoes": vetoes,
                "missing": missing_fields,
            },
        },
    }
    return ready, report


def cmd_rsi_gate(args: argparse.Namespace) -> int:
    try:
        doc = _read_json(pathlib.Path(args.input))
        policy = _read_json(pathlib.Path(args.policy)) if args.policy else None
        engine = _make_engine(getattr(args, "engine", None))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    state = None
    state_path = pathlib.Path(args.state) if args.state else None
    attempt = args.attempt
    if state_path is not None:
        state = _read_json(state_path)
        if policy is None:
            policy = state.get("config", {}).get("perfit_policy")
        if attempt is None:
            attempt = int(state.get("shadow_attempt", 0)) + 1

    try:
        ready, report = evaluate_perfit_review_gate(doc, policy=policy, attempt=attempt, engine=engine)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    # Optional cross-check with external Rust PERFITRSI binary when explicitly provided
    ext_bin = getattr(args, "perfitrsi_bin", "") or os.environ.get("B3_RSI_BIN", "")
    if ext_bin and pathlib.Path(ext_bin).is_file():
        cmd = [ext_bin, "review-gate", str(args.input)]
        if args.policy:
            cmd.extend(["--policy", str(args.policy)])
        if attempt is not None:
            cmd.extend(["--attempt", str(attempt)])
        proc = subprocess.run(cmd, capture_output=True, text=True)
        report["external_perfitrsi_crosscheck"] = {
            "bin": ext_bin,
            "exit_code": proc.returncode,
            "agrees_with_builtin": (proc.returncode == 0) == ready,
        }

    if state is not None and state_path is not None:
        state["shadow_attempt"] = int(attempt or 1)
        state["last_rsi_gate"] = {
            "status": report["status"],
            "attempt": attempt,
            "alpha": report["review"]["admission"]["alpha"],
            "p_value": report["review"]["admission"]["p_value"],
            "paired_ci_95": report["review"]["admission"]["paired_ci_95"],
        }
        _write_json(state_path, state)

    if args.out:
        _write_json(pathlib.Path(args.out), report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ready else 1


def cmd_rsi_screen(args: argparse.Namespace) -> int:
    """Exact zero-loss PERFITRSI (required, control) early-stopping batch screen."""
    try:
        panel_doc = _read_json(pathlib.Path(args.panel))
        engine = _make_engine(getattr(args, "engine", None))
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    context_id = str(panel_doc.get("context", "default"))
    parent_id = str(panel_doc.get("parent_id", "parent"))
    candidates = list(panel_doc.get("candidates", []))
    scores_map = panel_doc.get("scores", {})
    min_deltas = panel_doc.get("minimum_deltas", [1, 0])
    width = int(args.batch_width if args.batch_width is not None else panel_doc.get("batch_width", 16))
    order = str(args.order or panel_doc.get("order", "session_history"))
    if not candidates or parent_id not in scores_map or len(min_deltas) != 2:
        print("ERROR: panel must declare parent_id, non-empty candidates, scores, and minimum_deltas[2]", file=sys.stderr)
        return 2

    parent_req = scores_map[parent_id].get("required", [])
    parent_ctrl = scores_map[parent_id].get("control", [])
    n_req, n_ctrl = len(parent_req), len(parent_ctrl)
    if n_req == 0 or n_ctrl == 0:
        print("ERROR: required and control splits must be non-empty", file=sys.stderr)
        return 2

    budget = int(args.budget if args.budget is not None else panel_doc.get("budget", (len(candidates) + 1) * (n_req + n_ctrl)))

    # Optional persistent cross-round SessionHistory cache
    cache_path = pathlib.Path(args.session_cache) if args.session_cache else None
    cache: Dict[str, Any] = {
        "context": context_id,
        "sizes": [n_req, n_ctrl],
        "versions": {},
        "totals": {"required": {}, "control": {}},
    }
    if cache_path and cache_path.is_file():
        loaded = _read_json(cache_path)
        if loaded.get("context") == context_id and loaded.get("sizes") == [n_req, n_ctrl]:
            cache = loaded

    charged = 0
    visited = 0
    host_calls = 0

    def fetch_batch(version: str, split: str, indices: Sequence[int]) -> List[bool]:
        nonlocal charged, host_calls
        vmap = cache["versions"].setdefault(version, {"required": {}, "control": {}})
        smap = vmap[split]
        missing = [i for i in indices if str(i) not in smap]
        if missing:
            allowed = missing[: max(0, budget - charged)]
            if allowed:
                row = scores_map[version][split]
                vals = [bool(row[i]) for i in allowed]
                for idx_i, val in zip(allowed, vals):
                    smap[str(idx_i)] = val
                    tmap = cache["totals"][split]
                    f_cnt, obs_cnt = tmap.get(str(idx_i), [0, 0])
                    tmap[str(idx_i)] = [f_cnt + (0 if val else 1), obs_cnt + 1]
                charged += len(allowed)
                host_calls += 1
        return [smap[str(i)] for i in indices if str(i) in smap]

    def read_cell(version: str, split: str, i: int) -> Optional[bool]:
        nonlocal visited
        vmap = cache["versions"].setdefault(version, {"required": {}, "control": {}})
        if str(i) in vmap[split]:
            visited += 1
            return bool(vmap[split][str(i)])
        if charged >= budget:
            return None
        fetch_batch(version, split, [i])
        if str(i) not in vmap[split]:
            return None
        visited += 1
        return bool(vmap[split][str(i)])

    # Read parent splits lazily (cached across rounds!)
    parent_sums: Dict[str, Optional[int]] = {"required": None, "control": None}
    local_obs: Dict[str, List[List[int]]] = {}

    def ensure_parent(split: str, size: int) -> Optional[int]:
        if parent_sums[split] is not None:
            return parent_sums[split]
        psum = 0
        obs: List[List[int]] = []
        for start in range(0, size, max(1, width)):
            chunk = list(range(start, min(size, start + max(1, width))))
            fetch_batch(parent_id, split, chunk)
            for idx_i in chunk:
                v = read_cell(parent_id, split, idx_i)
                if v is None:
                    return None
                obs.append([0 if v else 1, 1])
                psum += 1 if v else 0
        parent_sums[split] = psum
        local_obs[split] = obs
        return psum

    def sort_indices(cid: str, split: str, size: int) -> List[int]:
        if order == "session_history":
            own = cache["versions"].get(cid, {}).get(split, {})
            counts = []
            for i in range(size):
                f_cnt, obs_cnt = cache["totals"][split].get(str(i), local_obs[split][i])
                if str(i) in own and obs_cnt > 1:
                    f_cnt -= (0 if own[str(i)] else 1)
                    obs_cnt -= 1
                counts.append((f_cnt, obs_cnt))
        else:
            counts = [(x[0], x[1]) for x in local_obs[split]]

        # Exact cross-multiplied comparison matching PERFITRSI search.rs (zero float rounding)
        from functools import cmp_to_key

        def cmp_idx(i: int, j: int) -> int:
            a, b = counts[i]
            c, d = counts[j]
            lhs = (1 + a) * (2 + d)
            rhs = (1 + c) * (2 + b)
            if lhs == rhs:
                return -1 if i < j else (1 if i > j else 0)
            diff = -1 if lhs < rhs else 1
            return -diff if split == "required" else diff

        return sorted(range(size), key=cmp_to_key(cmp_idx))

    terminal = "none_qualified"
    accepted: Optional[str] = None
    split_specs = [("required", n_req, int(min_deltas[0])), ("control", n_ctrl, int(min_deltas[1]))]

    for cid in candidates:
        cand_ok = True
        exhausted = False
        for split, size, delta in split_specs:
            if delta <= -size:
                continue
            if delta > size:
                cand_ok = False
                break
            psum = ensure_parent(split, size)
            if psum is None:
                exhausted = True
                break
            target = psum + delta
            if target <= 0:
                continue
            if target > size:
                cand_ok = False
                break

            ordered = sort_indices(cid, split, size)
            successes = 0
            remaining = size
            pos = 0
            while pos < size:
                status, batch_sz = engine.exact_early_stop(successes, remaining, target, width)
                if status == 1:
                    break
                if status == -1:
                    cand_ok = False
                    break
                batch_indices = ordered[pos : pos + batch_sz]
                fetch_batch(cid, split, batch_indices)
                for idx_i in batch_indices:
                    val = read_cell(cid, split, idx_i)
                    if val is None:
                        exhausted = True
                        break
                    if order != "parent":
                        local_obs[split][idx_i][0] += 0 if val else 1
                        local_obs[split][idx_i][1] += 1
                    successes += 1 if val else 0
                    remaining -= 1
                    st_now, _ = engine.exact_early_stop(successes, remaining, target, 1)
                    if st_now == 1:
                        pos = size
                        break
                    if st_now == -1:
                        cand_ok = False
                        pos = size
                        break
                if exhausted or not cand_ok or pos >= size:
                    break
                pos += len(batch_indices)

            if exhausted or not cand_ok:
                break

        if exhausted:
            terminal = "budget_exhausted"
            break
        if cand_ok:
            accepted = cid
            terminal = "qualified"
            break

    if cache_path is not None:
        _write_json(cache_path, cache)

    full_cells = (len(candidates) + 1) * (n_req + n_ctrl)
    savings_pct = round(100.0 * (1.0 - (charged / full_cells)), 2) if full_cells > 0 else 0.0

    report: Dict[str, Any] = {
        "schema": "b3ehive.rsi_screen.v1",
        "role": "finite_table_screen_only",
        "terminal": terminal,
        "candidate": accepted,
        "cells_read": charged,
        "cache_hits": max(0, visited - charged),
        "host_calls": host_calls,
        "full_table_cells": full_cells,
        "savings_pct": savings_pct,
        "order": order,
        "batch_width": width,
        "engine": engine.info(),
    }

    if args.verify_exact and terminal != "budget_exhausted":
        p_req = sum(1 for x in parent_req if x)
        p_ctrl = sum(1 for x in parent_ctrl if x)
        exact_winner = None
        for cid in candidates:
            c_req = sum(1 for x in scores_map[cid]["required"] if x)
            c_ctrl = sum(1 for x in scores_map[cid]["control"] if x)
            if (c_req - p_req) >= int(min_deltas[0]) and (c_ctrl - p_ctrl) >= int(min_deltas[1]):
                exact_winner = cid
                break
        report["exact_verified"] = (exact_winner == accepted)
        if not report["exact_verified"]:
            print(f"ERROR: exact early-stop mismatch: got {accepted}, expected {exact_winner}", file=sys.stderr)
            return 1

    if args.out:
        _write_json(pathlib.Path(args.out), report)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


def cmd_rsi_study_lock(args: argparse.Namespace) -> int:
    """Single-unblind confirmation holdout registry (prevents p-hacking holdout reuse)."""
    reg_path = pathlib.Path(args.registry)
    reg: Dict[str, Any] = _read_json(reg_path) if reg_path.is_file() else {
        "schema": "b3ehive.rsi_study_registry.v1",
        "studies": {},
        "unblinded_hashes": {},
    }

    if args.action == "status":
        print(json.dumps(reg, indent=2, ensure_ascii=False))
        return 0

    study_id = _text(args.study_id)
    if not study_id:
        print("ERROR: --study-id is required", file=sys.stderr)
        return 2

    if args.action == "register":
        if args.cases_file:
            raw = pathlib.Path(args.cases_file).read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
        elif args.cases_sha256:
            sha = _text(args.cases_sha256)
        else:
            print("ERROR: supply --cases-file or --cases-sha256", file=sys.stderr)
            return 2
        if sha in reg["unblinded_hashes"]:
            prev = reg["unblinded_hashes"][sha]
            print(
                f"ERROR: confirmation_cases_sha256 {sha} was already unblinded by study '{prev}'; "
                "refusing holdout reuse",
                file=sys.stderr,
            )
            return 1
        if study_id in reg["studies"]:
            print(f"ERROR: study_id '{study_id}' already registered", file=sys.stderr)
            return 1
        reg["studies"][study_id] = {
            "confirmation_cases_sha256": sha,
            "registered_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "unblinded": False,
            "unblinded_at_utc": None,
            "receipt_sha256": None,
        }
        _write_json(reg_path, reg)
        print(json.dumps({"status": "registered", "study_id": study_id, "confirmation_cases_sha256": sha}, indent=2))
        return 0

    if args.action == "unblind":
        entry = reg["studies"].get(study_id)
        if not entry:
            print(f"ERROR: unknown study_id '{study_id}'", file=sys.stderr)
            return 1
        sha = entry["confirmation_cases_sha256"]
        if entry["unblinded"] or sha in reg["unblinded_hashes"]:
            print(f"ERROR: study '{study_id}' (or its confirmation holdout {sha}) is already unblinded", file=sys.stderr)
            return 1
        entry["unblinded"] = True
        entry["unblinded_at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        entry["receipt_sha256"] = _text(args.receipt_sha256) or None
        reg["unblinded_hashes"][sha] = study_id
        _write_json(reg_path, reg)
        print(json.dumps({"status": "unblinded_once", "study_id": study_id, "confirmation_cases_sha256": sha}, indent=2))
        return 0

    print(f"ERROR: unknown action '{args.action}'", file=sys.stderr)
    return 2


def cmd_ngp_update(args: argparse.Namespace) -> int:
    state_path = pathlib.Path(args.state)
    state = _read_json(state_path)
    cfg = state["config"]
    is_macro = bool(cfg.get("macro_ngp", False))
    macro_robust = bool(cfg.get("macro_robust_advantage", is_macro))
    try:
        engine = _make_engine(getattr(args, "engine", None) or cfg.get("engine_mode"))
    except (ValueError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    payload = _read_json(pathlib.Path(args.results))
    raw_candidates = payload.get("candidates", []) if isinstance(payload, dict) else []
    if not isinstance(raw_candidates, list) or not raw_candidates:
        print("ERROR: round_results.json has no candidates", file=sys.stderr)
        return 2
    round_num = payload.get("round", state.get("round", 0) + 1)
    if type(round_num) is not int or round_num < 1:
        print("ERROR: round must be a positive integer", file=sys.stderr)
        return 2

    inhibited: Dict[str, Any] = state.setdefault("inhibited_lineages", {})
    prev_best_score = state.get("best_score")
    blocked_inhibited: List[str] = []
    evaluated: List[Dict[str, Any]] = []

    seen_ids = set()
    for raw in raw_candidates:
        cid = _text(raw.get("id")) if isinstance(raw, dict) else ""
        if not cid or cid != raw["id"] or cid in seen_ids:
            print("ERROR: candidates need unique non-empty string ids", file=sys.stderr)
            return 2
        seen_ids.add(cid)
        if not isinstance(raw.get("tags", []), list):
            print(f"ERROR: tags must be a list for {cid}", file=sys.stderr)
            return 2
        for flag in ("catastrophe", "oracle_catastrophe", "regressed", "new_evidence"):
            if flag in raw and not isinstance(raw[flag], bool):
                print(f"ERROR: {flag} must be boolean", file=sys.stderr)
                return 2
        cand = dict(raw)
        role = str(cand.get("role", "good")).lower()
        if role not in ("good", "bad", "weird"):
            print(f"ERROR: candidate {cid} has invalid role '{role}'", file=sys.stderr)
            return 2
        lineage = _text(cand.get("lineage", cid))
        if not lineage:
            print(f"ERROR: invalid lineage for {cid}", file=sys.stderr)
            return 2
        new_evidence = bool(cand.get("new_evidence", False))
        cand["role"] = role
        cand["lineage"] = lineage
        if not _finite_number(cand.get("score")) or not isinstance(cand.get("oracle_passed"), bool):
            print(f"ERROR: candidate {cid} needs finite score and boolean oracle_passed", file=sys.stderr)
            return 2
        cand["score"] = float(cand["score"])
        cand["catastrophe"] = bool(cand.get("catastrophe") or cand.get("oracle_catastrophe"))
        cand["regressed"] = bool(cand.get("regressed", False))
        cand["round_added"] = round_num
        cand.setdefault("origin_role", role)
        cand.setdefault("grace_left", cfg["grace_rounds"] if role == "weird" else 0)
        if type(cand["grace_left"]) is not int or not 0 <= cand["grace_left"] <= cfg["grace_rounds"]:
            print(f"ERROR: invalid grace_left for {cid}", file=sys.stderr)
            return 2
        if lineage in inhibited and not new_evidence and role != "bad":
            blocked_inhibited.append(cid)
            cand["oracle_passed"] = False
            cand["blocked_inhibited_lineage"] = True
            cand["step_mult"] = cfg["bad_inhibit_mult"]
            cand["reason"] = "blocked_inhibited_lineage_without_new_evidence"
            evaluated.append(cand)
            continue
        if lineage in inhibited and new_evidence:
            inhibited.pop(lineage, None)
        evaluated.append(cand)

    scores_vec = [c["score"] for c in evaluated]
    valid_mask = [
        math.isfinite(c["score"]) and not c.get("catastrophe") and not c.get("blocked_inhibited_lineage")
        for c in evaluated
    ]
    adv_vec = engine.robust_ngp_advantage(scores_vec, valid_mask, macro_robust=macro_robust)

    good_accel_ids: List[str] = []
    bad_inhibited_ids: List[str] = []
    weird_trial_ids: List[str] = []
    losers_mechs: List[str] = []

    def inhibit(candidate, reason):
        candidate["step_mult"] = cfg["bad_inhibit_mult"]
        candidate["status"] = "inhibited"
        lineage = candidate["lineage"]
        bad_inhibited_ids.append(candidate["id"])
        losers_mechs.append(str(candidate.get("mechanism") or lineage))
        entry = {
            "round": round_num,
            "candidate_id": candidate["id"],
            "score": candidate["score"],
            "advantage": candidate.get("advantage", 0.0),
            "reason": reason,
        }
        inhibited[lineage] = entry
        if args.inhibited_ledger:
            _append_tsv(pathlib.Path(args.inhibited_ledger), ["lineage", *entry], [lineage, *entry.values()])

    for c, adv in zip(evaluated, adv_vec):
        c["advantage"] = round(adv, 6)

        is_bad = (
            c["role"] == "bad"
            or c["catastrophe"]
            or c["regressed"]
            or c.get("blocked_inhibited_lineage", False)
            or (not c["oracle_passed"] and c["role"] != "weird")
        )
        if is_bad:
            inhibit(c, c.get("reason") or ("catastrophe" if c["catastrophe"] else "negative_probe_inhibited"))
        elif c["role"] == "weird":
            c["step_mult"] = 1.0
            c["status"] = "weird_trial"
            weird_trial_ids.append(c["id"])
        else:
            if adv >= 0.0 and c["oracle_passed"]:
                c["step_mult"] = cfg["good_accel_mult"]
                c["status"] = "good_accelerated_3x"
                good_accel_ids.append(c["id"])
            else:
                c["step_mult"] = 1.0
                c["status"] = "good_retained"

    # Merge existing pool (decrementing grace on existing weird slots) with non-inhibited new candidates.
    merged_by_id: Dict[str, Dict[str, Any]] = {}
    for old in state.get("pool", []):
        copy_old = dict(old)
        if copy_old.get("grace_left", 0) > 0:
            copy_old["grace_left"] = max(0, int(copy_old["grace_left"]) - 1)
        merged_by_id[str(copy_old["id"])] = copy_old

    for c in evaluated:
        if c.get("status") == "inhibited":
            merged_by_id.pop(str(c["id"]), None)
            continue
        merged_by_id[str(c["id"])] = c

    candidates_all = list(merged_by_id.values())
    passing = [c for c in candidates_all if c.get("oracle_passed") is True and not c.get("catastrophe", False)]
    passing.sort(key=lambda c: float(c.get("score", float("-inf"))), reverse=True)

    subprime_overtake = False
    survivors: List[Dict[str, Any]] = []
    if passing:
        leader = passing[0]
        if leader.get("origin_role") == "weird" and (prev_best_score is None or leader["score"] > float(prev_best_score)):
            subprime_overtake = True
            state["subprime_overtakes"] = int(state.get("subprime_overtakes", 0)) + 1
            leader["role"] = "good"
            leader["step_mult"] = cfg["good_accel_mult"]
            leader["status"] = "promoted_from_weird_3x"
            if leader["id"] not in good_accel_ids:
                good_accel_ids.append(leader["id"])
        survivors.append(leader)
        leader_score = float(leader["score"])
        state["best_leader_id"] = leader["id"]
        if prev_best_score is None or leader_score > float(prev_best_score):
            state["best_score"] = leader_score
    else:
        state["best_leader_id"] = None
        leader_score = float(prev_best_score) if prev_best_score is not None else 0.0

    zoo_cap = int(cfg["zoo_size"])
    selected_ids = {s["id"] for s in survivors}
    remaining = [c for c in candidates_all if c["id"] not in selected_ids]

    # Reserve 1 diversity/weird grace slot when zoo_cap >= 3.
    reserve_weird = 1 if zoo_cap >= 3 else 0
    tol_floor = leader_score - float(cfg["subprime_tol"]) * max(1.0, abs(leader_score))
    cat_floor = leader_score - float(cfg["catastrophe_tol"]) * max(1.0, abs(leader_score))

    pruned_remaining = []
    for c in remaining:
        if c.get("catastrophe") or float(c["score"]) < cat_floor:
            if c["id"] in good_accel_ids:
                good_accel_ids.remove(c["id"])
            inhibit(c, "catastrophe_evicted")
            continue
        pruned_remaining.append(c)

    weird_eligible = [
        c for c in pruned_remaining
        if (c.get("role") == "weird" or c.get("grace_left", 0) > 0)
        and (float(c["score"]) >= tol_floor or (c.get("grace_left", 0) > 0 and float(c["score"]) >= cat_floor))
    ]
    picked_weird: List[Dict[str, Any]] = []
    if reserve_weird and weird_eligible:
        if survivors:
            best_diverse = max(
                weird_eligible,
                key=lambda c: (min(_mechanism_distance(s, c) for s in survivors), float(c["score"])),
            )
        else:
            best_diverse = max(weird_eligible, key=lambda c: float(c["score"]))
        picked_weird.append(best_diverse)
        selected_ids.add(best_diverse["id"])

    greedy_slots = max(0, zoo_cap - len(survivors) - len(picked_weird))
    greedy_pool = [c for c in pruned_remaining if c["id"] not in selected_ids]
    greedy_pool.sort(key=lambda c: (1 if c.get("oracle_passed") else 0, float(c["score"])), reverse=True)
    survivors.extend(greedy_pool[:greedy_slots])
    survivors.extend(picked_weird)
    survivors = survivors[:zoo_cap]

    winners_mechs = {str(merged_by_id[cid].get("mechanism") or merged_by_id[cid]["lineage"]) for cid in good_accel_ids}
    # Multi-anchor repulsion memory (up to 3 orthogonal bad anchors in Macro-NGP)
    anchor_cap = 3 if is_macro else 1
    existing_anchors = list(state.get("repulsion_anchors", []))
    for m in losers_mechs:
        if m and m not in existing_anchors:
            existing_anchors.append(m)
    repulsion_anchors = existing_anchors[-anchor_cap:]
    state["repulsion_anchors"] = repulsion_anchors

    contrastive_hint = {
        "push_toward": sorted(winners_mechs.difference(losers_mechs)),
        "push_away_from": sorted(set(losers_mechs) | set(repulsion_anchors)) if is_macro else sorted(set(losers_mechs)),
    }

    # Optional PERFITRSI statistical review-gate admission on multi-round RSI promotion
    rsi_gate_result: Optional[Dict[str, Any]] = None
    paired_eval_doc = None
    if getattr(args, "paired_eval", ""):
        paired_eval_doc = _read_json(pathlib.Path(args.paired_eval))
    elif isinstance(payload, dict) and isinstance(payload.get("paired_eval"), dict):
        paired_eval_doc = payload["paired_eval"]

    rsi_gate_on = bool(cfg.get("rsi_gate", False))
    loop_track = str(payload.get("loop_track", "object")) if isinstance(payload, dict) else "object"

    if rsi_gate_on and paired_eval_doc is not None:
        attempt = int(state.get("shadow_attempt", 0)) + 1
        pol = cfg.get("perfit_policy") or DEFAULT_PERFIT_POLICY
        try:
            ready, gate_rep = evaluate_perfit_review_gate(paired_eval_doc, policy=pol, attempt=attempt, engine=engine)
        except ValueError as exc:
            print(f"ERROR: paired_eval gate error: {exc}", file=sys.stderr)
            return 2
        state["shadow_attempt"] = attempt
        rsi_gate_result = {
            "status": gate_rep["status"],
            "verdict": gate_rep["review"]["verdict"],
            "attempt": attempt,
            "alpha": gate_rep["review"]["admission"]["alpha"],
            "p_value": gate_rep["review"]["admission"]["p_value"],
            "paired_ci_95": gate_rep["review"]["admission"]["paired_ci_95"],
            "reasons": gate_rep["review"]["reasons"],
        }
        state["last_rsi_gate"] = rsi_gate_result
        if ready and state.get("best_leader_id"):
            state["master_accepted_leader_id"] = state["best_leader_id"]
            state["master_accepted_score"] = state["best_score"]
            if loop_track == "instrument":
                state["instrument_accepted_count"] = int(state.get("instrument_accepted_count", 0)) + 1
                state["object_accepted_since_instrument"] = 0
            else:
                state["object_accepted_count"] = int(state.get("object_accepted_count", 0)) + 1
                state["object_accepted_since_instrument"] = int(state.get("object_accepted_since_instrument", 0)) + 1
    elif not rsi_gate_on and state.get("best_leader_id"):
        state["master_accepted_leader_id"] = state["best_leader_id"]
        state["master_accepted_score"] = state["best_score"]

    cadence = int(cfg.get("instrument_cadence", 0) or 0)
    instrument_due = bool(cadence > 0 and int(state.get("object_accepted_since_instrument", 0)) >= cadence)

    state["round"] = round_num
    state["pool"] = survivors
    state["last_contrastive_hint"] = contrastive_hint
    _write_json(state_path, state)

    if args.ledger:
        _append_tsv(
            pathlib.Path(args.ledger),
            [
                "round", "pool_size", "zoo_cap", "leader_id", "leader_score",
                "good_accel_ids", "bad_inhibited_ids", "weird_trial_ids",
                "subprime_overtake", "blocked_inhibited", "contrastive_hint",
            ],
            [
                round_num,
                len(survivors),
                zoo_cap,
                state.get("best_leader_id") or "",
                "" if state.get("best_score") is None else f"{state['best_score']:.6g}",
                ",".join(good_accel_ids),
                ",".join(bad_inhibited_ids),
                ",".join(weird_trial_ids),
                str(subprime_overtake).lower(),
                ",".join(blocked_inhibited),
                json.dumps(contrastive_hint, ensure_ascii=False),
            ],
        )

    summary = {
        "round": round_num,
        "profile": "macro-6-3-1" if is_macro else "micro-3-1-1",
        "pool_size": len(survivors),
        "zoo_cap": zoo_cap,
        "leader_id": state.get("best_leader_id"),
        "best_score": state.get("best_score"),
        "master_accepted_leader_id": state.get("master_accepted_leader_id"),
        "good_accel_ids": good_accel_ids,
        "bad_inhibited_ids": bad_inhibited_ids,
        "weird_trial_ids": weird_trial_ids,
        "blocked_inhibited": blocked_inhibited,
        "subprime_overtake": subprime_overtake,
        "survivor_ids": [s["id"] for s in survivors],
        "repulsion_anchors": repulsion_anchors,
        "contrastive_hint": contrastive_hint,
        "rsi_gate": rsi_gate_result,
        "instrument_loop_due": instrument_due,
        "engine": engine.info(),
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Mode 2: Closed-Loop Weighted Rubric Optimization (Cartesian + good/mid/poor)
# =============================================================================

def _rubric_hash_payload(rubric: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in rubric.items() if k != "rubric_sha256"}


def _validate_rubric_dict(rubric: Dict[str, Any]) -> Tuple[List[str], str]:
    errs: List[str] = []
    if not isinstance(rubric, dict):
        return ["rubric must be an object"], ""
    if rubric.get("scoring", "linear") not in ("linear", "well-v1"):
        errs.append("scoring must be linear or well-v1")
    target = rubric.get("target_score", 100)
    if not _finite_number(target) or not 0 <= target <= 100:
        errs.append("target_score must be in [0, 100]")
    criteria = rubric.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        errs.append("rubric must contain a non-empty 'criteria' list")
        return errs, ""

    scale = rubric.get("grade_scale", DEFAULT_GRADE_SCALE)
    for k in ("good", "mid", "poor"):
        if not isinstance(scale, dict) or not _finite_number(scale.get(k)):
            errs.append(f"grade_scale missing numeric '{k}'")
    if not errs and not (float(scale["good"]) > float(scale["mid"]) > float(scale["poor"])):
        errs.append("grade_scale must satisfy good > mid > poor")
    if not errs and not math.isfinite(float(scale["good"]) - float(scale["poor"])):
        errs.append("grade_scale span must be finite")

    seen_ids = set()
    total_w = 0.0
    for idx, c in enumerate(criteria):
        if not isinstance(c, dict):
            errs.append(f"criteria[{idx}] must be an object")
            continue
        cid = _text(c.get("id"))
        if not cid or cid != c["id"]:
            errs.append(f"criteria[{idx}] missing id")
        elif cid in seen_ids:
            errs.append(f"duplicate criterion id '{cid}'")
        else:
            seen_ids.add(cid)
        w = c.get("weight")
        if not _finite_number(w) or float(w) <= 0:
            errs.append(f"criterion '{cid}' weight must be > 0")
        else:
            total_w += float(w)
        ctype = c.get("check_type")
        if ctype not in ("gate", "review"):
            errs.append(f"criterion '{cid}' check_type must be 'gate' or 'review'")
        if not isinstance(c.get("veto", False), bool):
            errs.append(f"criterion '{cid}' veto must be boolean")
        if not isinstance(c.get("axis_tuple", []), list):
            errs.append(f"criterion '{cid}' axis_tuple must be a list")
        if not _text(c.get("oracle")):
            errs.append(f"criterion '{cid}' must declare a non-empty oracle")
        anchors = c.get("anchors")
        if not isinstance(anchors, dict):
            errs.append(f"criterion '{cid}' must declare anchors for good, mid, poor")
        else:
            for tier in ("good", "mid", "poor"):
                if not _text(anchors.get(tier)):
                    errs.append(f"criterion '{cid}' anchor '{tier}' must be non-empty")

    if not math.isfinite(total_w) or total_w <= 0:
        errs.append("total criterion weight must be finite and > 0")
    elif rubric.get("scoring") == "well-v1" and total_w < sys.float_info.min:
        errs.append("rescale subnormal weights before freezing the rubric")

    digest = _canonical_sha256(_rubric_hash_payload(rubric))
    declared = rubric.get("rubric_sha256")
    if "rubric_sha256" in rubric and declared != digest:
        errs.append(f"rubric_sha256 mismatch: declared={declared}, computed={digest}")
    return errs, digest


def cmd_rubric_cartesian(args: argparse.Namespace) -> int:
    spec = _read_json(pathlib.Path(args.axes))
    axes = spec.get("axes", []) if isinstance(spec, dict) else []
    if not isinstance(axes, list) or len(axes) < 1:
        print("ERROR: axes.json must declare a non-empty 'axes' list", file=sys.stderr)
        return 2
    for axis in axes:
        values = axis.get("values") if isinstance(axis, dict) else None
        if not isinstance(values, list) or not values or not _text(axis.get("name")) or any(
            not isinstance(value, dict) or not _text(value.get("id")) for value in values
        ):
            print("ERROR: each axis needs a name and values with non-empty string ids", file=sys.stderr)
            return 2

    excluded_map: Dict[Tuple[str, ...], str] = {}
    excluded = spec.get("excluded_cells", [])
    if not isinstance(excluded, list) or any(
        not isinstance(cell, dict) or not isinstance(cell.get("axis_tuple"), list) for cell in excluded
    ):
        print("ERROR: excluded_cells must be a list of cells with axis_tuple", file=sys.stderr)
        return 2
    for ex in excluded:
        tup = tuple(str(x) for x in ex.get("axis_tuple", []))
        excluded_map[tup] = str(ex.get("reason", "excluded"))

    overrides = spec.get("cell_overrides", {})
    if not isinstance(spec.get("normalize_weights", True), bool):
        print("ERROR: normalize_weights must be boolean", file=sys.stderr)
        return 2
    if not isinstance(overrides, dict) or not all(isinstance(value, dict) for value in overrides.values()):
        print("ERROR: cell_overrides must map criterion ids to objects", file=sys.stderr)
        return 2
    default_check = str(spec.get("default_check_type", "review"))
    default_oracle = spec.get("default_oracle", "review:rubric-protocol")
    grade_scale = spec.get("grade_scale", DEFAULT_GRADE_SCALE)

    axis_value_lists = [a["values"] for a in axes]
    criteria: List[Dict[str, Any]] = []
    for combo in itertools.product(*axis_value_lists):
        ids = tuple(str(v["id"]) for v in combo)
        if ids in excluded_map:
            continue
        cid = ".".join(ids)
        labels = [str(v.get("label", v["id"])) for v in combo]
        ov = overrides.get(cid, {})
        factors = [value.get("weight", 1.0) for value in combo]
        if "weight" in ov:
            factors = [ov["weight"]]
        if not all(_finite_number(factor) and factor > 0 for factor in factors):
            print(f"ERROR: invalid weight for {cid}", file=sys.stderr)
            return 2
        weight = math.prod(map(float, factors))
        anchors = ov.get("anchors", {
            "good": f"{' / '.join(labels)} meets all requirements with verified evidence.",
            "mid": f"{' / '.join(labels)} partially meets requirements with minor gaps.",
            "poor": f"{' / '.join(labels)} fails requirements or lacks verified evidence.",
        })
        criteria.append({
            "id": cid,
            "title": ov.get("title", " × ".join(labels)),
            "axis_tuple": list(ids),
            "weight": weight if spec.get("scoring") == "well-v1" else round(weight, 6),
            "check_type": str(ov.get("check_type", default_check)),
            "oracle": ov.get("oracle", default_oracle),
            "veto": ov.get("veto", False),
            "anchors": anchors,
        })

    if not criteria:
        print("ERROR: Cartesian product produced zero criteria after exclusions", file=sys.stderr)
        return 2

    if spec.get("normalize_weights", True):
        total = sum(c["weight"] for c in criteria)
        if not math.isfinite(total) or total <= 0:
            print("ERROR: total weight must be positive and finite", file=sys.stderr)
            return 2
        for c in criteria:
            fraction = c["weight"] / total
            c["weight"] = fraction if spec.get("scoring") == "well-v1" else round(fraction, 6)

    rubric: Dict[str, Any] = {
        "schema": "b3ehive.rubric.v1",
        "title": str(spec.get("title", "Weighted Cartesian Rubric")),
        "axes": [{"name": a["name"], "values": [v["id"] for v in a["values"]]} for a in axes],
        "excluded_cells": [
            {"axis_tuple": list(k), "reason": v} for k, v in excluded_map.items()
        ],
        "grade_scale": grade_scale,
        "target_score": spec.get("target_score", 90.0),
        "criteria": criteria,
    }
    if "scoring" in spec:
        rubric["scoring"] = spec["scoring"]
    rubric["rubric_sha256"] = _canonical_sha256(_rubric_hash_payload(rubric))

    errs, digest = _validate_rubric_dict(rubric)
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    _write_json(pathlib.Path(args.out), rubric)
    print(json.dumps({
        "status": "built",
        "criteria_count": len(criteria),
        "excluded_count": len(excluded_map),
        "rubric_sha256": digest,
        "out": args.out,
    }, indent=2))
    return 0


def cmd_rubric_validate(args: argparse.Namespace) -> int:
    rubric = _read_json(pathlib.Path(args.rubric))
    errs, digest = _validate_rubric_dict(rubric)
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    total_weight = sum(float(c["weight"]) for c in rubric["criteria"])
    veto_ids = [c["id"] for c in rubric["criteria"] if c.get("veto")]
    print(json.dumps({
        "valid": True,
        "scoring": rubric.get("scoring", "linear"),
        "criteria_count": len(rubric["criteria"]),
        "total_weight": round(total_weight, 6),
        "veto_ids": veto_ids,
        "rubric_sha256": digest,
    }, indent=2))
    return 0


def cmd_rubric_score(args: argparse.Namespace) -> int:
    rubric = _read_json(pathlib.Path(args.rubric))
    errs, digest = _validate_rubric_dict(rubric)
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    well = rubric.get("scoring") == "well-v1"
    if well and not args.expected_sha:
        print("ERROR: well-v1 requires the master's --expected-sha", file=sys.stderr)
        return 1
    ledger_path = pathlib.Path(args.ledger) if args.ledger else None
    if ledger_path and ledger_path.is_file() and ledger_path.stat().st_size:
        with ledger_path.open(encoding="utf-8") as ledger:
            if ledger.readline() != "\t".join(RUBRIC_COLUMNS) + "\n":
                print("ERROR: invalid rubric ledger header", file=sys.stderr)
                return 1
            for row in ledger:
                fields = row.split("\t")
                if not row.endswith("\n") or len(fields) != len(RUBRIC_COLUMNS):
                    print("ERROR: incomplete rubric ledger row", file=sys.stderr)
                    return 1
                if fields[1] != digest:
                    print("ERROR: start a fresh ledger for a different rubric", file=sys.stderr)
                    return 1
    grades_payload = _read_json(pathlib.Path(args.grades))
    if not isinstance(grades_payload, dict) or not isinstance(grades_payload.get("grades"), list):
        print("ERROR: expected a grades array", file=sys.stderr)
        return 2
    if not isinstance(grades_payload.get("guard_regressed", False), bool):
        print("ERROR: guard_regressed must be boolean", file=sys.stderr)
        return 2
    if not args.expected_sha and "rubric_sha256" not in grades_payload:
        print("ERROR: supply --expected-sha or grades.rubric_sha256", file=sys.stderr)
        return 1
    if (args.expected_sha and args.expected_sha != digest) or grades_payload.get("rubric_sha256", digest) != digest:
        print(f"ERROR: rubric tamper detected: frozen sha256 disagrees with {digest}", file=sys.stderr)
        return 1
    if args.best_score is not None and not 0 <= args.best_score <= 100:
        print("ERROR: best score must be in [0, 100]", file=sys.stderr)
        return 1

    valid_ids = {c["id"] for c in rubric["criteria"]}
    raw_grades = grades_payload.get("grades", [])
    grade_by_id: Dict[str, Dict[str, Any]] = {}
    for g in raw_grades:
        cid = _text(g.get("id")) if isinstance(g, dict) else ""
        if cid not in valid_ids:
            print(f"ERROR: unknown criterion id '{cid}' in grades", file=sys.stderr)
            return 2
        if cid in grade_by_id:
            print(f"ERROR: duplicate grade entry for '{cid}'", file=sys.stderr)
            return 2
        grade_by_id[cid] = g

    scale = rubric.get("grade_scale", DEFAULT_GRADE_SCALE)
    max_val = float(scale["good"])
    min_val = float(scale["poor"])
    denom_span = max_val - min_val

    total_w = sum(float(c["weight"]) for c in rubric["criteria"])
    weighted_values = []
    counts = {"good": 0, "mid": 0, "poor": 0}
    downgraded = 0
    veto_failures: List[str] = []
    axis_acc: Dict[str, List[float]] = {}
    axis_weights: Dict[str, List[float]] = {}
    losses: Dict[str, float] = {}
    details: List[Dict[str, Any]] = []

    for c in rubric["criteria"]:
        cid = c["id"]
        if cid not in grade_by_id:
            print(f"ERROR: missing grade for criterion '{cid}'", file=sys.stderr)
            return 1
        entry = grade_by_id[cid]
        raw_tier = str(entry.get("grade", "")).strip().lower()
        tier = GRADE_ALIASES.get(raw_tier)
        if tier is None:
            print(f"ERROR: criterion '{cid}' has invalid grade '{entry.get('grade')}' (use good/mid/poor)", file=sys.stderr)
            return 2

        evidence = _text(entry.get("evidence"))
        downgraded_flag = False
        if tier in ("good", "mid") and not evidence:
            tier = "poor"
            downgraded_flag = True
            downgraded += 1

        val = float(scale[tier])
        norm_val = (val - min_val) / denom_span
        w = float(c["weight"])
        gap = 1.0 - norm_val
        loss = w * (gap * gap if well else gap)
        losses[cid] = loss
        weighted_values.append(w * norm_val)
        counts[tier] += 1
        if c.get("veto") and tier == "poor":
            veto_failures.append(cid)

        for ax_idx, ax_val in enumerate(c.get("axis_tuple", []) or []):
            key = f"axis{ax_idx}:{ax_val}"
            axis_acc.setdefault(key, []).append(loss if well else norm_val * 100.0)
            if well:
                axis_weights.setdefault(key, []).append(w)

        details.append({
            "id": cid,
            "weight": w,
            "grade": tier,
            "score_pct": round(norm_val * 100.0, 2),
            "regret": round(loss, 6),
            "veto": bool(c.get("veto", False)),
            "downgraded_missing_evidence": downgraded_flag,
            "evidence": evidence,
        })

    linear_score = round(100.0 * (sum(weighted_values) / total_w), 4)
    if well:
        potential = sum(losses.values()) / total_w
        weighted_score = round(100.0 * (1.0 - math.sqrt(potential)), 4)
    else:
        weighted_score = linear_score
    veto_failed = len(veto_failures) > 0
    guard_regressed = bool(grades_payload.get("guard_regressed", False))
    best_before = round(args.best_score, 4) if args.best_score is not None else None
    delta = None if best_before is None else round(weighted_score - best_before, 4)

    if veto_failed:
        decision = "veto_rejected"
    elif guard_regressed:
        decision = "regressed_reverted"
    elif best_before is None or weighted_score > best_before:
        decision = "keep"
    else:
        decision = "revert"

    def priority(detail):
        failed = detail["veto"] and detail["grade"] == "poor"
        return failed, losses[detail["id"]]

    regret_priority = [
        {"id": d["id"], "regret": d["regret"], "grade": d["grade"], "veto": d["veto"]}
        for d in sorted(details, key=priority, reverse=True)
        if d["grade"] != "good"
    ]
    if well:
        axis_breakdown = {
            key: round(100.0 * (1.0 - math.sqrt(sum(values) / sum(axis_weights[key]))), 2)
            for key, values in sorted(axis_acc.items())
        }
    else:
        axis_breakdown = {k: round(sum(vs) / len(vs), 2) for k, vs in sorted(axis_acc.items())}

    result = {
        "schema": "b3ehive.rubric_score.v1",
        "scoring": rubric.get("scoring", "linear"),
        "round": args.round,
        "rubric_sha256": digest,
        "weighted_score": weighted_score,
        "best_score_before": best_before,
        "delta": delta,
        "counts": counts,
        "downgraded_missing_evidence": downgraded,
        "veto_failed": veto_failed,
        "veto_failures": veto_failures,
        "guard_regressed": guard_regressed,
        "decision": decision,
        "axis_breakdown": axis_breakdown,
        "next_round_priority": regret_priority,
        "criteria_results": details,
    }
    if well:
        result.update(potential=potential, linear_score=linear_score)

    if args.out:
        _write_json(pathlib.Path(args.out), result)
    if ledger_path:
        _append_tsv(
            ledger_path,
            RUBRIC_COLUMNS,
            [
                args.round,
                digest,
                f"{weighted_score:.4f}",
                "" if best_before is None else f"{best_before:.4f}",
                "" if delta is None else f"{delta:+.4f}",
                counts["good"],
                counts["mid"],
                counts["poor"],
                downgraded,
                str(veto_failed).lower(),
                decision,
                ",".join(veto_failures) if veto_failures else str(grades_payload.get("notes", "")),
            ],
        )

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Mode 3: Deferred Post-Hoc Blind Review (Runs Only After Mode 1 Completes)
# =============================================================================

def cmd_blind_seal(args: argparse.Namespace) -> int:
    manifest = _read_json(pathlib.Path(args.rounds_manifest))
    if not isinstance(manifest, dict) or manifest.get("open_phase_complete") is not True:
        print(
            "ERROR: Refusing to seal blind review: open_phase_complete must be true "
            "(complete all Mode 1 open rounds before starting independent blind review).",
            file=sys.stderr,
        )
        return 1

    rounds = manifest.get("rounds", [])
    if not isinstance(rounds, list) or len(rounds) < 2:
        print("ERROR: rounds_manifest must contain at least 2 rounds (e.g. baseline + round 1)", file=sys.stderr)
        return 2

    seen_rounds = set()
    for r in rounds:
        if not isinstance(r, dict) or type(r.get("round")) is not int or not 0 <= r["round"] < len(rounds):
            print("ERROR: rounds must cover 0 through N", file=sys.stderr)
            return 2
        rn = r["round"]
        if not isinstance(r.get("author"), str) or not r["author"].strip():
            print(f"ERROR: round {rn} needs an author to exclude self-votes", file=sys.stderr)
            return 2
        if not isinstance(r.get("oracle_passed"), bool) or not isinstance(r.get("regressed"), bool):
            print(f"ERROR: round {rn} needs boolean oracle_passed and regressed", file=sys.stderr)
            return 2
        if rn in seen_rounds:
            print(f"ERROR: duplicate round number {rn}", file=sys.stderr)
            return 2
        seen_rounds.add(rn)

    seed = int(args.seed) if args.seed is not None else secrets.randbits(64)
    rng = random.Random(seed)
    shuffled = list(rounds)
    rng.shuffle(shuffled)

    final_round_number = max(int(r["round"]) for r in rounds)
    blind_entries: List[Dict[str, Any]] = []
    sealed_entries: List[Dict[str, Any]] = []

    for idx, r in enumerate(shuffled, 1):
        cid = f"cand_{idx:02d}"
        # Strip round numbers, timestamps, commit messages, author, and self-grill prose.
        blind_entries.append({
            "candidate_id": cid,
            "artifact_path": f"{cid}/snapshot" if r.get("artifact_path") else "",
            "diff_path": f"{cid}/diff" if r.get("diff_path") else "",
            "oracle_receipt_path": f"{cid}/receipt" if r.get("oracle_receipt_path") else "",
            "oracle_passed": bool(r.get("oracle_passed", False)),
            "regressed": bool(r.get("regressed", False)),
        })
        sealed_entries.append({
            "candidate_id": cid,
            "round": int(r["round"]),
            "tree_sha": r.get("tree_sha", ""),
            "author": r.get("author", ""),
            "artifact_path": r.get("artifact_path", ""),
            "diff_path": r.get("diff_path", ""),
            "oracle_receipt_path": r.get("oracle_receipt_path", ""),
            "oracle_passed": bool(r.get("oracle_passed", False)),
            "regressed": bool(r.get("regressed", False)),
        })

    out_dir = pathlib.Path(args.out_dir)
    blind_manifest = {
        "schema": "b3ehive.blind_manifest.v1",
        "seal_id": secrets.token_hex(16),
        "candidate_count": len(blind_entries),
        "instructions": "Evaluate each anonymized candidate from its repository snapshot and raw oracle receipts only.",
        "candidates": blind_entries,
    }
    sealed_map = {
        "schema": "b3ehive.master_sealed_map.v1",
        "stop_reason": manifest.get("stop_reason", "rounds_exhausted"),
        "open_phase_complete": True,
        "final_round_number": final_round_number,
        "blind_manifest_sha256": _canonical_sha256(blind_manifest),
        "candidates": sealed_entries,
    }
    _write_json(out_dir / "blind_manifest.json", blind_manifest)
    _write_json(out_dir / "master_sealed_map.json", sealed_map)
    print(json.dumps({
        "status": "sealed",
        "candidate_count": len(blind_entries),
        "blind_manifest": str(out_dir / "blind_manifest.json"),
        "master_sealed_map": str(out_dir / "master_sealed_map.json"),
    }, indent=2))
    return 0


def cmd_blind_unseal(args: argparse.Namespace) -> int:
    sealed = _read_json(pathlib.Path(args.sealed_map))
    if not isinstance(sealed, dict) or sealed.get("open_phase_complete") is not True:
        print("ERROR: sealed map is not marked open_phase_complete=true", file=sys.stderr)
        return 1

    verdicts_payload = _read_json(pathlib.Path(args.verdicts))
    if not isinstance(verdicts_payload, dict) or not isinstance(verdicts_payload.get("verdicts"), list):
        print("ERROR: expected a verdicts array", file=sys.stderr)
        return 2
    if "blind_manifest_sha256" in verdicts_payload and verdicts_payload["blind_manifest_sha256"] != sealed.get("blind_manifest_sha256"):
        print("ERROR: blind_manifest_sha256 mismatch between verdicts and sealed map", file=sys.stderr)
        return 1
    raw_verdicts = verdicts_payload.get("verdicts", [])
    if not raw_verdicts:
        print("ERROR: verdicts.json has no verdicts", file=sys.stderr)
        return 2

    candidates = sealed.get("candidates")
    if not isinstance(candidates, list) or len(candidates) < 2 or sealed.get("final_round_number") != len(candidates) - 1:
        print("ERROR: invalid sealed candidate set", file=sys.stderr)
        return 2
    cand_map = {}
    seen_rounds = set()
    for candidate in candidates:
        cid = _text(candidate.get("candidate_id")) if isinstance(candidate, dict) else ""
        if not cid or cid in cand_map or not _text(candidate.get("author")):
            print("ERROR: sealed candidates need unique ids and authors", file=sys.stderr)
            return 2
        number = candidate.get("round")
        if type(number) is not int or not 0 <= number < len(candidates) or number in seen_rounds:
            print("ERROR: invalid sealed round", file=sys.stderr)
            return 2
        if not all(isinstance(candidate.get(flag), bool) for flag in ("oracle_passed", "regressed")):
            print("ERROR: invalid sealed flags", file=sys.stderr)
            return 2
        seen_rounds.add(number)
        cand_map[cid] = candidate
    grouped: Dict[str, List[Dict[str, Any]]] = {cid: [] for cid in cand_map}
    dropped_self_votes: List[Dict[str, Any]] = []
    seen_votes = set()

    for v in raw_verdicts:
        cid = _text(v.get("candidate_id")) if isinstance(v, dict) else ""
        if cid not in cand_map:
            print(f"ERROR: verdict references unknown candidate_id '{cid}'", file=sys.stderr)
            return 2
        reviewer = v.get("reviewer_id")
        if not isinstance(reviewer, str) or not reviewer.strip():
            print("ERROR: non-empty reviewer_id required", file=sys.stderr)
            return 2
        reviewer = reviewer.strip()
        author = cand_map[cid]["author"].strip()
        if reviewer == author:
            dropped_self_votes.append({"candidate_id": cid, "reviewer_id": reviewer})
            continue
        if (cid, reviewer) in seen_votes:
            print(f"ERROR: duplicate vote for {cid} by {reviewer}", file=sys.stderr)
            return 2
        seen_votes.add((cid, reviewer))
        if not _finite_number(v.get("score")) or not isinstance(v.get("pass"), bool):
            print(f"ERROR: {cid} requires finite score and boolean pass", file=sys.stderr)
            return 2
        rank = v.get("rank")
        if rank is not None and (type(rank) is not int or not 1 <= rank <= len(cand_map)):
            print(f"ERROR: {cid} has invalid rank", file=sys.stderr)
            return 2
        grouped[cid].append({
            "reviewer_id": reviewer,
            "score": float(v["score"]),
            "rank": rank,
            "pass": v["pass"],
            "cited_evidence": str(v.get("cited_evidence", "")).strip(),
        })

    rows: List[Dict[str, Any]] = []
    for cid, meta in cand_map.items():
        vs = grouped[cid]
        eligible = bool(meta["oracle_passed"]) and not bool(meta["regressed"])
        disqualified_reason = ""
        if not meta["oracle_passed"]:
            disqualified_reason = "oracle_failed"
        elif meta["regressed"]:
            disqualified_reason = "guard_regressed"
        elif not vs:
            print(f"ERROR: eligible candidate '{cid}' has zero valid non-author verdicts", file=sys.stderr)
            return 1

        mean_score = round(statistics.mean(vote["score"] for vote in vs), 4) if vs else None
        ranks = [x["rank"] for x in vs if x["rank"] is not None]
        mean_rank = round(sum(ranks) / len(ranks), 4) if ranks else None
        pass_votes = sum(1 for x in vs if x["pass"])
        if eligible and vs and pass_votes == 0:
            eligible = False
            disqualified_reason = "all_reviewers_failed"

        rows.append({
            "candidate_id": cid,
            "round": meta["round"],
            "tree_sha": meta.get("tree_sha", ""),
            "oracle_passed": meta["oracle_passed"],
            "regressed": meta["regressed"],
            "eligible": eligible,
            "disqualified_reason": disqualified_reason,
            "verdict_count": len(vs),
            "mean_score": mean_score,
            "mean_rank": mean_rank,
            "pass_votes": pass_votes,
        })

    eligible_rows = [r for r in rows if r["eligible"]]
    eligible_rows.sort(
        key=lambda r: (
            -(r["mean_score"] if r["mean_score"] is not None else float("-inf")),
            r["mean_rank"] if r["mean_rank"] is not None else float("inf"),
            r["round"],
        )
    )

    selected = eligible_rows[0] if eligible_rows else None
    final_round = int(sealed["final_round_number"])
    over_opt = bool(selected is not None and selected["round"] < final_round)

    # Sort full ranking table: eligible first in rank order, then disqualified by round.
    disqualified_rows = sorted([r for r in rows if not r["eligible"]], key=lambda r: r["round"])
    ranked_rows = eligible_rows + disqualified_rows

    selection = {
        "schema": "b3ehive.blind_selection.v1",
        "final_round_number": final_round,
        "selected_candidate_id": selected["candidate_id"] if selected else None,
        "selected_round": selected["round"] if selected else None,
        "selected_tree_sha": selected["tree_sha"] if selected else None,
        "over_optimization_detected": over_opt,
        "dropped_self_votes": dropped_self_votes,
        "requires_master_fresh_rerun": selected is not None,
        "ranking": ranked_rows,
    }
    if args.out:
        _write_json(pathlib.Path(args.out), selection)
    if args.ledger:
        for r in ranked_rows:
            _append_tsv(
                pathlib.Path(args.ledger),
                ["candidate_id", "round", "oracle_passed", "regressed", "verdict_count", "mean_score", "mean_rank", "eligible", "disqualified_reason"],
                [
                    r["candidate_id"], r["round"], str(r["oracle_passed"]).lower(),
                    str(r["regressed"]).lower(), r["verdict_count"],
                    "" if r["mean_score"] is None else f"{r['mean_score']:.4f}",
                    "" if r["mean_rank"] is None else f"{r['mean_rank']:.4f}",
                    str(r["eligible"]).lower(), r["disqualified_reason"],
                ],
            )

    print(json.dumps(selection, indent=2, ensure_ascii=False))
    return 0


def _add_shared_ngp_init_args(parser: argparse.ArgumentParser, default_zoo: int, default_cadence: int) -> None:
    parser.add_argument("--zoo-size", type=int, default=default_zoo)
    parser.add_argument("--min-zoo", type=int, default=None)
    parser.add_argument("--good-accel", type=float, default=3.0)
    parser.add_argument("--bad-inhibit", type=float, default=0.35)
    parser.add_argument("--grace-rounds", type=int, default=2)
    parser.add_argument("--subprime-tol", type=float, default=0.15)
    parser.add_argument("--catastrophe-tol", type=float, default=0.40)
    parser.add_argument("--profile", choices=("micro-3-1-1", "macro-6-3-1"), default=None)
    parser.add_argument("--macro-ngp", choices=("on", "off"), default=None, help="Toggle Macro-NGP 6:3:1 + MAD robust advantage")
    parser.add_argument("--rsi-gate", choices=("on", "off"), default=None, help="Toggle PERFITRSI statistical review-gate + alpha-spending")
    parser.add_argument("--early-stop", choices=("on", "off"), default=None, help="Toggle PERFITRSI exact zero-loss early stopping")
    parser.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None, help="Toggle RaisinLang Ring-0 kernel backend")
    parser.add_argument("--instrument-cadence", type=int, default=default_cadence, help="Open Law-7 instrument round after every K accepted object rounds (0=off)")
    parser.add_argument("--min-pairs", type=int, default=DEFAULT_PERFIT_POLICY["min_pairs"])
    parser.add_argument("--gain-bps", type=int, default=DEFAULT_PERFIT_POLICY["gain_bps"])
    parser.add_argument("--protected-bps", type=int, default=DEFAULT_PERFIT_POLICY["protected_bps"])
    parser.add_argument("--cost-bps", type=int, default=DEFAULT_PERFIT_POLICY["cost_bps"])
    parser.add_argument("--alpha-bps", type=int, default=DEFAULT_PERFIT_POLICY["alpha_bps"])
    parser.add_argument("--anchor-sha", default="")
    parser.add_argument("--out", required=True)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="optimization_modes.py", description="b3ehive v3.5.0 optimization & unified Macro-NGP / PERFITRSI engine")
    sub = p.add_subparsers(dest="cmd", required=True)

    # Mode 1.X: NGP-Boost (switchable Micro 3:1:1 <-> Macro 6:3:1 + optional PERFITRSI)
    p_ni = sub.add_parser("ngp-init", help="Initialize bounded NGP candidate zoo (size Z; optional Macro-NGP 6:3:1 & PERFITRSI)")
    _add_shared_ngp_init_args(p_ni, default_zoo=5, default_cadence=0)
    p_ni.set_defaults(func=cmd_ngp_init)

    p_np = sub.add_parser("ngp-plan", help="Plan NGP probing slots (3:1:1 micro or 6:3:1 macro) for next round")
    p_np.add_argument("--state", required=True)
    p_np.add_argument("--round", type=int, required=True)
    p_np.add_argument("--probe-budget", type=int, default=None)
    p_np.add_argument("--macro-ngp", choices=("on", "off"), default=None)
    p_np.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_np.add_argument("--out", default="")
    p_np.set_defaults(func=cmd_ngp_plan)

    p_nu = sub.add_parser("ngp-update", help="Update NGP zoo after disjoint scout oracle evaluation (with optional PERFITRSI gate)")
    p_nu.add_argument("--state", required=True)
    p_nu.add_argument("--results", required=True)
    p_nu.add_argument("--paired-eval", default="", help="Optional paired baseline/candidate JSON for PERFITRSI admission gate")
    p_nu.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_nu.add_argument("--ledger", default="")
    p_nu.add_argument("--inhibited-ledger", default="")
    p_nu.set_defaults(func=cmd_ngp_update)

    # Mode 4: Unified Multi-Round RSI (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang + Law-7 Instrument Loop)
    p_ri = sub.add_parser("rsi-init", help="Initialize unified multi-round RSI state (Macro-NGP 6:3:1 + PERFITRSI + RaisinLang)")
    _add_shared_ngp_init_args(p_ri, default_zoo=8, default_cadence=3)
    p_ri.set_defaults(func=cmd_rsi_init)

    p_rp = sub.add_parser("rsi-plan", help="Plan next multi-round RSI wave (Macro-NGP 6:3:1, object/instrument track, alpha budget)")
    p_rp.add_argument("--state", required=True)
    p_rp.add_argument("--round", type=int, required=True)
    p_rp.add_argument("--probe-budget", type=int, default=None)
    p_rp.add_argument("--macro-ngp", choices=("on", "off"), default=None)
    p_rp.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_rp.add_argument("--out", default="")
    p_rp.set_defaults(func=cmd_ngp_plan)

    p_rst = sub.add_parser("rsi-step", help="Update unified RSI round (Macro-NGP zoo + PERFITRSI gate + instrument cadence)")
    p_rst.add_argument("--state", required=True)
    p_rst.add_argument("--results", required=True)
    p_rst.add_argument("--paired-eval", default="")
    p_rst.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_rst.add_argument("--ledger", default="")
    p_rst.add_argument("--inhibited-ledger", default="")
    p_rst.set_defaults(func=cmd_ngp_update)

    p_rg = sub.add_parser("rsi-gate", help="Run PERFITRSI v0.13.0 exact statistical review gate with telescoping alpha-spending")
    p_rg.add_argument("--input", required=True, help="Paired baseline/candidate evaluation JSON")
    p_rg.add_argument("--policy", default="", help="Optional PERFITRSI gate policy JSON")
    p_rg.add_argument("--state", default="", help="Optional RSI state JSON (advances shadow_attempt atomically)")
    p_rg.add_argument("--attempt", type=int, default=None, help="Explicit shadow attempt index >= 1 for alpha/(i*(i+1))")
    p_rg.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_rg.add_argument("--perfitrsi-bin", default="", help="Optional external Rust PERFITRSI `rsi` binary for cross-check")
    p_rg.add_argument("--out", default="")
    p_rg.set_defaults(func=cmd_rsi_gate)

    p_rsn = sub.add_parser("rsi-screen", help="Run PERFITRSI exact zero-loss (required, control) early-stopping batch screen")
    p_rsn.add_argument("--panel", required=True, help="Frozen binary panel JSON with parent + candidates required/control scores")
    p_rsn.add_argument("--session-cache", default="", help="Optional cross-round SessionHistory cache JSON")
    p_rsn.add_argument("--batch-width", type=int, default=None)
    p_rsn.add_argument("--budget", type=int, default=None)
    p_rsn.add_argument("--order", choices=("parent", "history", "session_history"), default=None)
    p_rsn.add_argument("--verify-exact", action="store_true", help="Cross-check exact early-stop decision against full table")
    p_rsn.add_argument("--engine", choices=("auto", "raisin", "python", "off"), default=None)
    p_rsn.add_argument("--out", default="")
    p_rsn.set_defaults(func=cmd_rsi_screen)

    p_rsl = sub.add_parser("rsi-study-lock", help="Manage single-unblind confirmation holdout registry")
    p_rsl.add_argument("--registry", required=True)
    p_rsl.add_argument("--action", choices=("register", "unblind", "status"), required=True)
    p_rsl.add_argument("--study-id", default="")
    p_rsl.add_argument("--cases-file", default="")
    p_rsl.add_argument("--cases-sha256", default="")
    p_rsl.add_argument("--receipt-sha256", default="")
    p_rsl.set_defaults(func=cmd_rsi_study_lock)

    # Rubric
    p_rc = sub.add_parser("rubric-cartesian", help="Build weighted rubric from Cartesian product of axes")
    p_rc.add_argument("--axes", required=True)
    p_rc.add_argument("--out", required=True)
    p_rc.set_defaults(func=cmd_rubric_cartesian)

    p_rv = sub.add_parser("rubric-validate", help="Validate frozen weighted rubric and print sha256")
    p_rv.add_argument("--rubric", required=True)
    p_rv.set_defaults(func=cmd_rubric_validate)

    p_rs = sub.add_parser("rubric-score", help="Score a frozen rubric (linear or well-v1)")
    p_rs.add_argument("--rubric", required=True)
    p_rs.add_argument("--grades", required=True)
    p_rs.add_argument("--round", type=int, required=True)
    p_rs.add_argument("--best-score", type=float, default=None, help="Best verified score under this digest, 0–100")
    p_rs.add_argument("--expected-sha", default="", help="Master's frozen rubric_sha256; required for well-v1")
    p_rs.add_argument("--ledger", default="")
    p_rs.add_argument("--out", default="")
    p_rs.set_defaults(func=cmd_rubric_score)

    # Blind review
    p_bs = sub.add_parser("blind-seal", help="Seal completed Mode 1 rounds for post-hoc blind review")
    p_bs.add_argument("--rounds-manifest", required=True)
    p_bs.add_argument("--out-dir", required=True)
    p_bs.add_argument("--seed", type=int, default=None)
    p_bs.set_defaults(func=cmd_blind_seal)

    p_bu = sub.add_parser("blind-unseal", help="Unseal independent blind-review verdicts and rank rounds")
    p_bu.add_argument("--sealed-map", required=True)
    p_bu.add_argument("--verdicts", required=True)
    p_bu.add_argument("--out", default="")
    p_bu.add_argument("--ledger", default="")
    p_bu.set_defaults(func=cmd_blind_unseal)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
