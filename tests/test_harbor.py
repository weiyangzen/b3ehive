import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / "bin" / "b3ehive"


def run_harbor(*args, env=None):
    merged_env = dict(os.environ)
    if env:
        merged_env.update(env)
    return subprocess.run(
        [str(BIN), "harbor", *args],
        capture_output=True,
        text=True,
        env=merged_env,
    )


class HarborRecorderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def test_rule0_toggle_and_mandatory_storage_prompt(self):
        bp = self.tmp / "BP.md"
        bp.write_text("- [ ] `ITEM-1`: Example item\n", encoding="utf-8")

        # 1. Default ON, non-interactive without --storage MUST fail closed (exit 3) with user prompt
        r_missing = run_harbor(
            "init", "--task-id", "t_ask", "--harbor-dir", str(self.tmp / "h_ask"),
            "--blueprint", str(bp),
            env={"B3_HARBOR": "on", "B3_HARBOR_STORAGE": ""},
        )
        self.assertEqual(r_missing.returncode, 3, r_missing.stderr)
        payload = json.loads(r_missing.stdout)
        self.assertEqual(payload["action_required"], "ask_user_harbor_storage")
        option_ids = [o["id"] for o in payload["options"]]
        self.assertEqual(option_ids, ["local", "cf", "ssh", "off"])

        # 2. Explicit disable via --storage off or B3_HARBOR=off exits 0 cleanly
        r_off = run_harbor(
            "init", "--task-id", "t_off", "--harbor-dir", str(self.tmp / "h_off"),
            "--storage", "off",
        )
        self.assertEqual(r_off.returncode, 0, r_off.stderr)
        self.assertFalse(json.loads(r_off.stdout)["enabled"])

        r_env_off = run_harbor(
            "init", "--task-id", "t_env_off", "--harbor-dir", str(self.tmp / "h_env_off"),
            env={"B3_HARBOR": "off"},
        )
        self.assertEqual(r_env_off.returncode, 0, r_env_off.stderr)
        self.assertFalse(json.loads(r_env_off.stdout)["enabled"])

        # 3. Validate cf & ssh destination format checks
        r_bad_cf = run_harbor(
            "init", "--task-id", "t_cf", "--harbor-dir", str(self.tmp / "h_cf"),
            "--storage", "cf", "--dest", "/local/not-r2",
        )
        self.assertEqual(r_bad_cf.returncode, 2)

        r_bad_ssh = run_harbor(
            "init", "--task-id", "t_ssh", "--harbor-dir", str(self.tmp / "h_ssh"),
            "--storage", "ssh", "--dest", "missing-colon-path",
        )
        self.assertEqual(r_bad_ssh.returncode, 2)

    def test_rule1_standalone_directory_rejects_git_root_and_src(self):
        fake_repo = self.tmp / "repo"
        (fake_repo / ".git").mkdir(parents=True)
        (fake_repo / "src").mkdir(parents=True)

        r_root = run_harbor("init", "--task-id", "bad1", "--harbor-dir", str(fake_repo), "--storage", "local")
        self.assertNotEqual(r_root.returncode, 0)
        self.assertIn("independent directory", r_root.stderr)

        r_src = run_harbor("init", "--task-id", "bad2", "--harbor-dir", str(fake_repo / "src"), "--storage", "local")
        self.assertNotEqual(r_src.returncode, 0)
        self.assertIn("independent directory", r_src.stderr)

    def test_full_b3e_math_dag_hole_completion_immutability_and_cold_archive(self):
        bp = self.tmp / "MathCampaign_Blueprint.md"
        bp_text = (
            "# Frontier Lean 4 Campaign\n\n"
            "- [ ] `MATH-001`: Prove Cyclic DFT Lemma | oracle: test -f /app/workspace/m1.ok\n"
            "- [ ] `MATH-002`: Prove Spectral Bound | depends_on: none | oracle: test -f /app/workspace/m2.ok\n"
            "- [ ] `MATH-003`: Assemble Downstream Corollary | depends_on: MATH-MISSING | oracle: test -f /app/workspace/m3.ok\n"
        )
        bp.write_text(bp_text, encoding="utf-8")
        bp_sha = hashlib.sha256(bp_text.encode("utf-8")).hexdigest()

        hdir = self.tmp / "harbor_standalone" / "math_run"
        r_init = run_harbor(
            "init", "--task-id", "math_run", "--harbor-dir", str(hdir),
            "--storage", "local", "--blueprint", str(bp), "--domain", "b3e-math",
            "--prompt", "Clear Lean 4 benchmark campaign with S+ verification",
        )
        self.assertEqual(r_init.returncode, 0, r_init.stderr)

        # Record parent session, subagent session, and an orphan scout session
        s1 = self.tmp / "s1.jsonl"
        s1.write_text('{"role":"user","content":"Prove MATH-001"}\n{"role":"assistant","content":"Done M1"}\n', encoding="utf-8")
        s2 = self.tmp / "s2.jsonl"
        s2.write_text('{"role":"user","content":"Prove MATH-002"}\n{"role":"assistant","content":"Used M1 lemma"}\n', encoding="utf-8")
        s_orphan = self.tmp / "s_orphan.jsonl"
        s_orphan.write_text('{"role":"assistant","content":"Ad-hoc scout exploration"}\n', encoding="utf-8")

        self.assertEqual(run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "sess_m1",
            "--agent-role", "prover", "--item-id", "MATH-001", "--model", "neon-xhigh",
            "--transcript", str(s1),
        ).returncode, 0)

        # Duplicate session_id MUST fail closed (immutability of rawsessions)
        dup = run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "sess_m1",
            "--transcript", str(s1),
        )
        self.assertNotEqual(dup.returncode, 0)

        self.assertEqual(run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "sess_m2",
            "--parent-session-id", "sess_m1", "--agent-role", "subagent",
            "--item-id", "MATH-002", "--model", "carbon-high", "--transcript", str(s2),
        ).returncode, 0)

        self.assertEqual(run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "sess_scout",
            "--agent-role", "scout", "--transcript", str(s_orphan),
        ).returncode, 0)

        # Record items: MATH-002 borrows lemma from unlinked sibling MATH-001 (DAG hole!)
        lemma_ctx = self.tmp / "cyclic_dft_sig.md"
        lemma_ctx.write_text("theorem cyclic_dft_lemma : True\n", encoding="utf-8")
        insp = self.tmp / "insp_m2.json"
        insp.write_text(json.dumps([{
            "source_type": "cross_branch_item",
            "source_item_id": "MATH-001",
            "source_session_id": "sess_m1",
            "summary": "Borrowed cyclic_dft_lemma signature from sibling branch MATH-001",
            "context_files": [str(lemma_ctx)],
        }]), encoding="utf-8")

        ws1 = self.tmp / "ws1"
        ws1.mkdir()
        (ws1 / "target.lean").write_text("theorem m1 : True := by sorry\n", encoding="utf-8")
        sol1 = self.tmp / "sol1.lean"
        sol1.write_text("theorem m1 : True := trivial\n", encoding="utf-8")

        self.assertEqual(run_harbor(
            "record-item", "--harbor-dir", str(hdir), "--item-id", "MATH-001",
            "--language", "lean4", "--agent-session", "sess_m1",
            "--workspace-dir", str(ws1), "--solution-file", str(sol1),
            "--oracle-cmd", "true", "--reward", "1.0",
        ).returncode, 0)

        self.assertEqual(run_harbor(
            "record-item", "--harbor-dir", str(hdir), "--item-id", "MATH-002",
            "--language", "lean4", "--subagent-session", "sess_m2",
            "--solve-cmd", "echo ok", "--oracle-cmd", "true", "--reward", "1.0",
            "--inspiration-json", str(insp),
        ).returncode, 0)

        # Audit holes: expect cross_branch_inspiration on MATH-002, missing_item_session & unmet_dependency on MATH-003, orphan_session
        r_audit = run_harbor("audit-holes", "--harbor-dir", str(hdir))
        self.assertEqual(r_audit.returncode, 0, r_audit.stderr)
        holes_rep = json.loads(r_audit.stdout)
        hole_types = {h["hole_type"] for h in holes_rep["holes"]}
        self.assertIn("cross_branch_inspiration", hole_types)
        self.assertIn("missing_item_session", hole_types)
        self.assertIn("unmet_dependency_capsule", hole_types)
        self.assertIn("orphan_session", hole_types)

        # Materialize with DAG-hole completion
        r_mat = run_harbor("materialize", "--harbor-dir", str(hdir))
        self.assertEqual(r_mat.returncode, 0, r_mat.stderr)
        mat = json.loads(r_mat.stdout)
        self.assertIn("MATH-MISSING", mat["synthetic_nodes_added"])
        self.assertEqual(mat["capsule_count"], 4)

        # Original blueprint MUST remain byte-identical!
        self.assertEqual(
            hashlib.sha256((hdir / "blueprint" / "original_blueprint.md").read_bytes()).hexdigest(),
            bp_sha,
        )
        # Augmented DAG MUST record the inspiration_graft edge MATH-001 -> MATH-002
        aug = json.loads((hdir / "blueprint" / "dag_augmented.json").read_text(encoding="utf-8"))
        self.assertTrue(
            any(e["from"] == "MATH-001" and e["to"] == "MATH-002" and e["edge_type"] == "inspiration_graft" for e in aug["edges"])
        )
        # Capsule MATH-002 MUST stage read-only context and stitched ATIF v2 trajectory
        self.assertTrue((hdir / "capsules" / "MATH-002" / "environment" / "context" / "cyclic_dft_sig.md").is_file())
        traj2 = json.loads((hdir / "capsules" / "MATH-002" / "trajectories" / "trajectory.json").read_text(encoding="utf-8"))
        self.assertEqual(traj2["schema_version"], "ATIF-v2")
        self.assertTrue(traj2["hole_reconstructed"])
        self.assertEqual(traj2["steps"][0]["provenance"]["origin"], "dag_hole_grafted_inspiration")

        # Execute materialized tests/test.sh locally to prove Harbor reward contract works
        reward_file = self.tmp / "reward_m1.txt"
        t_run = subprocess.run(
            ["bash", str(hdir / "capsules" / "MATH-001" / "tests" / "test.sh")],
            env={**os.environ, "HARBOR_REWARD_FILE": str(reward_file)},
            capture_output=True, text=True,
        )
        self.assertEqual(t_run.returncode, 0, t_run.stderr)
        self.assertEqual(reward_file.read_text(encoding="utf-8").strip(), "1")

        # Validate passes with 0 errors
        r_val = run_harbor("validate", "--harbor-dir", str(hdir))
        self.assertEqual(r_val.returncode, 0, r_val.stdout + r_val.stderr)
        self.assertTrue(json.loads(r_val.stdout)["valid"])

        # Archive to local cold storage, plus dry-run for cf and ssh
        cold_local = self.tmp / "cold_local"
        r_arc_local = run_harbor("archive", "--harbor-dir", str(hdir), "--storage", "local", "--dest", str(cold_local))
        self.assertEqual(r_arc_local.returncode, 0, r_arc_local.stderr)
        self.assertTrue((cold_local / "math_run.harbor.tar.gz").is_file())
        self.assertTrue((cold_local / "SHA256SUMS").is_file())

        r_arc_cf = run_harbor("archive", "--harbor-dir", str(hdir), "--storage", "cf", "--dest", "r2://bucket/prefix", "--dry-run")
        self.assertEqual(r_arc_cf.returncode, 0, r_arc_cf.stderr)
        self.assertEqual(json.loads(r_arc_cf.stdout)["storage"], "cf")

        r_arc_ssh = run_harbor("archive", "--harbor-dir", str(hdir), "--storage", "ssh", "--dest", "ops@host:/srv/harbor", "--dry-run")
        self.assertEqual(r_arc_ssh.returncode, 0, r_arc_ssh.stderr)
        self.assertEqual(json.loads(r_arc_ssh.stdout)["storage"], "ssh")

        # Tamper test: injecting `COPY solution/` into Dockerfile MUST fail anti-spoiler validation!
        df_m1 = hdir / "capsules" / "MATH-001" / "environment" / "Dockerfile"
        df_m1.write_text(df_m1.read_text(encoding="utf-8") + "COPY solution/ /app/solution/\n", encoding="utf-8")
        r_bad_val = run_harbor("validate", "--harbor-dir", str(hdir))
        self.assertNotEqual(r_bad_val.returncode, 0)
        self.assertIn("spoiler leak", r_bad_val.stdout)

    def test_posttrain_atif_normalization_harbor10_toml_strict_gate_and_export_sft(self):
        bp = self.tmp / "BP_PT.md"
        bp.write_text("- [x] `TASK-001`: Prove Lean Lemma\n- [x] `TASK-BUG`: Disprove Buggy Formalization\n", encoding="utf-8")
        hdir = self.tmp / "harbor_pt"
        self.assertEqual(run_harbor(
            "init", "--task-id", "pt_run", "--harbor-dir", str(hdir),
            "--storage", "local", "--blueprint", str(bp), "--domain", "lean4_formal_math",
        ).returncode, 0)

        # Antigravity-style raw transcript (created_at, thinking, MODEL, stringified tool args, GENERIC tool result, top-level tokens)
        ag_raw = self.tmp / "ag.jsonl"
        ag_raw.write_text("\n".join([
            json.dumps({"step_index": 0, "source": "USER", "created_at": "2027-01-02T01:00:00Z", "content": "Solve /Users/dev/secret/Problem.lean"}),
            json.dumps({
                "step_index": 1, "source": "MODEL", "type": "PLANNER_RESPONSE", "created_at": "2027-01-02T01:00:05Z",
                "model": "gemini-4-neon-xhigh", "input_tokens": 1200, "cache_read_tokens": 500, "output_tokens": 350,
                "thinking": "Check Problem.lean first and verify via lake.",
                "content": "",
                "tool_calls": [{"name": "read_file", "args": {"Path": "\"/Users/dev/secret/Problem.lean\""}}],
            }),
            json.dumps({"step_index": 2, "source": "MODEL", "type": "GENERIC", "created_at": "2027-01-02T01:00:06Z", "content": "theorem foo : True := by sorry"}),
            json.dumps({
                "step_index": 3, "source": "MODEL", "type": "PLANNER_RESPONSE", "created_at": "2027-01-02T01:00:10Z",
                "model": "gemini-4-neon-xhigh", "input_tokens": 1500, "output_tokens": 100,
                "thinking": "Trivial closes it.", "content": "Proved theorem foo cleanly.",
            }),
        ]) + "\n", encoding="utf-8")

        # Codex-style rollout JSONL (response_item + function_call + function_call_output)
        cx_raw = self.tmp / "codex.jsonl"
        cx_raw.write_text("\n".join([
            json.dumps({"timestamp": "2027-01-02T02:00:00Z", "type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Disprove TASK-BUG"}]}}),
            json.dumps({"timestamp": "2027-01-02T02:00:01Z", "type": "response_item", "payload": {"type": "reasoning", "summary": [{"text": "Construct counterexample."}]}}),
            json.dumps({"timestamp": "2027-01-02T02:00:02Z", "type": "response_item", "payload": {"type": "function_call", "call_id": "cx_1", "name": "shell", "arguments": "{\"cmd\": \"lake env lean\"}"}}),
            json.dumps({"timestamp": "2027-01-02T02:00:03Z", "type": "response_item", "payload": {"type": "function_call_output", "call_id": "cx_1", "output": "ok"}}),
        ]) + "\n", encoding="utf-8")

        self.assertEqual(run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "ag_s1",
            "--item-id", "TASK-001", "--model", "gemini-4-neon-xhigh", "--platform", "antigravity",
            "--transcript", str(ag_raw),
        ).returncode, 0)
        self.assertEqual(run_harbor(
            "record-session", "--harbor-dir", str(hdir), "--session-id", "cx_s2",
            "--item-id", "TASK-BUG", "--model", "gpt-6.3-astra", "--platform", "codex",
            "--transcript", str(cx_raw),
        ).returncode, 0)

        # Verify lossless ATIF normalization on both platforms
        ag_atif = json.loads((hdir / "rawsessions/ag_s1/atif_v2.json").read_text(encoding="utf-8"))
        self.assertEqual(ag_atif["final_metrics"]["total_prompt_tokens"], 2700)
        self.assertEqual(ag_atif["final_metrics"]["total_completion_tokens"], 450)
        self.assertEqual(ag_atif["final_metrics"]["total_cached_tokens"], 500)
        self.assertEqual(ag_atif["steps"][1]["timestamp"], "2027-01-02T01:00:05Z")
        self.assertEqual(ag_atif["steps"][1]["source"], "agent")
        self.assertEqual(ag_atif["steps"][1]["reasoning_content"], "Check Problem.lean first and verify via lake.")
        self.assertEqual(ag_atif["steps"][1]["tool_calls"][0]["arguments"]["Path"], "/Users/dev/secret/Problem.lean")
        self.assertEqual(ag_atif["steps"][1]["observation"]["results"][0]["content"], "theorem foo : True := by sorry")

        cx_atif = json.loads((hdir / "rawsessions/cx_s2/atif_v2.json").read_text(encoding="utf-8"))
        self.assertEqual(cx_atif["steps"][2]["tool_calls"][0]["tool_call_id"], "cx_1")
        self.assertEqual(cx_atif["steps"][2]["tool_calls"][0]["arguments"]["cmd"], "lake env lean")
        self.assertEqual(cx_atif["steps"][2]["observation"]["results"][0]["source_call_id"], "cx_1")

        # Real workspace, custom buildable Dockerfile, solution, and verifier script
        ws = self.tmp / "ws_real"
        ws.mkdir()
        (ws / "Problem.lean").write_text("theorem foo : True := by sorry\n", encoding="utf-8")
        sol = self.tmp / "Solution.lean"
        sol.write_text("theorem foo : True := trivial\n", encoding="utf-8")
        df_custom = self.tmp / "Dockerfile.custom"
        df_custom.write_text("FROM ubuntu:24.04\nWORKDIR /app\nCOPY workspace/ /app/workspace/\n", encoding="utf-8")
        vscript = self.tmp / "verify.py"
        vscript.write_text("import sys; sys.exit(0)\n", encoding="utf-8")

        self.assertEqual(run_harbor(
            "record-item", "--harbor-dir", str(hdir), "--item-id", "TASK-001",
            "--language", "lean4", "--task-kind", "theorem_proof", "--cpus", "4", "--memory", "8G",
            "--dockerfile-file", str(df_custom), "--workspace-dir", str(ws),
            "--solution-file", str(sol), "--test-script", str(vscript),
            "--agent-session", "ag_s1", "--reward", "1.0",
        ).returncode, 0)
        self.assertEqual(run_harbor(
            "record-item", "--harbor-dir", str(hdir), "--item-id", "TASK-BUG",
            "--language", "lean4", "--task-kind", "formalization_bug_disproof",
            "--workspace-dir", str(ws), "--solution-file", str(sol), "--test-script", str(vscript),
            "--agent-session", "cx_s2", "--reward", "1.0",
        ).returncode, 0)

        self.assertEqual(run_harbor("materialize", "--harbor-dir", str(hdir)).returncode, 0)

        # Verify sectioned Harbor 1.0 task.toml
        toml_txt = (hdir / "capsules/TASK-001/task.toml").read_text(encoding="utf-8")
        self.assertIn('version = "1.0"', toml_txt)
        for sec in ("[metadata]", "[agent]", "[environment]", "[verifier]"):
            self.assertIn(sec, toml_txt)
        self.assertIn("cpus = 4", toml_txt)
        self.assertIn('memory = "8G"', toml_txt)

        # Strict post-training validation passes on real capsules
        r_strict = run_harbor("validate", "--harbor-dir", str(hdir), "--strict-posttrain")
        self.assertEqual(r_strict.returncode, 0, r_strict.stdout + r_strict.stderr)

        # Export SFT excluding bug disproofs & masking host paths
        sft_out = self.tmp / "sft.jsonl"
        r_sft = run_harbor(
            "export-sft", "--harbor-dir", str(hdir), "--out", str(sft_out),
            "--exclude-task-kind", "formalization_bug_disproof",
            "--mask-path-prefix", "/Users/dev/secret",
        )
        self.assertEqual(r_sft.returncode, 0, r_sft.stderr)
        rows = [json.loads(l) for l in sft_out.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["task_id"], "TASK-001")
        self.assertNotIn("/Users/dev/secret", json.dumps(rows[0]))
        self.assertTrue(any(m.get("reasoning_content") for m in rows[0]["messages"]))
        self.assertTrue(any(m.get("role") == "tool" for m in rows[0]["messages"]))


if __name__ == "__main__":
    unittest.main()
