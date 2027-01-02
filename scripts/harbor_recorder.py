#!/usr/bin/env python3
"""Normative Harbor Format Recorder, DAG-Hole Reconstructor & Cold-Storage Archiver
for b3ehive v3.5.1.

Zero-dependency Python stdlib CLI implementing the 5-rule Harbor protocol:
  0. Switchable (`B3_HARBOR=on|off`, default `on`). Before every independent task,
     asks the user where to cold-store the Harbor archive (`local` | `cf` | `ssh` | `off`).
  1. Standalone independent directory (`<harbor_root>/`), never polluting source trees.
  2. Immutable original blueprint (`blueprint/original_blueprint.md`, `dag.json`,
     `raw_prompt.md`, `specs/`) + complete verbatim raw sessions (`rawsessions/`).
  3. Per-blueprint-item execution binding (`items/<item_id>/`) linking parent agents,
     subagents, receipts, and cross-branch inspirations.
  4. Normative Harbor task capsule materialization (`capsules/<item_id>/`) +
     ATIF v2 trajectory stitching + DAG task-hole detection and Harbor reconstruction
     (e.g. `b3e-math` cross-branch lemma inspirations, skipped ancestors, orphan sessions),
     plus strict layout/anti-spoiler validation and `local` / `cf` / `ssh` cold archiving.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import time
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple


SCHEMA_VERSION = "b3ehive.harbor.v1"
ATIF_VERSION = "ATIF-v2"
STORAGE_CHOICES = ("local", "cf", "ssh", "off")

CHECKBOX_RE = re.compile(
    r"^\s*-\s*\[(?P<mark>[ _xX])\]\s*(?:`(?P<id_bt>[A-Za-z0-9_.:#-]+)`|(?P<id_plain>[A-Za-z0-9_.:#-]+))\s*[:\-—–]?\s*(?P<title>.*)$"
)
DEPENDS_RE = re.compile(r"depends_on\s*:\s*([^\n;|]+)", re.I)
OWNED_RE = re.compile(r"owned_paths\s*:\s*([^\n;|]+)", re.I)
ORACLE_RE = re.compile(r"oracle\s*:\s*([^\n;|]+)", re.I)


def _utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_json(path: pathlib.Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: pathlib.Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _append_jsonl(path: pathlib.Path, obj: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False) + "\n")


def _read_jsonl(path: pathlib.Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    rows: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            rows.append(json.loads(s))
    return rows


def _harbor_env_enabled() -> bool:
    raw = os.environ.get("B3_HARBOR", "on").strip().lower()
    return raw not in ("off", "false", "0", "no")


def _safe_id(raw: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw.strip()).strip("_")
    return clean or "item"


def _parse_list_field(raw: str) -> List[str]:
    text = raw.strip()
    if text.startswith("[") and text.endswith("]"):
        text = text[1:-1]
    parts = [p.strip().strip("`'\"") for p in re.split(r"[,\s]+", text) if p.strip()]
    return [p for p in parts if p and p.lower() not in ("none", "null", "[]", "-")]


def parse_blueprint_markdown(text: str) -> Dict[str, Any]:
    """Extract DAG nodes and depends_on edges from a b3ehive Markdown blueprint."""
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None

    for line in text.splitlines():
        m = CHECKBOX_RE.match(line)
        if m:
            if current is not None:
                nodes.append(current)
            item_id = (m.group("id_bt") or m.group("id_plain") or "").strip()
            mark = m.group("mark")
            status = "accepted" if mark.lower() == "x" else ("submitted" if mark == "_" else "open")
            title = m.group("title").strip()
            current = {
                "id": item_id,
                "title": title,
                "mark": f"[{mark}]",
                "status": status,
                "depends_on": [],
                "owned_paths": [],
                "oracle": "",
            }
            dm = DEPENDS_RE.search(title)
            if dm:
                current["depends_on"] = _parse_list_field(dm.group(1))
            om = OWNED_RE.search(title)
            if om:
                current["owned_paths"] = _parse_list_field(om.group(1))
            orm = ORACLE_RE.search(title)
            if orm:
                current["oracle"] = orm.group(1).strip().strip("`")
            continue

        if current is not None and line.startswith((" ", "\t")):
            dm = DEPENDS_RE.search(line)
            if dm:
                for dep in _parse_list_field(dm.group(1)):
                    if dep not in current["depends_on"]:
                        current["depends_on"].append(dep)
            om = OWNED_RE.search(line)
            if om:
                for p in _parse_list_field(om.group(1)):
                    if p not in current["owned_paths"]:
                        current["owned_paths"].append(p)
            orm = ORACLE_RE.search(line)
            if orm and not current["oracle"]:
                current["oracle"] = orm.group(1).strip().strip("`")

    if current is not None:
        nodes.append(current)

    for node in nodes:
        for dep in node["depends_on"]:
            edges.append({"from": dep, "to": node["id"], "edge_type": "depends_on"})

    return {"schema": "b3ehive.harbor_dag.v1", "nodes": nodes, "edges": edges}


def _storage_prompt_payload(task_id: str) -> Dict[str, Any]:
    return {
        "action_required": "ask_user_harbor_storage",
        "task_id": task_id,
        "harbor_default": "on",
        "options": [
            {"id": "local", "label": "Local standalone directory (e.g. ./harbor/<task_id>)"},
            {"id": "cf", "label": "Cloudflare R2 cold storage (e.g. r2://<bucket>/harbor/<task_id>)"},
            {"id": "ssh", "label": "Remote SSH cold storage (e.g. user@host:/data/harbor/<task_id>)"},
            {"id": "off", "label": "Disable Harbor recording for this task (B3_HARBOR=off)"},
        ],
        "prompt_en": (
            f"Harbor normative recording is ON by default for task '{task_id}'. "
            "Where should this task's Harbor archive be cold-stored? "
            "Choose: [local] local directory, [cf] Cloudflare R2, [ssh] remote SSH path, or [off] disable."
        ),
        "prompt_zh": (
            f"独立任务 '{task_id}' 默认开启规范 Harbor 记录。"
            "请选择本次任务 Harbor 的冷存位置：[local] 本机独立目录 / [cf] Cloudflare R2 / [ssh] 其他 SSH 位置 / [off] 本次关闭。"
        ),
    }


def _ensure_standalone_dir(harbor_dir: pathlib.Path) -> None:
    resolved = harbor_dir.resolve()
    if (resolved / ".git").exists():
        raise ValueError(
            f"Harbor directory '{harbor_dir}' is a Git repository root; Rule 1 requires an independent directory "
            "(e.g. ./harbor/<task_id> or ../.harbor/<task_id>)."
        )
    if resolved.name in ("src", "lib", "include", "tests", "app") and (resolved.parent / ".git").exists():
        raise ValueError(
            f"Harbor directory '{harbor_dir}' points inside source folder '{resolved.name}'; "
            "Rule 1 requires an independent directory."
        )


# =============================================================================
# Subcommand 0 & 1: prompt-storage / init
# =============================================================================

def cmd_prompt_storage(args: argparse.Namespace) -> int:
    payload = _storage_prompt_payload(args.task_id)
    if args.interactive and sys.stdin.isatty():
        print(payload["prompt_en"])
        print("  1) local  - Local standalone directory")
        print("  2) cf     - Cloudflare R2 (r2://<bucket>/<prefix>)")
        print("  3) ssh    - Remote SSH cold storage (user@host:/path)")
        print("  4) off    - Disable Harbor for this task")
        choice = input("Select [1-4, default 1]: ").strip().lower() or "1"
        mapping = {"1": "local", "local": "local", "2": "cf", "cf": "cf", "3": "ssh", "ssh": "ssh", "4": "off", "off": "off"}
        storage = mapping.get(choice, "local")
        dest = ""
        if storage == "local":
            dest = input(f"Local path [./harbor/{args.task_id}]: ").strip() or f"./harbor/{args.task_id}"
        elif storage == "cf":
            dest = input(f"Cloudflare R2 URI [r2://b3ehive-harbor/{args.task_id}]: ").strip() or f"r2://b3ehive-harbor/{args.task_id}"
        elif storage == "ssh":
            dest = input(f"SSH destination (user@host:/path): ").strip()
        print(json.dumps({"task_id": args.task_id, "storage": storage, "destination": dest}, indent=2, ensure_ascii=False))
        return 0
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    task_id = _safe_id(args.task_id)
    env_enabled = _harbor_env_enabled()

    storage = (args.storage or os.environ.get("B3_HARBOR_STORAGE", "")).strip().lower()
    dest = (args.dest or os.environ.get("B3_HARBOR_DEST", "")).strip()

    if args.disabled or not env_enabled or storage == "off":
        receipt = {
            "schema": SCHEMA_VERSION,
            "enabled": False,
            "task_id": task_id,
            "storage": {"target": "off", "destination": ""},
            "created_at_utc": _utc_now(),
        }
        if args.harbor_dir:
            hdir = pathlib.Path(args.harbor_dir)
            _write_json(hdir / "harbor_manifest.json", receipt)
        print(json.dumps(receipt, indent=2, ensure_ascii=False))
        return 0

    if not storage:
        if args.interactive and sys.stdin.isatty():
            print(_storage_prompt_payload(task_id)["prompt_en"])
            choice = input("Storage target [local/cf/ssh/off, default local]: ").strip().lower() or "local"
            storage = choice
            if storage == "off":
                return cmd_init(argparse.Namespace(**{**vars(args), "storage": "off", "disabled": True}))
            if not dest:
                dest = input(f"Destination for {storage}: ").strip()
        else:
            # Rule 0 fail-closed: every independent task must ask the user where to store Harbor
            print(json.dumps(_storage_prompt_payload(task_id), indent=2, ensure_ascii=False))
            print(
                "ERROR: Harbor storage target is not set for this task. Ask the user to choose "
                "local / cf / ssh / off and pass --storage <target> [--dest <location>].",
                file=sys.stderr,
            )
            return 3

    if storage not in ("local", "cf", "ssh"):
        print(f"ERROR: invalid --storage '{storage}' (expected local|cf|ssh|off)", file=sys.stderr)
        return 2

    if storage in ("cf", "ssh") and not dest:
        print(f"ERROR: --storage {storage} requires --dest (e.g. r2://bucket/prefix or user@host:/path)", file=sys.stderr)
        return 2
    if storage == "cf" and not (dest.startswith("r2://") or dest.startswith("s3://")):
        print("ERROR: --storage cf requires --dest starting with r2:// or s3://", file=sys.stderr)
        return 2
    if storage == "ssh" and ":" not in dest:
        print("ERROR: --storage ssh requires --dest in user@host:/remote/path format", file=sys.stderr)
        return 2

    harbor_dir = pathlib.Path(args.harbor_dir)
    try:
        _ensure_standalone_dir(harbor_dir)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if not dest and storage == "local":
        dest = str(harbor_dir.resolve())

    for sub in ("blueprint", "blueprint/specs", "rawsessions", "items", "capsules"):
        (harbor_dir / sub).mkdir(parents=True, exist_ok=True)

    # Rule 2: Freeze verbatim original blueprint + parse DAG + record raw prompt
    orig_bp_path = harbor_dir / "blueprint" / "original_blueprint.md"
    orig_bp_sha = ""
    dag: Dict[str, Any] = {"schema": "b3ehive.harbor_dag.v1", "nodes": [], "edges": []}

    if args.blueprint:
        src_bp = pathlib.Path(args.blueprint)
        if not src_bp.is_file():
            print(f"ERROR: blueprint file not found: {src_bp}", file=sys.stderr)
            return 2
        raw_bp = src_bp.read_bytes()
        orig_bp_path.write_bytes(raw_bp)
        orig_bp_sha = _sha256_bytes(raw_bp)
        dag = parse_blueprint_markdown(raw_bp.decode("utf-8", errors="replace"))
    elif args.dag_json:
        dag = _read_json(pathlib.Path(args.dag_json))
        rendered_lines = [f"# Original Blueprint ({task_id})", ""]
        for node in dag.get("nodes", []):
            deps = ", ".join(node.get("depends_on", []))
            dep_str = f" | depends_on: {deps}" if deps else ""
            rendered_lines.append(f"- [ ] `{node['id']}`: {node.get('title', node['id'])}{dep_str}")
        raw_bp = ("\n".join(rendered_lines) + "\n").encode("utf-8")
        orig_bp_path.write_bytes(raw_bp)
        orig_bp_sha = _sha256_bytes(raw_bp)
    else:
        raw_bp = f"# Original Blueprint ({task_id})\n".encode("utf-8")
        orig_bp_path.write_bytes(raw_bp)
        orig_bp_sha = _sha256_bytes(raw_bp)

    if args.dag_json and args.blueprint:
        dag = _read_json(pathlib.Path(args.dag_json))

    _write_json(harbor_dir / "blueprint" / "dag.json", dag)
    dag_sha = _sha256_file(harbor_dir / "blueprint" / "dag.json")

    prompt_text = ""
    if args.prompt_file:
        prompt_text = pathlib.Path(args.prompt_file).read_text(encoding="utf-8")
    elif args.prompt:
        prompt_text = args.prompt
    (harbor_dir / "blueprint" / "raw_prompt.md").write_text(prompt_text.strip() + "\n", encoding="utf-8")

    copied_specs: List[str] = []
    for sp in args.spec or []:
        sp_path = pathlib.Path(sp)
        if sp_path.is_file():
            dst = harbor_dir / "blueprint" / "specs" / sp_path.name
            shutil.copy2(sp_path, dst)
            copied_specs.append(f"blueprint/specs/{sp_path.name}")

    # Touch rawsessions index
    idx_file = harbor_dir / "rawsessions" / "index.jsonl"
    if not idx_file.exists():
        idx_file.write_text("", encoding="utf-8")

    manifest = {
        "schema": SCHEMA_VERSION,
        "atif_version": ATIF_VERSION,
        "enabled": True,
        "task_id": task_id,
        "domain": args.domain or "general",
        "created_at_utc": _utc_now(),
        "harbor_dir": str(harbor_dir.resolve()),
        "storage": {
            "target": storage,
            "destination": dest,
            "ask_confirmed": True,
        },
        "blueprint": {
            "original_relpath": "blueprint/original_blueprint.md",
            "original_sha256": orig_bp_sha,
            "dag_relpath": "blueprint/dag.json",
            "dag_sha256": dag_sha,
            "node_count": len(dag.get("nodes", [])),
            "specs": copied_specs,
        },
        "materialized_at_utc": None,
        "capsule_count": 0,
        "holes_detected": 0,
        "holes_completed": 0,
    }
    _write_json(harbor_dir / "harbor_manifest.json", manifest)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 2: record-session (verbatim raw sessions + lossless ATIF v2)
# =============================================================================

def _try_parse_json_value(val: Any) -> Any:
    """Decode JSON-encoded scalar/container strings (e.g. Antigravity tool args)."""
    if isinstance(val, str):
        s = val.strip()
        if (
            (s.startswith('"') and s.endswith('"'))
            or (s.startswith("{") and s.endswith("}"))
            or (s.startswith("[") and s.endswith("]"))
        ):
            try:
                return json.loads(s)
            except Exception:
                return val
    return val


def _normalize_tool_calls(raw_tcs: Any, step_num: int) -> List[Dict[str, Any]]:
    if not isinstance(raw_tcs, list):
        return []
    out: List[Dict[str, Any]] = []
    for idx_tc, tc in enumerate(raw_tcs, 1):
        if not isinstance(tc, dict):
            continue
        fn_block = tc.get("function") if isinstance(tc.get("function"), dict) else {}
        cid = str(tc.get("tool_call_id") or tc.get("id") or tc.get("call_id") or f"call_{step_num}_{idx_tc}")
        fname = str(tc.get("function_name") or tc.get("name") or fn_block.get("name") or "tool")
        raw_args = tc.get("arguments") if "arguments" in tc else (tc.get("args") if "args" in tc else fn_block.get("arguments"))
        if isinstance(raw_args, str):
            parsed = _try_parse_json_value(raw_args)
            args_dict = parsed if isinstance(parsed, dict) else ({"raw": raw_args} if raw_args else {})
        elif isinstance(raw_args, dict):
            args_dict = {str(k): _try_parse_json_value(v) for k, v in raw_args.items()}
        else:
            args_dict = {}
        out.append({
            "tool_call_id": cid,
            "function_name": fname,
            "arguments": args_dict,
        })
    return out


def _normalize_atif_source(raw: str) -> str:
    low = (raw or "").strip().lower()
    if low in ("system", "sys"):
        return "system"
    if low in ("user", "human"):
        return "user"
    if low in ("system_reconstructor",):
        return "system_reconstructor"
    return "agent"


def _build_atif_v2(
    session_id: str,
    parent_session_id: Optional[str],
    agent_role: str,
    model: str,
    platform_name: str,
    item_id: Optional[str],
    raw_events: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Losslessly normalize raw transcripts (Antigravity, ACP, Codex, OpenAI/generic)
    into post-training-ready ATIF v2:
      - Preserves original `created_at`/`timestamp`
      - Normalizes `source` to {system, user, agent}
      - Preserves `thinking`/`reasoning_content` -> `reasoning_content`
      - Normalizes `tool_calls` -> [{tool_call_id, function_name, arguments: dict}]
      - Pairs tool outputs (Antigravity `type: GENERIC`, OpenAI `role: tool`, Codex
        `function_call_output`) into preceding agent step's `observation.results`
      - Aggregates prompt / completion / cached tokens into step `metrics` & `final_metrics`
    """
    steps: List[Dict[str, Any]] = []
    total_prompt_tokens = 0
    total_completion_tokens = 0
    total_cached_tokens = 0
    pending_call_ids: List[str] = []
    last_agent_step_idx: Optional[int] = None

    def _attach_tool_result(content_text: str, explicit_call_id: Optional[str] = None) -> bool:
        if last_agent_step_idx is None:
            return False
        call_id = explicit_call_id
        if call_id and call_id in pending_call_ids:
            pending_call_ids.remove(call_id)
        elif not call_id and pending_call_ids:
            call_id = pending_call_ids.pop(0)
        if not call_id:
            return False
        obs = steps[last_agent_step_idx].setdefault("observation", {"results": []})
        obs.setdefault("results", []).append({"source_call_id": call_id, "content": content_text})
        return True

    def _base_prov() -> Dict[str, Any]:
        return {
            "raw_session_id": session_id,
            "parent_session_id": parent_session_id,
            "agent_role": agent_role,
            "item_id": item_id,
            "origin": "direct_execution",
        }

    for ev in raw_events:
        if not isinstance(ev, dict):
            continue
        ts = str(ev.get("created_at") or ev.get("timestamp") or _utc_now())
        ev_type = str(ev.get("type") or "").strip()
        ev_type_upper = ev_type.upper()

        # 1. Codex rollout JSONL (`type == "response_item"`)
        if ev_type == "response_item" and isinstance(ev.get("payload"), dict):
            pl = ev["payload"]
            ptype = str(pl.get("type") or "")
            if ptype == "function_call":
                tc_list = _normalize_tool_calls([pl], len(steps) + 1)
                step: Dict[str, Any] = {
                    "step_id": len(steps) + 1,
                    "timestamp": ts,
                    "source": "agent",
                    "model_name": model or "unspecified",
                    "message": "",
                    "tool_calls": tc_list,
                    "provenance": _base_prov(),
                }
                steps.append(step)
                last_agent_step_idx = len(steps) - 1
                pending_call_ids = [tc["tool_call_id"] for tc in tc_list]
                continue
            if ptype == "function_call_output":
                out_txt = str(pl.get("output") or "")
                cid = str(pl.get("call_id") or "") or None
                if _attach_tool_result(out_txt, explicit_call_id=cid):
                    continue
            if ptype == "reasoning":
                summary_parts = []
                for item in pl.get("summary") or []:
                    if isinstance(item, dict) and item.get("text"):
                        summary_parts.append(str(item["text"]))
                rtxt = "\n".join(summary_parts).strip()
                if rtxt:
                    steps.append({
                        "step_id": len(steps) + 1,
                        "timestamp": ts,
                        "source": "agent",
                        "model_name": model or "unspecified",
                        "reasoning_content": rtxt,
                        "message": "",
                        "provenance": _base_prov(),
                    })
                continue
            if ptype == "message":
                src = _normalize_atif_source(str(pl.get("role") or "agent"))
                parts = []
                for item in pl.get("content") or []:
                    if isinstance(item, dict) and item.get("text"):
                        parts.append(str(item["text"]))
                    elif isinstance(item, str):
                        parts.append(item)
                steps.append({
                    "step_id": len(steps) + 1,
                    "timestamp": ts,
                    "source": src,
                    "message": "\n".join(parts),
                    "provenance": _base_prov(),
                })
                last_agent_step_idx = None
                pending_call_ids = []
                continue
            continue

        # 2. Antigravity tool observation step (`type == "GENERIC"`) or OpenAI `role == "tool"`
        raw_role = str(ev.get("source") or ev.get("role") or "agent")
        msg = str(ev.get("message") if ev.get("message") is not None else (ev.get("content") if ev.get("content") is not None else (ev.get("text") or "")))
        if ev_type_upper == "GENERIC" and _attach_tool_result(msg):
            continue
        if raw_role.strip().lower() == "tool":
            cid = str(ev.get("tool_call_id") or "") or None
            if _attach_tool_result(msg, explicit_call_id=cid):
                continue

        src = _normalize_atif_source(raw_role)
        metrics_in = ev.get("metrics") if isinstance(ev.get("metrics"), dict) else {}
        p_tok = int(metrics_in.get("prompt_tokens") or ev.get("input_tokens") or ev.get("prompt_tokens") or 0)
        c_tok = int(metrics_in.get("completion_tokens") or ev.get("output_tokens") or ev.get("completion_tokens") or 0)
        cache_tok = int(metrics_in.get("cached_tokens") or ev.get("cache_read_tokens") or ev.get("cached_tokens") or 0)
        total_prompt_tokens += p_tok
        total_completion_tokens += c_tok
        total_cached_tokens += cache_tok

        step = {
            "step_id": len(steps) + 1,
            "timestamp": ts,
            "source": src,
            "message": msg,
            "provenance": _base_prov(),
        }
        if src == "agent":
            step_model = str(ev.get("model") or ev.get("model_name") or model or "unspecified")
            if step_model:
                step["model_name"] = step_model
            reasoning = str(ev.get("reasoning_content") or ev.get("thinking") or "").strip()
            if reasoning:
                step["reasoning_content"] = reasoning

        norm_tcs = _normalize_tool_calls(ev.get("tool_calls"), len(steps) + 1)
        if norm_tcs:
            step["tool_calls"] = norm_tcs
            last_agent_step_idx = len(steps)
            pending_call_ids = [tc["tool_call_id"] for tc in norm_tcs]
        elif src != "agent":
            last_agent_step_idx = None
            pending_call_ids = []

        if ev.get("observation") is not None:
            step["observation"] = ev["observation"]

        step_metrics: Dict[str, Any] = dict(metrics_in)
        if p_tok:
            step_metrics["prompt_tokens"] = p_tok
        if c_tok:
            step_metrics["completion_tokens"] = c_tok
        if cache_tok:
            step_metrics["cached_tokens"] = cache_tok
        if step_metrics:
            step["metrics"] = step_metrics

        steps.append(step)

    return {
        "schema_version": ATIF_VERSION,
        "session_id": session_id,
        "parent_session_id": parent_session_id,
        "agent": {
            "name": agent_role,
            "version": "3.5.1",
            "model_name": model or "unspecified",
            "platform": platform_name or "b3ehive",
        },
        "item_id": item_id,
        "steps": steps,
        "final_metrics": {
            "total_steps": len(steps),
            "total_prompt_tokens": total_prompt_tokens,
            "total_completion_tokens": total_completion_tokens,
            "total_cached_tokens": total_cached_tokens,
        },
    }


