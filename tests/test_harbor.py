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


if __name__ == "__main__":
    unittest.main()