def cmd_record_session(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    manifest = _read_json(harbor_dir / "harbor_manifest.json")
    if not manifest.get("enabled", True):
        print(json.dumps({"status": "skipped_disabled"}))
        return 0

    sid = _safe_id(args.session_id)
    sdir = harbor_dir / "rawsessions" / sid
    if (sdir / "raw_transcript.jsonl").exists():
        print(f"ERROR: session_id '{sid}' already recorded; rawsessions are append-only and immutable", file=sys.stderr)
        return 1
    sdir.mkdir(parents=True, exist_ok=True)

    raw_events: List[Dict[str, Any]] = []
    raw_dest = sdir / "raw_transcript.jsonl"

    if args.transcript:
        src = pathlib.Path(args.transcript)
        if not src.is_file():
            print(f"ERROR: transcript file not found: {src}", file=sys.stderr)
            return 2
        content = src.read_text(encoding="utf-8", errors="replace")
        # Preserve raw lines verbatim; if plain text, wrap each non-empty line as a raw JSONL event
        parsed_ok = True
        for line in content.splitlines():
            s = line.strip()
            if not s:
                continue
            try:
                obj = json.loads(s)
                if isinstance(obj, dict):
                    raw_events.append(obj)
                else:
                    raw_events.append({"role": "raw", "content": str(obj)})
            except json.JSONDecodeError:
                parsed_ok = False
                break
        if parsed_ok and raw_events:
            raw_dest.write_text(content if content.endswith("\n") else content + "\n", encoding="utf-8")
        else:
            raw_events = [{"role": args.agent_role, "timestamp": _utc_now(), "content": content}]
            raw_dest.write_text(json.dumps(raw_events[0], ensure_ascii=False) + "\n", encoding="utf-8")
    elif args.events_json:
        loaded = _read_json(pathlib.Path(args.events_json))
        raw_events = loaded if isinstance(loaded, list) else loaded.get("events", [])
        raw_dest.write_text(
            "\n".join(json.dumps(e, ensure_ascii=False) for e in raw_events) + ("\n" if raw_events else ""),
            encoding="utf-8",
        )
    else:
        raw_events = [{"role": args.agent_role, "timestamp": _utc_now(), "content": args.summary or ""}]
        raw_dest.write_text(json.dumps(raw_events[0], ensure_ascii=False) + "\n", encoding="utf-8")

    raw_sha = _sha256_file(raw_dest)
    atif = _build_atif_v2(
        session_id=sid,
        parent_session_id=_safe_id(args.parent_session_id) if args.parent_session_id else None,
        agent_role=args.agent_role,
        model=args.model or "",
        platform_name=args.platform or "b3ehive",
        item_id=args.item_id or None,
        raw_events=raw_events,
    )
    _write_json(sdir / "atif_v2.json", atif)

    meta = {
        "session_id": sid,
        "parent_session_id": _safe_id(args.parent_session_id) if args.parent_session_id else None,
        "agent_role": args.agent_role,
        "model": args.model or "unspecified",
        "platform": args.platform or "b3ehive",
        "item_id": args.item_id or None,
        "recorded_at_utc": _utc_now(),
        "step_count": len(raw_events),
        "raw_transcript_relpath": f"rawsessions/{sid}/raw_transcript.jsonl",
        "raw_transcript_sha256": raw_sha,
        "atif_relpath": f"rawsessions/{sid}/atif_v2.json",
    }
    _write_json(sdir / "meta.json", meta)
    _append_jsonl(harbor_dir / "rawsessions" / "index.jsonl", meta)
    print(json.dumps(meta, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 3: record-item (agents / subagents -> specific blueprint item)
# =============================================================================

def cmd_record_item(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    manifest = _read_json(harbor_dir / "harbor_manifest.json")
    if not manifest.get("enabled", True):
        print(json.dumps({"status": "skipped_disabled"}))
        return 0

    item_id = args.item_id.strip()
    idir = harbor_dir / "items" / _safe_id(item_id)
    (idir / "receipts").mkdir(parents=True, exist_ok=True)

    receipt_records: List[Dict[str, str]] = []
    for rp in args.receipt or []:
        src = pathlib.Path(rp)
        if src.is_file():
            dst = idir / "receipts" / src.name
            shutil.copy2(src, dst)
            receipt_records.append({
                "name": src.name,
                "relpath": f"items/{_safe_id(item_id)}/receipts/{src.name}",
                "sha256": _sha256_file(dst),
            })

    # Optional workspace snapshot copy (kept inside items/<id>/workspace_snapshot for clean capsule build)
    workspace_snap_rel = ""
    if args.workspace_dir:
        wsrc = pathlib.Path(args.workspace_dir)
        if wsrc.is_dir():
            wdst = idir / "workspace_snapshot"
            if wdst.exists():
                shutil.rmtree(wdst)
            shutil.copytree(wsrc, wdst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".lake"))
            workspace_snap_rel = f"items/{_safe_id(item_id)}/workspace_snapshot"

    # Optional solution artifact copy
    solution_rel = ""
    if args.solution_file:
        ssrc = pathlib.Path(args.solution_file)
        if ssrc.is_file():
            sdir = idir / "solution_artifact"
            sdir.mkdir(parents=True, exist_ok=True)
            sdst = sdir / ssrc.name
            shutil.copy2(ssrc, sdst)
            solution_rel = f"items/{_safe_id(item_id)}/solution_artifact/{ssrc.name}"

    # Optional test script copy
    test_script_rel = ""
    if args.test_script:
        tsrc = pathlib.Path(args.test_script)
        if tsrc.is_file():
            tdir = idir / "test_artifact"
            tdir.mkdir(parents=True, exist_ok=True)
            tdst = tdir / tsrc.name
            shutil.copy2(tsrc, tdst)
            test_script_rel = f"items/{_safe_id(item_id)}/test_artifact/{tsrc.name}"

    # Optional custom buildable Dockerfile copy
    dockerfile_rel = ""
    if getattr(args, "dockerfile_file", ""):
        dsrc = pathlib.Path(args.dockerfile_file)
        if dsrc.is_file():
            ddir = idir / "env_artifact"
            ddir.mkdir(parents=True, exist_ok=True)
            ddst = ddir / "Dockerfile"
            shutil.copy2(dsrc, ddst)
            dockerfile_rel = f"items/{_safe_id(item_id)}/env_artifact/Dockerfile"

    instr_text = ""
    if args.instruction_file:
        instr_text = pathlib.Path(args.instruction_file).read_text(encoding="utf-8")
    elif args.instruction:
        instr_text = args.instruction

    inspirations: List[Dict[str, Any]] = []
    if args.inspiration_json:
        loaded = _read_json(pathlib.Path(args.inspiration_json))
        inspirations = loaded if isinstance(loaded, list) else loaded.get("inspirations", [])
    _write_json(idir / "inspiration_links.json", {"item_id": item_id, "inspirations": inspirations})

    execution = {
        "schema": "b3ehive.harbor_item_exec.v1",
        "item_id": item_id,
        "status": args.status,
        "language": args.language or "generic",
        "task_kind": getattr(args, "task_kind", "") or "default",
        "docker_image": args.docker_image or "ubuntu:24.04",
        "dockerfile_relpath": dockerfile_rel,
        "cpus": int(getattr(args, "cpus", 2) or 2),
        "memory": getattr(args, "memory", "4G") or "4G",
        "storage_size": getattr(args, "storage_size", "10G") or "10G",
        "timeout_sec": int(args.timeout_sec),
        "verifier_timeout_sec": int(getattr(args, "verifier_timeout_sec", 300) or 300),
        "agent_sessions": [_safe_id(s) for s in (args.agent_session or [])],
        "subagent_sessions": [_safe_id(s) for s in (args.subagent_session or [])],
        "instruction": instr_text,
        "workspace_snapshot_relpath": workspace_snap_rel,
        "solution_relpath": solution_rel,
        "solve_command": args.solve_cmd or "",
        "oracle_command": args.oracle_cmd or "",
        "test_script_relpath": test_script_rel,
        "oracle_exit": int(args.oracle_exit),
        "reward": float(args.reward),
        "receipts": receipt_records,
        "inspiration_count": len(inspirations),
        "recorded_at_utc": _utc_now(),
    }
    _write_json(idir / "execution.json", execution)
    print(json.dumps(execution, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 4a: audit-holes (DAG task-hole detection)
# =============================================================================

def _transitive_ancestors(node_id: str, parents_map: Dict[str, List[str]]) -> Set[str]:
    visited: Set[str] = set()
    stack = list(parents_map.get(node_id, []))
    while stack:
        cur = stack.pop()
        if cur in visited:
            continue
        visited.add(cur)
        stack.extend(parents_map.get(cur, []))
    return visited


def audit_dag_holes(harbor_dir: pathlib.Path) -> Dict[str, Any]:
    dag = _read_json(harbor_dir / "blueprint" / "dag.json")
    nodes = {n["id"]: n for n in dag.get("nodes", [])}
    parents_map: Dict[str, List[str]] = {nid: list(n.get("depends_on", [])) for nid, n in nodes.items()}

    sessions = _read_jsonl(harbor_dir / "rawsessions" / "index.jsonl")
    sessions_by_id = {s["session_id"]: s for s in sessions}
    sessions_by_item: Dict[str, List[str]] = {}
    for s in sessions:
        iid = s.get("item_id")
        if iid:
            sessions_by_item.setdefault(iid, []).append(s["session_id"])

    items_exec: Dict[str, Dict[str, Any]] = {}
    items_insp: Dict[str, List[Dict[str, Any]]] = {}
    items_root = harbor_dir / "items"
    if items_root.is_dir():
        for child in sorted(items_root.iterdir()):
            ef = child / "execution.json"
            if ef.is_file():
                ex = _read_json(ef)
                items_exec[ex["item_id"]] = ex
            inf = child / "inspiration_links.json"
            if inf.is_file():
                idata = _read_json(inf)
                items_insp[idata["item_id"]] = list(idata.get("inspirations", []))

    holes: List[Dict[str, Any]] = []
    hole_idx = 1

    def add_hole(hole_type: str, item_id: str, detail: str, recommended_action: str, extra: Optional[Dict[str, Any]] = None) -> None:
        nonlocal hole_idx
        entry: Dict[str, Any] = {
            "hole_id": f"HOLE-{hole_idx:04d}",
            "hole_type": hole_type,
            "item_id": item_id,
            "detail": detail,
            "recommended_action": recommended_action,
        }
        if extra:
            entry.update(extra)
        holes.append(entry)
        hole_idx += 1

    all_item_ids = list(nodes.keys()) + [iid for iid in items_exec if iid not in nodes]
    referenced_sessions: Set[str] = set()

    for iid in all_item_ids:
        ex = items_exec.get(iid)
        linked_sids = list(sessions_by_item.get(iid, []))
        if ex:
            for s in ex.get("agent_sessions", []) + ex.get("subagent_sessions", []):
                if s not in linked_sids:
                    linked_sids.append(s)
        referenced_sessions.update(linked_sids)

        # 1. Missing item session (hollow DAG node)
        if not linked_sids:
            add_hole(
                "missing_item_session",
                iid,
                f"Blueprint item '{iid}' has zero recorded agent/subagent sessions.",
                "backfill_from_session_or_diff",
            )

        # 2. Unmet dependency capsule / ancestor hole
        for dep in parents_map.get(iid, []):
            if dep not in items_exec and dep not in sessions_by_item:
                add_hole(
                    "unmet_dependency_capsule",
                    iid,
                    f"Declared ancestor '{dep}' of '{iid}' has no recorded execution or session.",
                    "synthesize_bridge_capsule",
                    {"missing_dependency": dep},
                )

        # 3. Cross-branch / external inspiration hole (e.g. b3e-math lemma from another branch)
        ancestors = _transitive_ancestors(iid, parents_map)
        for insp in items_insp.get(iid, []):
            src_item = insp.get("source_item_id")
            src_sess = insp.get("source_session_id")
            if src_sess:
                referenced_sessions.add(_safe_id(src_sess))
            outside_dag = (src_item and src_item != iid and src_item not in ancestors) or (
                not src_item and bool(src_sess or insp.get("source_path"))
            )
            if outside_dag:
                add_hole(
                    "cross_branch_inspiration",
                    iid,
                    (
                        f"Item '{iid}' relied on inspiration from outside its DAG ancestor closure "
                        f"(source_type={insp.get('source_type', 'external')}, source_item={src_item}, "
                        f"source_session={src_sess}, source_path={insp.get('source_path')})."
                    ),
                    "graft_inspiration_context",
                    {"inspiration": insp},
                )

        # 4. Missing replay surface
        has_oracle = bool((ex and (ex.get("oracle_command") or ex.get("test_script_relpath"))) or (iid in nodes and nodes[iid].get("oracle")))
        has_solution = bool(ex and (ex.get("solution_relpath") or ex.get("solve_command")))
        if not has_oracle or not has_solution:
            missing_parts = []
            if not has_oracle:
                missing_parts.append("tests/oracle")
            if not has_solution:
                missing_parts.append("solution/solve.sh")
            add_hole(
                "missing_replay_surface",
                iid,
                f"Item '{iid}' is missing standalone Harbor replay surfaces: {', '.join(missing_parts)}.",
                "synthesize_replay_scaffold",
                {"missing_surfaces": missing_parts},
            )

    # 5. Orphan raw sessions (not attached to any item or inspiration link)
    for sid, smeta in sessions_by_id.items():
        if sid not in referenced_sessions and not smeta.get("item_id"):
            add_hole(
                "orphan_session",
                "UNATTACHED",
                f"Raw session '{sid}' ({smeta.get('agent_role')}) is not linked to any blueprint item.",
                "attach_orphan_session",
                {"orphan_session_id": sid},
            )

    report = {
        "schema": "b3ehive.harbor_holes.v1",
        "audited_at_utc": _utc_now(),
        "dag_node_count": len(nodes),
        "recorded_item_count": len(items_exec),
        "raw_session_count": len(sessions),
        "hole_count": len(holes),
        "holes": holes,
    }
    _write_json(harbor_dir / "dag_holes_report.json", report)
    return report


def cmd_audit_holes(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    report = audit_dag_holes(harbor_dir)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 4b: materialize (Harbor capsule generation + DAG-hole completion)
# =============================================================================

def _toml_str(val: str) -> str:
    escaped = val.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'


def _toml_list(items: Sequence[str]) -> str:
    return "[" + ", ".join(_toml_str(x) for x in items) + "]"


def _compute_harbor_sha256sums(harbor_dir: pathlib.Path) -> str:
    lines: List[str] = []
    for path in sorted(harbor_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(harbor_dir).as_posix()
        if rel in ("SHA256SUMS", "archive_receipt.json", "harbor_manifest.json"):
            continue
        lines.append(f"{_sha256_file(path)}  {rel}")
    content = "\n".join(lines) + ("\n" if lines else "")
    sums_path = harbor_dir / "SHA256SUMS"
    sums_path.write_text(content, encoding="utf-8")
    return _sha256_bytes(content.encode("utf-8"))


def cmd_materialize(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    manifest_path = harbor_dir / "harbor_manifest.json"
    manifest = _read_json(manifest_path)
    if not manifest.get("enabled", True):
        print(json.dumps({"status": "skipped_disabled"}))
        return 0

    complete_holes = not args.no_complete_holes
    holes_report = audit_dag_holes(harbor_dir)
    dag = _read_json(harbor_dir / "blueprint" / "dag.json")
    nodes = {n["id"]: dict(n) for n in dag.get("nodes", [])}
    augmented_edges = list(dag.get("edges", []))

    sessions_index = {s["session_id"]: s for s in _read_jsonl(harbor_dir / "rawsessions" / "index.jsonl")}

    items_exec: Dict[str, Dict[str, Any]] = {}
    items_insp: Dict[str, List[Dict[str, Any]]] = {}
    if (harbor_dir / "items").is_dir():
        for child in sorted((harbor_dir / "items").iterdir()):
            if (child / "execution.json").is_file():
                ex = _read_json(child / "execution.json")
                items_exec[ex["item_id"]] = ex
            if (child / "inspiration_links.json").is_file():
                inf = _read_json(child / "inspiration_links.json")
                items_insp[inf["item_id"]] = list(inf.get("inspirations", []))

    all_item_ids: List[str] = list(nodes.keys()) + [iid for iid in items_exec if iid not in nodes]
    holes_by_item: Dict[str, List[Dict[str, Any]]] = {}
    for h in holes_report["holes"]:
        holes_by_item.setdefault(h["item_id"], []).append(h)

    caps_root = harbor_dir / "capsules"
    if caps_root.exists():
        shutil.rmtree(caps_root)
    caps_root.mkdir(parents=True, exist_ok=True)

    instances_rows: List[Dict[str, Any]] = []
    metadata_rows: List[Dict[str, Any]] = []
    holes_completed_count = 0
    synthetic_nodes_added: List[str] = []

    # Synthesize bridge nodes for missing dependencies when completing holes
    if complete_holes:
        for h in holes_report["holes"]:
            if h["hole_type"] == "unmet_dependency_capsule":
                dep_id = h.get("missing_dependency")
                if dep_id and dep_id not in all_item_ids:
                    all_item_ids.insert(0, dep_id)
                    nodes[dep_id] = {
                        "id": dep_id,
                        "title": f"Reconstructed prerequisite bridge for {h['item_id']}",
                        "mark": "[x]",
                        "status": "reconstructed",
                        "depends_on": [],
                        "owned_paths": [],
                        "oracle": "",
                        "synthetic_bridge": True,
                    }
                    synthetic_nodes_added.append(dep_id)

    for iid in all_item_ids:
        node = nodes.get(iid, {"id": iid, "title": iid, "depends_on": [], "owned_paths": [], "oracle": ""})
        ex = items_exec.get(iid, {})
        insps = items_insp.get(iid, [])
        item_holes = holes_by_item.get(iid, [])
        safe_iid = _safe_id(iid)
        cdir = caps_root / safe_iid
        for sub in ("environment", "workspace", "solution", "tests", "trajectories"):
            (cdir / sub).mkdir(parents=True, exist_ok=True)

        # Gather direct & subagent sessions
        direct_sids: List[str] = []
        for s in ex.get("agent_sessions", []) + ex.get("subagent_sessions", []):
            if s not in direct_sids:
                direct_sids.append(s)
        for sid, smeta in sessions_index.items():
            if smeta.get("item_id") == iid and sid not in direct_sids:
                direct_sids.append(sid)

        # Reconstruct DAG holes for this item
        reconstructions: List[Dict[str, Any]] = []
        grafted_context_files: List[str] = []
        grafted_steps: List[Dict[str, Any]] = []
        item_deps = list(node.get("depends_on", []))

        if complete_holes and item_holes:
            ctx_dir = cdir / "environment" / "context"
            for h in item_holes:
                htype = h["hole_type"]
                if htype == "cross_branch_inspiration":
                    insp = h.get("inspiration", {})
                    src_item = insp.get("source_item_id")
                    src_sess = _safe_id(insp["source_session_id"]) if insp.get("source_session_id") else None
                    summary = str(insp.get("summary") or "Cross-branch prerequisite insight grafted for self-contained replay.")
                    if src_item and src_item not in item_deps:
                        item_deps.append(src_item)
                        augmented_edges.append({
                            "from": src_item,
                            "to": iid,
                            "edge_type": "inspiration_graft",
                            "hole_id": h["hole_id"],
                        })
                    # Copy clean read-only context files (never solution files!)
                    ctx_dir.mkdir(parents=True, exist_ok=True)
                    copied_ctx = []
                    for cf in insp.get("context_files", []) or []:
                        cfp = pathlib.Path(cf)
                        if cfp.is_file():
                            dst = ctx_dir / cfp.name
                            shutil.copy2(cfp, dst)
                            copied_ctx.append(f"context/{cfp.name}")
                            grafted_context_files.append(f"context/{cfp.name}")
                    # Write clean prerequisite summary note (spoiler-free!)
                    note_name = f"prereq_{_safe_id(src_item or src_sess or h['hole_id'])}.md"
                    (ctx_dir / note_name).write_text(
                        f"# Reconstructed Prerequisite Reference ({h['hole_id']})\n\n"
                        f"- Origin: `{insp.get('source_type', 'cross_branch')}` "
                        f"(item=`{src_item or 'external'}`, session=`{src_sess or 'none'}`)\n"
                        f"- Prerequisite Note: {summary}\n",
                        encoding="utf-8",
                    )
                    grafted_context_files.append(f"context/{note_name}")

                    # Stitch grafted upstream discovery step into reconstructed ATIF v2 trajectory
                    raw_sha = sessions_index.get(src_sess or "", {}).get("raw_transcript_sha256", "")
                    grafted_steps.append({
                        "timestamp": _utc_now(),
                        "source": "system_reconstructor",
                        "message": f"[DAG-Hole Completion {h['hole_id']}] Grafted upstream prerequisite context: {summary}",
                        "provenance": {
                            "origin": "dag_hole_grafted_inspiration",
                            "hole_id": h["hole_id"],
                            "source_item_id": src_item,
                            "source_session_id": src_sess,
                            "source_raw_sha256": raw_sha,
                            "context_files": copied_ctx + [f"context/{note_name}"],
                        },
                    })
                    reconstructions.append({
                        "hole_id": h["hole_id"],
                        "hole_type": htype,
                        "action": "graft_inspiration_context",
                        "source_item_id": src_item,
                        "source_session_id": src_sess,
                        "grafted_context_files": copied_ctx + [f"context/{note_name}"],
                    })
                    holes_completed_count += 1
                elif htype == "missing_item_session":
                    grafted_steps.append({
                        "timestamp": _utc_now(),
                        "source": "system_reconstructor",
                        "message": f"[DAG-Hole Completion {h['hole_id']}] Synthesized replay envelope for hollow DAG node '{iid}'.",
                        "provenance": {
                            "origin": "dag_hole_synthetic_backfill",
                            "hole_id": h["hole_id"],
                        },
                    })
                    reconstructions.append({
                        "hole_id": h["hole_id"],
                        "hole_type": htype,
                        "action": "backfill_from_session_or_diff",
                    })
                    holes_completed_count += 1
                elif htype in ("unmet_dependency_capsule", "missing_replay_surface"):
                    reconstructions.append({
                        "hole_id": h["hole_id"],
                        "hole_type": htype,
                        "action": h["recommended_action"],
                    })
                    holes_completed_count += 1

        # 1. Populate workspace/ (pre-item clean starting state)
        ws_snap_rel = ex.get("workspace_snapshot_relpath", "")
        if ws_snap_rel and (harbor_dir / ws_snap_rel).is_dir():
            for child in (harbor_dir / ws_snap_rel).iterdir():
                dst = cdir / "workspace" / child.name
                if child.is_dir():
                    shutil.copytree(child, dst)
                else:
                    shutil.copy2(child, dst)
        else:
            (cdir / "workspace" / "README.txt").write_text(
                f"Workspace baseline for blueprint item {iid}.\n", encoding="utf-8"
            )

        # 2. environment/Dockerfile + env_manifest.json (ZERO tests/, ZERO solution/)
        docker_image = ex.get("docker_image") or "ubuntu:24.04"
        df_rel = ex.get("dockerfile_relpath", "")
        if df_rel and (harbor_dir / df_rel).is_file():
            df_body = (harbor_dir / df_rel).read_text(encoding="utf-8").rstrip()
            if grafted_context_files and "environment/context/" not in df_body:
                df_body += "\nCOPY environment/context/ /app/context/"
            (cdir / "environment" / "Dockerfile").write_text(df_body + "\n", encoding="utf-8")
        else:
            df_lines = [
                f"FROM {docker_image}",
                "WORKDIR /app",
                "COPY workspace/ /app/workspace/",
            ]
            if grafted_context_files:
                df_lines.append("COPY environment/context/ /app/context/")
            (cdir / "environment" / "Dockerfile").write_text("\n".join(df_lines) + "\n", encoding="utf-8")
        _write_json(cdir / "environment" / "env_manifest.json", {
            "docker_image": docker_image,
            "custom_dockerfile": bool(df_rel),
            "workspace_copied": True,
            "grafted_context_files": grafted_context_files,
            "isolates_solution_and_tests": True,
        })

        # 3. Spoiler-free instruction.md
        instr_body = ex.get("instruction") or f"Complete blueprint item `{iid}`: {node.get('title', iid)}."
        instr_lines = [
            f"# Harbor Task: `{iid}`",
            "",
            f"- **Blueprint Item**: `{iid}`",
            f"- **Language / Domain**: `{ex.get('language') or manifest.get('domain', 'general')}`",
            f"- **DAG Dependencies**: `{', '.join(item_deps) if item_deps else 'none'}`",
            "",
            "## Objective",
            "",
            instr_body.strip(),
            "",
        ]
        if grafted_context_files:
            instr_lines.extend([
                "## Reconstructed Prerequisite Context (DAG-Hole Completion)",
                "",
                "Read-only prerequisite references staged under `/app/context/` to make this task self-contained:",
                "",
            ])
            for gcf in grafted_context_files:
                instr_lines.append(f"- `/app/{gcf}`")
            instr_lines.append("")
        (cdir / "instruction.md").write_text("\n".join(instr_lines), encoding="utf-8")

        # 4. solution/solve.sh (isolated from environment/)
        sol_rel = ex.get("solution_relpath", "")
        solve_cmd = ex.get("solve_command", "")
        if sol_rel and (harbor_dir / sol_rel).is_file():
            src_sol = harbor_dir / sol_rel
            shutil.copy2(src_sol, cdir / "solution" / src_sol.name)
            default_cp = 'cp "$(dirname "$0")/' + src_sol.name + '" /app/workspace/' + src_sol.name
            solve_body = "#!/usr/bin/env bash\nset -euo pipefail\n" + (solve_cmd or default_cp) + "\n"
        elif solve_cmd:
            solve_body = f"#!/usr/bin/env bash\nset -euo pipefail\n{solve_cmd}\n"
        else:
            solve_body = (
                "#!/usr/bin/env bash\nset -euo pipefail\n"
                f"echo 'Reference solution scaffold for {iid} (see rawsessions/ for verbatim trace)'\n"
            )
        solve_sh = cdir / "solution" / "solve.sh"
        solve_sh.write_text(solve_body, encoding="utf-8")
        solve_sh.chmod(0o755)

        # 5. tests/test.sh (Harbor standard reward contract: 1/0 -> $HARBOR_REWARD_FILE)
        test_rel = ex.get("test_script_relpath", "")
        oracle_cmd = ex.get("oracle_command") or node.get("oracle") or ""
        if test_rel and (harbor_dir / test_rel).is_file():
            src_test = harbor_dir / test_rel
            shutil.copy2(src_test, cdir / "tests" / src_test.name)
            run_check = f'bash "$(dirname "$0")/{src_test.name}"' if src_test.suffix == ".sh" else f'python3 "$(dirname "$0")/{src_test.name}"'
        elif oracle_cmd:
            run_check = oracle_cmd
        else:
            run_check = "test -d /app/workspace"

        test_sh = cdir / "tests" / "test.sh"
        test_sh.write_text(
            "#!/usr/bin/env bash\n"
            "set -uo pipefail\n"
            'REWARD_FILE="${HARBOR_REWARD_FILE:-/logs/verifier/reward.txt}"\n'
            'mkdir -p "$(dirname "$REWARD_FILE")"\n'
            f"if {run_check}; then\n"
            '  echo "1" > "$REWARD_FILE"\n'
            "  exit 0\n"
            "else\n"
            '  echo "0" > "$REWARD_FILE"\n'
            "  exit 1\n"
            "fi\n",
            encoding="utf-8",
        )
        test_sh.chmod(0o755)

        # 6. task.toml (Official Harbor 1.0 sectioned schema: [metadata], [agent], [environment], [verifier])
        agent_timeout = float(ex.get("timeout_sec", 300))
        ver_timeout = float(ex.get("verifier_timeout_sec", 300))
        cpus = int(ex.get("cpus", 2) or 2)
        mem = str(ex.get("memory", "4G") or "4G")
        stg = str(ex.get("storage_size", "10G") or "10G")
        task_kind = str(ex.get("task_kind", "default") or "default")
        toml_lines = [
            'version = "1.0"',
            "",
            "[metadata]",
            f"task_id = {_toml_str(safe_iid)}",
            f"blueprint_item_id = {_toml_str(iid)}",
            f"language = {_toml_str(ex.get('language') or 'generic')}",
            f"domain = {_toml_str(manifest.get('domain', 'general'))}",
            f"task_kind = {_toml_str(task_kind)}",
            f"dag_dependencies = {_toml_list(item_deps)}",
            f"hole_reconstructed = {'true' if reconstructions else 'false'}",
            f"provenance_sessions = {_toml_list(direct_sids)}",
            "",
            "[agent]",
            f"timeout_sec = {agent_timeout}",
            "",
            "[environment]",
            "build_timeout_sec = 900.0",
            f"cpus = {cpus}",
            f"memory = {_toml_str(mem)}",
            f"storage = {_toml_str(stg)}",
            'network = "none"',
            "",
            "[verifier]",
            f"timeout_sec = {ver_timeout}",
        ]
        (cdir / "task.toml").write_text("\n".join(toml_lines) + "\n", encoding="utf-8")

        # 7. trajectories/trajectory.json (reconstructed causal ATIF v2) + hole_reconstruction.json
        stitched_steps: List[Dict[str, Any]] = []
        step_counter = 1
        traj_prompt_tokens = 0
        traj_completion_tokens = 0
        traj_cached_tokens = 0
        traj_model_name = "unspecified"
        for gs in grafted_steps:
            st = dict(gs)
            st["step_id"] = step_counter
            stitched_steps.append(st)
            step_counter += 1
        for sid in direct_sids:
            atif_path = harbor_dir / "rawsessions" / sid / "atif_v2.json"
            if atif_path.is_file():
                s_atif = _read_json(atif_path)
                s_fm = s_atif.get("final_metrics") or {}
                traj_prompt_tokens += int(s_fm.get("total_prompt_tokens", 0) or 0)
                traj_completion_tokens += int(s_fm.get("total_completion_tokens", 0) or 0)
                traj_cached_tokens += int(s_fm.get("total_cached_tokens", 0) or 0)
                if traj_model_name == "unspecified" and isinstance(s_atif.get("agent"), dict):
                    traj_model_name = str(s_atif["agent"].get("model_name") or "unspecified")
                for raw_st in s_atif.get("steps", []):
                    st = dict(raw_st)
                    st["step_id"] = step_counter
                    stitched_steps.append(st)
                    step_counter += 1

        trajectory = {
            "schema_version": ATIF_VERSION,
            "session_id": f"capsule_{safe_iid}",
            "task_id": safe_iid,
            "blueprint_item_id": iid,
            "agent": {
                "name": f"b3ehive_{safe_iid}",
                "version": "3.5.1",
                "model_name": traj_model_name,
            },
            "hole_reconstructed": bool(reconstructions),
            "raw_session_ids": direct_sids,
            "steps": stitched_steps,
            "final_metrics": {
                "total_steps": len(stitched_steps),
                "grafted_steps": len(grafted_steps),
                "total_prompt_tokens": traj_prompt_tokens,
                "total_completion_tokens": traj_completion_tokens,
                "total_cached_tokens": traj_cached_tokens,
                "reward": float(ex.get("reward", 1.0 if node.get("status") == "accepted" else 0.0)),
            },
        }
        _write_json(cdir / "trajectories" / "trajectory.json", trajectory)
        _write_json(cdir / "trajectories" / "hole_reconstruction.json", {
            "schema": "b3ehive.harbor_hole_reconstruction.v1",
            "item_id": iid,
            "hole_reconstructed": bool(reconstructions),
            "reconstructions": reconstructions,
            "raw_sessions_immutable": True,
            "original_blueprint_immutable": True,
        })

        # 8. result.json
        reward_val = float(ex.get("reward", 1.0 if node.get("status") == "accepted" else 0.0))
        _write_json(cdir / "result.json", {
            "schema": "b3ehive.harbor_result.v1",
            "task_id": safe_iid,
            "blueprint_item_id": iid,
            "status": ex.get("status") or node.get("status", "open"),
            "reward": reward_val,
            "oracle_exit": int(ex.get("oracle_exit", 0 if reward_val >= 1.0 else 1)),
            "hole_reconstructed": bool(reconstructions),
            "raw_session_ids": direct_sids,
            "receipts": ex.get("receipts", []),
        })

        instances_rows.append({
            "instance_id": safe_iid,
            "blueprint_item_id": iid,
            "capsule_relpath": f"capsules/{safe_iid}",
            "verifier_cmd": "bash /app/tests/test.sh",
            "reward": reward_val,
            "hole_reconstructed": bool(reconstructions),
        })
        metadata_rows.append({
            "task_id": safe_iid,
            "blueprint_item_id": iid,
            "language": ex.get("language") or "generic",
            "dep_graph": {"nodes": [iid], "depends_on": item_deps},
            "affected_files": node.get("owned_paths", []),
            "hole_reconstructed": bool(reconstructions),
            "reconstruction_count": len(reconstructions),
        })

    # Write augmented DAG (leaving original_blueprint.md & dag.json strictly untouched!)
    augmented_dag = {
        "schema": "b3ehive.harbor_dag_augmented.v1",
        "original_dag_sha256": manifest["blueprint"]["dag_sha256"],
        "nodes": list(nodes.values()),
        "edges": augmented_edges,
        "synthetic_nodes_added": synthetic_nodes_added,
        "holes_detected": holes_report["hole_count"],
        "holes_completed": holes_completed_count,
    }
    _write_json(harbor_dir / "blueprint" / "dag_augmented.json", augmented_dag)

    # Batch indexes
    (harbor_dir / "instances.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in instances_rows) + ("\n" if instances_rows else ""),
        encoding="utf-8",
    )
    (harbor_dir / "metadata.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in metadata_rows) + ("\n" if metadata_rows else ""),
        encoding="utf-8",
    )

    sums_sha = _compute_harbor_sha256sums(harbor_dir)
    manifest["materialized_at_utc"] = _utc_now()
    manifest["capsule_count"] = len(instances_rows)
    manifest["holes_detected"] = holes_report["hole_count"]
    manifest["holes_completed"] = holes_completed_count
    manifest["sha256sums_sha256"] = sums_sha
    _write_json(manifest_path, manifest)

    print(json.dumps({
        "status": "materialized",
        "harbor_dir": str(harbor_dir),
        "capsule_count": len(instances_rows),
        "holes_detected": holes_report["hole_count"],
        "holes_completed": holes_completed_count,
        "synthetic_nodes_added": synthetic_nodes_added,
        "sha256sums_sha256": sums_sha,
    }, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 5: validate (Harbor 1.0 layout, anti-spoiler, immutability & SHA256)
# =============================================================================

def _validate_task_toml(path: pathlib.Path, cid: str) -> List[str]:
    errs: List[str] = []
    text = path.read_text(encoding="utf-8")
    try:
        import tomllib  # Python 3.11+
        parsed = tomllib.loads(text)
    except ImportError:
        parsed = None
    except Exception as exc:
        return [f"capsule {cid}: invalid task.toml TOML syntax: {exc}"]

    if parsed is not None:
        if str(parsed.get("version", "")) != "1.0":
            errs.append(f"capsule {cid}: task.toml must declare top-level version = \"1.0\" (Harbor 1.0)")
        for sec in ("metadata", "agent", "environment", "verifier"):
            if not isinstance(parsed.get(sec), dict):
                errs.append(f"capsule {cid}: task.toml missing required Harbor 1.0 section [{sec}]")
    else:
        if not re.search(r'(?m)^version\s*=\s*"1\.0"\s*$', text):
            errs.append(f"capsule {cid}: task.toml must declare top-level version = \"1.0\" (Harbor 1.0)")
        for sec in ("metadata", "agent", "environment", "verifier"):
            if not re.search(rf"(?m)^\[{sec}\]\s*$", text):
                errs.append(f"capsule {cid}: task.toml missing required Harbor 1.0 section [{sec}]")
    return errs


def _validate_atif_trajectory(tdata: Dict[str, Any], cid: str) -> List[str]:
    errs: List[str] = []
    if tdata.get("schema_version") != ATIF_VERSION:
        errs.append(f"capsule {cid}: trajectory schema_version != {ATIF_VERSION}")
    if not isinstance(tdata.get("agent"), dict) or not tdata["agent"].get("name"):
        errs.append(f"capsule {cid}: trajectory missing valid agent metadata block")
    valid_sources = {"system", "user", "agent", "system_reconstructor"}
    steps = tdata.get("steps")
    if not isinstance(steps, list):
        errs.append(f"capsule {cid}: trajectory steps must be a list")
        return errs
    for idx, st in enumerate(steps, 1):
        if not isinstance(st, dict):
            errs.append(f"capsule {cid}: step #{idx} is not an object")
            break
        if st.get("step_id") != idx:
            errs.append(f"capsule {cid}: step #{idx} has non-sequential step_id={st.get('step_id')}")
            break
        if st.get("source") not in valid_sources:
            errs.append(f"capsule {cid}: step #{idx} has non-ATIF source={st.get('source')!r}")
            break
        if "tool_calls" in st:
            tcs = st["tool_calls"]
            if not isinstance(tcs, list):
                errs.append(f"capsule {cid}: step #{idx} tool_calls must be a list")
                break
            for tc in tcs:
                if not isinstance(tc, dict) or not tc.get("tool_call_id") or not tc.get("function_name") or not isinstance(tc.get("arguments"), dict):
                    errs.append(f"capsule {cid}: step #{idx} has malformed ATIF tool_call (requires tool_call_id, function_name, dict arguments)")
                    break
    return errs


def validate_harbor_dir(
    harbor_dir: pathlib.Path,
    allow_holes: bool = False,
    strict_posttrain: bool = False,
) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    manifest_path = harbor_dir / "harbor_manifest.json"
    if not manifest_path.is_file():
        return False, ["missing harbor_manifest.json"]
    manifest = _read_json(manifest_path)
    if not manifest.get("enabled", True):
        return True, []

    # 1. Original blueprint immutability
    bp_meta = manifest.get("blueprint", {})
    orig_bp = harbor_dir / bp_meta.get("original_relpath", "blueprint/original_blueprint.md")
    if not orig_bp.is_file():
        errors.append("missing blueprint/original_blueprint.md")
    elif bp_meta.get("original_sha256") and _sha256_file(orig_bp) != bp_meta["original_sha256"]:
        errors.append("blueprint/original_blueprint.md sha256 mismatch (original blueprint mutated)")

    # 2. Raw sessions immutability
    idx_path = harbor_dir / "rawsessions" / "index.jsonl"
    if not idx_path.is_file():
        errors.append("missing rawsessions/index.jsonl")
    else:
        for row in _read_jsonl(idx_path):
            rpath = harbor_dir / row["raw_transcript_relpath"]
            if not rpath.is_file():
                errors.append(f"missing raw transcript: {row['raw_transcript_relpath']}")
            elif _sha256_file(rpath) != row["raw_transcript_sha256"]:
                errors.append(f"raw transcript sha256 mismatch: {row['raw_transcript_relpath']}")

    # 3. Capsules layout + Harbor 1.0 task.toml + anti-spoiler + ATIF checks
    caps_root = harbor_dir / "capsules"
    if not caps_root.is_dir():
        errors.append("missing capsules/ directory; run materialize first")
    else:
        cap_dirs = sorted(p for p in caps_root.iterdir() if p.is_dir())
        if not cap_dirs:
            errors.append("capsules/ contains zero Harbor task capsules")
        for cdir in cap_dirs:
            cid = cdir.name
            for req in (
                "task.toml",
                "instruction.md",
                "environment/Dockerfile",
                "solution/solve.sh",
                "tests/test.sh",
                "trajectories/trajectory.json",
                "trajectories/hole_reconstruction.json",
                "result.json",
            ):
                if not (cdir / req).is_file():
                    errors.append(f"capsule {cid}: missing {req}")
            for exe in ("solution/solve.sh", "tests/test.sh"):
                ep = cdir / exe
                if ep.is_file() and not os.access(ep, os.X_OK):
                    errors.append(f"capsule {cid}: {exe} is not executable")
            # Official Harbor 1.0 sectioned task.toml validation
            toml_p = cdir / "task.toml"
            if toml_p.is_file():
                errors.extend(_validate_task_toml(toml_p, cid))
            # Anti-spoiler: Dockerfile must never copy tests/ or solution/
            df = cdir / "environment" / "Dockerfile"
            if df.is_file():
                dftext = df.read_text(encoding="utf-8")
                if re.search(r"^\s*(?:COPY|ADD)\s+[^\n]*(?:tests/|solution/)", dftext, re.M):
                    errors.append(f"capsule {cid}: spoiler leak — Dockerfile copies tests/ or solution/")
            # Anti-spoiler: instruction.md must not reference solution/solve.sh
            inst = cdir / "instruction.md"
            if inst.is_file():
                itext = inst.read_text(encoding="utf-8")
                if "solution/solve.sh" in itext or "gold_target" in itext:
                    errors.append(f"capsule {cid}: spoiler leak in instruction.md")
            # ATIF v2 structural & normalization check
            traj = cdir / "trajectories" / "trajectory.json"
            if traj.is_file():
                tdata = _read_json(traj)
                errors.extend(_validate_atif_trajectory(tdata, cid))
            # Optional strict post-training readiness gate (rejects stub workspaces/solvers/verifiers)
            if strict_posttrain:
                res_p = cdir / "result.json"
                res_status = _read_json(res_p).get("status", "") if res_p.is_file() else ""
                if res_status == "accepted":
                    ws_files = [p.name for p in (cdir / "workspace").iterdir()] if (cdir / "workspace").is_dir() else []
                    if not ws_files or ws_files == ["README.txt"]:
                        errors.append(f"capsule {cid}: strict-posttrain failed — workspace/ only contains placeholder README.txt")
                    solve_txt = (cdir / "solution" / "solve.sh").read_text(encoding="utf-8") if (cdir / "solution" / "solve.sh").is_file() else ""
                    if "Reference solution scaffold for" in solve_txt:
                        errors.append(f"capsule {cid}: strict-posttrain failed — solution/solve.sh is a placeholder scaffold")
                    test_txt = (cdir / "tests" / "test.sh").read_text(encoding="utf-8") if (cdir / "tests" / "test.sh").is_file() else ""
                    if "if test -d /app/workspace;" in test_txt or "if true;" in test_txt:
                        errors.append(f"capsule {cid}: strict-posttrain failed — tests/test.sh is a trivial stub verifier")

    # 4. Hole completion check
    if not allow_holes:
        holes_file = harbor_dir / "dag_holes_report.json"
        if holes_file.is_file():
            hrep = _read_json(holes_file)
            non_orphan_holes = [h for h in hrep.get("holes", []) if h["hole_type"] != "orphan_session"]
            if len(non_orphan_holes) > int(manifest.get("holes_completed", 0)):
                errors.append(
                    f"uncompleted DAG holes remain: {len(non_orphan_holes)} detected vs "
                    f"{manifest.get('holes_completed', 0)} completed"
                )

    # 5. SHA256SUMS integrity check
    sums_path = harbor_dir / "SHA256SUMS"
    if not sums_path.is_file():
        errors.append("missing SHA256SUMS")
    else:
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, _, rel = line.partition("  ")
            target = harbor_dir / rel
            if not target.is_file():
                errors.append(f"SHA256SUMS missing file: {rel}")
            elif _sha256_file(target) != digest:
                errors.append(f"SHA256SUMS digest mismatch: {rel}")

    return len(errors) == 0, errors


def cmd_validate(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    ok, errors = validate_harbor_dir(
        harbor_dir,
        allow_holes=args.allow_holes,
        strict_posttrain=getattr(args, "strict_posttrain", False),
    )
    out = {"valid": ok, "harbor_dir": str(harbor_dir), "error_count": len(errors), "errors": errors}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def _mask_text(text: str, prefixes: Sequence[str], replacement: str) -> str:
    out = text
    for pref in prefixes:
        if pref:
            out = out.replace(pref, replacement)
    return out


def cmd_export_sft(args: argparse.Namespace) -> int:
    """Export post-training-ready OpenAI Chat/Tool-Call SFT JSONL from ATIF v2 capsules/rawsessions."""
    harbor_dir = pathlib.Path(args.harbor_dir)
    out_path = pathlib.Path(args.out)
    prefixes = list(args.mask_path_prefix or [])
    repl = args.mask_replacement or "/app/workspace"
    excluded_kinds = set(args.exclude_task_kind or [])
    min_reward = float(args.min_reward)

    rows: List[Dict[str, Any]] = []
    caps_root = harbor_dir / "capsules"
    if not caps_root.is_dir():
        print("ERROR: missing capsules/ directory; run materialize first", file=sys.stderr)
        return 2

    for cdir in sorted(p for p in caps_root.iterdir() if p.is_dir()):
        res_p = cdir / "result.json"
        traj_p = cdir / "trajectories" / "trajectory.json"
        if not res_p.is_file() or not traj_p.is_file():
            continue
        res = _read_json(res_p)
        reward = float(res.get("reward", 0.0))
        if reward < min_reward:
            continue
        # Read task_kind from items/<id>/execution.json if present
        exec_p = harbor_dir / "items" / cdir.name / "execution.json"
        task_kind = _read_json(exec_p).get("task_kind", "default") if exec_p.is_file() else "default"
        if task_kind in excluded_kinds:
            continue

        traj = _read_json(traj_p)
        messages: List[Dict[str, Any]] = []
        for st in traj.get("steps", []):
            src = st.get("source")
            msg_txt = _mask_text(str(st.get("message") or ""), prefixes, repl)
            if src in ("system", "system_reconstructor"):
                messages.append({"role": "system", "content": msg_txt})
            elif src == "user":
                messages.append({"role": "user", "content": msg_txt})
            elif src == "agent":
                entry: Dict[str, Any] = {"role": "assistant", "content": msg_txt}
                if st.get("reasoning_content"):
                    entry["reasoning_content"] = _mask_text(str(st["reasoning_content"]), prefixes, repl)
                if st.get("tool_calls"):
                    entry["tool_calls"] = [
                        {
                            "id": tc["tool_call_id"],
                            "type": "function",
                            "function": {
                                "name": tc["function_name"],
                                "arguments": _mask_text(json.dumps(tc.get("arguments", {}), ensure_ascii=False), prefixes, repl),
                            },
                        }
                        for tc in st["tool_calls"]
                    ]
                messages.append(entry)
                obs = st.get("observation") or {}
                for r in obs.get("results", []):
                    messages.append({
                        "role": "tool",
                        "tool_call_id": str(r.get("source_call_id", "")),
                        "content": _mask_text(str(r.get("content", "")), prefixes, repl),
                    })
        if len(messages) >= 2:
            rows.append({
                "task_id": cdir.name,
                "blueprint_item_id": res.get("blueprint_item_id", cdir.name),
                "task_kind": task_kind,
                "reward": reward,
                "raw_session_ids": res.get("raw_session_ids", []),
                "final_metrics": traj.get("final_metrics", {}),
                "messages": messages,
            })

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + ("\n" if rows else ""),
        encoding="utf-8",
    )
    print(json.dumps({"exported_rows": len(rows), "out": str(out_path)}, indent=2, ensure_ascii=False))
    return 0


# =============================================================================
# Subcommand 6: archive (Cold storage export: local / cf / ssh)
# =============================================================================

def _build_archive_commands(
    storage: str,
    dest: str,
    harbor_dir: pathlib.Path,
    tarball: pathlib.Path,
    task_id: str,
) -> Tuple[str, List[List[str]]]:
    if storage == "local":
        return ("local_copy", [])
    if storage == "cf":
        clean = dest.replace("r2://", "", 1).replace("s3://", "", 1).strip("/")
        bucket, _, prefix = clean.partition("/")
        key_prefix = f"{prefix}/{task_id}" if prefix else task_id
        if shutil.which("wrangler"):
            return ("wrangler_r2", [
                ["wrangler", "r2", "object", "put", f"{bucket}/{key_prefix}/{tarball.name}", "--file", str(tarball)],
                ["wrangler", "r2", "object", "put", f"{bucket}/{key_prefix}/harbor_manifest.json", "--file", str(harbor_dir / "harbor_manifest.json")],
                ["wrangler", "r2", "object", "put", f"{bucket}/{key_prefix}/SHA256SUMS", "--file", str(harbor_dir / "SHA256SUMS")],
            ])
        if shutil.which("rclone"):
            remote = os.environ.get("B3_CF_RCLONE_REMOTE", "r2")
            return ("rclone_r2", [
                ["rclone", "copy", str(tarball), f"{remote}:{bucket}/{key_prefix}/"],
                ["rclone", "copy", str(harbor_dir / "SHA256SUMS"), f"{remote}:{bucket}/{key_prefix}/"],
            ])
        endpoint = os.environ.get("CF_R2_ENDPOINT", "https://<ACCOUNT_ID>.r2.cloudflarestorage.com")
        return ("aws_s3_r2", [
            ["aws", "s3", "cp", str(tarball), f"s3://{bucket}/{key_prefix}/{tarball.name}", "--endpoint-url", endpoint],
            ["aws", "s3", "cp", str(harbor_dir / "SHA256SUMS"), f"s3://{bucket}/{key_prefix}/SHA256SUMS", "--endpoint-url", endpoint],
        ])
    if storage == "ssh":
        host, _, remote_path = dest.partition(":")
        remote_dir = f"{remote_path.rstrip('/')}/{task_id}"
        return ("ssh_rsync", [
            ["ssh", host, f"mkdir -p {shlex.quote(remote_dir)}"],
            ["rsync", "-az", "--checksum", f"{str(harbor_dir).rstrip('/')}/", f"{host}:{remote_dir}/"],
            ["ssh", host, f"cd {shlex.quote(remote_dir)} && shasum -a 256 -c SHA256SUMS"],
        ])
    raise ValueError(f"unsupported cold storage target: {storage}")


def cmd_archive(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    manifest = _read_json(harbor_dir / "harbor_manifest.json")
    if not manifest.get("enabled", True):
        print(json.dumps({"status": "skipped_disabled"}))
        return 0

    ok, errors = validate_harbor_dir(harbor_dir, allow_holes=args.allow_holes)
    if not ok:
        print(json.dumps({"status": "validation_failed", "errors": errors}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1

    storage = (args.storage or manifest["storage"]["target"]).strip().lower()
    dest = (args.dest or manifest["storage"]["destination"]).strip()
    task_id = manifest["task_id"]

    bundle_dir = pathlib.Path(args.bundle_dir) if args.bundle_dir else harbor_dir.parent
    bundle_dir.mkdir(parents=True, exist_ok=True)
    tarball = bundle_dir / f"{task_id}.harbor.tar.gz"

    if not args.dry_run:
        with tarfile.open(tarball, "w:gz") as tf:
            for path in sorted(harbor_dir.rglob("*")):
                rel = path.relative_to(harbor_dir)
                tf.add(path, arcname=f"{task_id}/{rel.as_posix()}")
        tar_sha = _sha256_file(tarball)
    else:
        tar_sha = "dry-run"

    driver, cmds = _build_archive_commands(storage, dest, harbor_dir, tarball, task_id)
    executed: List[Dict[str, Any]] = []

    if storage == "local":
        dest_path = pathlib.Path(dest)
        if not args.dry_run and dest_path.resolve() != harbor_dir.resolve():
            dest_path.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tarball, dest_path / tarball.name)
            shutil.copy2(harbor_dir / "SHA256SUMS", dest_path / "SHA256SUMS")
            shutil.copy2(harbor_dir / "harbor_manifest.json", dest_path / "harbor_manifest.json")
        executed.append({"action": "local_cold_store", "destination": str(dest_path), "dry_run": args.dry_run})
    else:
        for cmd in cmds:
            if args.dry_run:
                executed.append({"argv": cmd, "dry_run": True})
            else:
                proc = subprocess.run(cmd, capture_output=True, text=True)
                executed.append({"argv": cmd, "exit_code": proc.returncode, "stderr": proc.stderr[-300:]})
                if proc.returncode != 0:
                    print(json.dumps({"status": "archive_failed", "driver": driver, "steps": executed}, indent=2), file=sys.stderr)
                    return 1

    receipt = {
        "schema": "b3ehive.harbor_archive_receipt.v1",
        "archived_at_utc": _utc_now(),
        "task_id": task_id,
        "storage": storage,
        "destination": dest,
        "driver": driver,
        "dry_run": args.dry_run,
        "tarball": str(tarball),
        "tarball_sha256": tar_sha,
        "steps": executed,
    }
    if not args.dry_run:
        _write_json(harbor_dir / "archive_receipt.json", receipt)
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    harbor_dir = pathlib.Path(args.harbor_dir)
    manifest = _read_json(harbor_dir / "harbor_manifest.json")
    ok, errors = validate_harbor_dir(harbor_dir, allow_holes=True) if manifest.get("materialized_at_utc") else (False, ["not_materialized"])
    sessions = _read_jsonl(harbor_dir / "rawsessions" / "index.jsonl")
    out = {
        "task_id": manifest.get("task_id"),
        "enabled": manifest.get("enabled"),
        "storage": manifest.get("storage"),
        "raw_sessions": len(sessions),
        "capsule_count": manifest.get("capsule_count", 0),
        "holes_detected": manifest.get("holes_detected", 0),
        "holes_completed": manifest.get("holes_completed", 0),
        "validated": ok,
        "validation_errors": errors,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="harbor_recorder.py", description="b3ehive v3.5.1 normative Harbor 1.0 + ATIF v2 recorder, DAG-hole reconstructor & SFT exporter")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_pr = sub.add_parser("prompt-storage", help="Emit or interactively ask user for Harbor cold-storage target (local|cf|ssh|off)")
    p_pr.add_argument("--task-id", required=True)
    p_pr.add_argument("--interactive", action="store_true")
    p_pr.set_defaults(func=cmd_prompt_storage)

    p_in = sub.add_parser("init", help="Initialize standalone Harbor directory & freeze original blueprint")
    p_in.add_argument("--task-id", required=True)
    p_in.add_argument("--harbor-dir", required=True)
    p_in.add_argument("--storage", choices=STORAGE_CHOICES, default="")
    p_in.add_argument("--dest", default="", help="Cold-storage destination (local path, r2://bucket/prefix, or user@host:/path)")
    p_in.add_argument("--disabled", action="store_true", help="Disable Harbor recording for this task")
    p_in.add_argument("--interactive", action="store_true")
    p_in.add_argument("--blueprint", default="", help="Original authoritative blueprint Markdown file")
    p_in.add_argument("--dag-json", default="", help="Optional explicit DAG JSON file")
    p_in.add_argument("--prompt", default="")
    p_in.add_argument("--prompt-file", default="")
    p_in.add_argument("--domain", default="general")
    p_in.add_argument("--spec", action="append", default=[])
    p_in.set_defaults(func=cmd_init)

    p_rs = sub.add_parser("record-session", help="Append verbatim raw agent/subagent session + ATIF v2 view")
    p_rs.add_argument("--harbor-dir", required=True)
    p_rs.add_argument("--session-id", required=True)
    p_rs.add_argument("--parent-session-id", default="")
    p_rs.add_argument("--agent-role", default="worker")
    p_rs.add_argument("--item-id", default="")
    p_rs.add_argument("--model", default="")
    p_rs.add_argument("--platform", default="b3ehive")
    p_rs.add_argument("--transcript", default="")
    p_rs.add_argument("--events-json", default="")
    p_rs.add_argument("--summary", default="")
    p_rs.set_defaults(func=cmd_record_session)

    p_ri = sub.add_parser("record-item", help="Bind agents/subagents, oracle, workspace, solution, and inspiration links to a blueprint item")
    p_ri.add_argument("--harbor-dir", required=True)
    p_ri.add_argument("--item-id", required=True)
    p_ri.add_argument("--status", default="accepted")
    p_ri.add_argument("--language", default="generic")
    p_ri.add_argument("--task-kind", default="default", help="Task category tag (e.g. theorem_proof, formalization_bug_disproof)")
    p_ri.add_argument("--docker-image", default="ubuntu:24.04")
    p_ri.add_argument("--dockerfile-file", default="", help="Optional custom buildable Dockerfile for environment/Dockerfile")
    p_ri.add_argument("--cpus", type=int, default=2)
    p_ri.add_argument("--memory", default="4G")
    p_ri.add_argument("--storage-size", default="10G")
    p_ri.add_argument("--timeout-sec", type=int, default=300)
    p_ri.add_argument("--verifier-timeout-sec", type=int, default=300)
    p_ri.add_argument("--agent-session", action="append", default=[])
    p_ri.add_argument("--subagent-session", action="append", default=[])
    p_ri.add_argument("--instruction", default="")
    p_ri.add_argument("--instruction-file", default="")
    p_ri.add_argument("--workspace-dir", default="")
    p_ri.add_argument("--solution-file", default="")
    p_ri.add_argument("--solve-cmd", default="")
    p_ri.add_argument("--oracle-cmd", default="")
    p_ri.add_argument("--test-script", default="")
    p_ri.add_argument("--oracle-exit", type=int, default=0)
    p_ri.add_argument("--reward", type=float, default=1.0)
    p_ri.add_argument("--receipt", action="append", default=[])
    p_ri.add_argument("--inspiration-json", default="")
    p_ri.set_defaults(func=cmd_record_item)

    p_ah = sub.add_parser("audit-holes", help="Audit blueprint DAG for task holes (cross-branch inspirations, hollow nodes, orphan sessions)")
    p_ah.add_argument("--harbor-dir", required=True)
    p_ah.set_defaults(func=cmd_audit_holes)

    p_mt = sub.add_parser("materialize", help="Organize normative Harbor capsules, reconstruct DAG holes, stitch ATIF v2 trajectories, and seal SHA256SUMS")
    p_mt.add_argument("--harbor-dir", required=True)
    p_mt.add_argument("--no-complete-holes", action="store_true", help="Do not reconstruct DAG holes")
    p_mt.set_defaults(func=cmd_materialize)

    p_va = sub.add_parser("validate", help="Validate Harbor 1.0 layout, anti-spoiler isolation, immutability, DAG closure, and SHA256SUMS")
    p_va.add_argument("--harbor-dir", required=True)
    p_va.add_argument("--allow-holes", action="store_true")
    p_va.add_argument("--strict-posttrain", action="store_true", help="Reject placeholder workspaces, stub solve.sh, or stub test.sh in accepted capsules")
    p_va.set_defaults(func=cmd_validate)

    p_ex = sub.add_parser("export-sft", help="Export OpenAI Chat/Tool-Call SFT JSONL from materialized ATIF v2 capsules")
    p_ex.add_argument("--harbor-dir", required=True)
    p_ex.add_argument("--out", required=True)
    p_ex.add_argument("--min-reward", type=float, default=1.0)
    p_ex.add_argument("--exclude-task-kind", action="append", default=[])
    p_ex.add_argument("--mask-path-prefix", action="append", default=[])
    p_ex.add_argument("--mask-replacement", default="/app/workspace")
    p_ex.set_defaults(func=cmd_export_sft)

    p_ar = sub.add_parser("archive", help="Export sealed Harbor archive to frozen cold-storage target (local|cf|ssh)")
    p_ar.add_argument("--harbor-dir", required=True)
    p_ar.add_argument("--storage", choices=("local", "cf", "ssh"), default="")
    p_ar.add_argument("--dest", default="")
    p_ar.add_argument("--bundle-dir", default="")
    p_ar.add_argument("--dry-run", action="store_true")
    p_ar.add_argument("--allow-holes", action="store_true")
    p_ar.set_defaults(func=cmd_archive)

    p_st = sub.add_parser("status", help="Show Harbor recording status and integrity summary")
    p_st.add_argument("--harbor-dir", required=True)
    p_st.set_defaults(func=cmd_status)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
