from importlib.util import module_from_spec, spec_from_file_location
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / "bin" / "b3ehive"
BRIDGE_PATH = ROOT / "optimization-cron-builder" / "scripts" / "raisin_bridge.py"
EVAL_GATE = ROOT / "evals" / "rsi_gate_check.py"

_SPEC = spec_from_file_location("raisin_bridge", BRIDGE_PATH)
rb = module_from_spec(_SPEC)
_SPEC.loader.exec_module(rb)


def run_opt(*args):
    return subprocess.run([str(BIN), "optimize", *args], capture_output=True, text=True)


class UnifiedRsiMacroNgpRaisinTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def test_raisin_native_and_python_differential_parity_and_scipy_cp(self):
        # Always verify exact SciPy Clopper-Pearson reference vectors on both active and Python backends
        for mode in ("python", "auto"):
            eng = rb.NgpRsiEngine(mode)
            for w, l, n, exp_lo, exp_hi in [
                (44, 16, 500, 0.01522685223194175, 0.1099403940916413),
                (78, 9, 500, 0.08252964294780857, 0.1968919942298927),
                (2, 1, 11, -0.5632245365969788, 0.6434742292475575),
                (0, 0, 500, -0.008725760901595842, 0.008725760901595842),
                (30, 0, 30, 0.6292359678858851, 1.0),
            ]:
                lo, hi = eng.paired_cp_interval(w, l, n)
                self.assertAlmostEqual(lo, exp_lo, delta=2e-12)
                self.assertAlmostEqual(hi, exp_hi, delta=2e-12)
            self.assertEqual(eng.allocate_slots(10, macro_mode=True), (6, 3, 1))
            self.assertEqual(eng.allocate_slots(5, macro_mode=False), (3, 1, 1))

        parity = rb.verify_differential_parity()
        if parity["native_available"]:
            self.assertTrue(parity["parity_checked"])
            self.assertLess(parity["max_abs_diff"], 1e-11)

    def test_macro_ngp_6_3_1_outlier_robustness_and_toggles(self):
        state = self.tmp / "rsi_state.json"
        r_init = run_opt("rsi-init", "--zoo-size", "8", "--instrument-cadence", "2", "--out", str(state))
        self.assertEqual(r_init.returncode, 0, r_init.stderr)
        init_out = json.loads(r_init.stdout)
        self.assertEqual(init_out["profile"], "macro-6-3-1")
        self.assertTrue(init_out["macro_ngp"])
        self.assertTrue(init_out["rsi_gate"])
        self.assertTrue(init_out["exact_early_stop"])

        r_plan = run_opt("rsi-plan", "--state", str(state), "--round", "1")
        self.assertEqual(r_plan.returncode, 0, r_plan.stderr)
        plan = json.loads(r_plan.stdout)
        self.assertEqual(plan["counts"], {"good": 6, "bad": 3, "weird": 1})
        self.assertEqual(plan["loop_track"], "object")
        self.assertAlmostEqual(plan["rsi_gate"]["alpha_allocated"], 0.025, places=9)

        # Toggle switch: --macro-ngp off drops cleanly back to Micro 3:1:1
        r_micro_plan = run_opt("rsi-plan", "--state", str(state), "--round", "1", "--macro-ngp", "off", "--probe-budget", "5")
        self.assertEqual(r_micro_plan.returncode, 0, r_micro_plan.stderr)
        self.assertEqual(json.loads(r_micro_plan.stdout)["counts"], {"good": 3, "bad": 1, "weird": 1})

        # Extreme metric-explosion outlier on a bad probe (+1e6): naive z-score would push
        # mean to +1e5 and give EVERY real winner negative advantage, killing 3x acceleration!
        # Macro-NGP MAD-robust advantage clips the outlier and keeps genuine winners positive.
        paired_pass = {
            "primary_metric": "passed",
            "pairs": [
                {"case_id": f"c{i}", "baseline": {"passed": i < 10}, "candidate": {"passed": i < 28}}
                for i in range(30)
            ],
        }
        results = {
            "round": 1,
            "paired_eval": paired_pass,
            "candidates": [
                {"id": "g1", "role": "good", "lineage": "l1", "mechanism": "vec_a", "score": 80.0, "oracle_passed": True},
                {"id": "g2", "role": "good", "lineage": "l2", "mechanism": "vec_b", "score": 82.0, "oracle_passed": True},
                {"id": "g3", "role": "good", "lineage": "l3", "mechanism": "vec_c", "score": 84.0, "oracle_passed": True},
                {"id": "g4", "role": "good", "lineage": "l4", "mechanism": "vec_d", "score": 86.0, "oracle_passed": True},
                {"id": "g5", "role": "good", "lineage": "l5", "mechanism": "vec_e", "score": 88.0, "oracle_passed": True},
                {"id": "g6", "role": "good", "lineage": "l6", "mechanism": "vec_f", "score": 90.0, "oracle_passed": True},
                {"id": "b1", "role": "bad", "lineage": "lb1", "mechanism": "bad_lock", "score": 50.0, "oracle_passed": True},
                {"id": "b2", "role": "bad", "lineage": "lb2", "mechanism": "bad_overfit", "score": 48.0, "oracle_passed": True},
                {"id": "b3_spike", "role": "bad", "lineage": "lb3", "mechanism": "bad_metric_spike", "score": 1e6, "oracle_passed": True},
                {"id": "w1", "role": "weird", "lineage": "lw1", "mechanism": "hilbert_weird", "score": 79.0, "oracle_passed": True},
            ],
        }
        res_path = self.tmp / "r1.json"
        res_path.write_text(json.dumps(results), encoding="utf-8")
        u1 = run_opt("rsi-step", "--state", str(state), "--results", str(res_path))
        self.assertEqual(u1.returncode, 0, u1.stderr)
        s1 = json.loads(u1.stdout)
        # All 3 distinct bad repulsion anchors retained; PERFITRSI gate approved promotion!
        self.assertEqual(len(s1["repulsion_anchors"]), 3)
        self.assertEqual(s1["rsi_gate"]["status"], "ready_for_human_review")
        self.assertEqual(s1["master_accepted_leader_id"], "g6")
        # Under MAD-robust advantage, real winners g4/g5/g6 stay accelerated despite b3=+1e6 spike!
        for wid in ("g4", "g5", "g6"):
            self.assertIn(wid, s1["good_accel_ids"])

        # Round 2 also passes -> hits instrument_cadence=2 -> next plan switches to instrument track!
        results2 = {
            "round": 2,
            "paired_eval": paired_pass,
            "candidates": [
                {"id": "g7", "role": "good", "lineage": "l7", "mechanism": "vec_f", "score": 90.0, "oracle_passed": True},
            ],
        }
        r2_path = self.tmp / "r2.json"
        r2_path.write_text(json.dumps(results2), encoding="utf-8")
        u2 = run_opt("rsi-step", "--state", str(state), "--results", str(r2_path))
        self.assertEqual(u2.returncode, 0, u2.stderr)
        self.assertTrue(json.loads(u2.stdout)["instrument_loop_due"])

        p3 = json.loads(run_opt("rsi-plan", "--state", str(state), "--round", "3").stdout)
        self.assertEqual(p3["loop_track"], "instrument")

    def test_perfitrsi_gate_alpha_spending_groups_cost_and_graded_hoeffding(self):
        # 20 wins, 5 losses out of 30 pairs (p ~ 0.00204): passes attempt 1 (alpha=0.025), blocked at attempt 10 (alpha=0.000455)
        pairs = []
        for i in range(30):
            if i < 20:
                b, c = False, True
            elif i < 25:
                b, c = True, False
            else:
                b, c = True, True
            pairs.append({
                "case_id": f"case_{i}",
                "group": "gA" if i < 15 else "gB",
                "baseline": {"passed": b, "tokens": 100, "wall_ms": 10.0},
                "candidate": {"passed": c, "tokens": 105, "wall_ms": 10.5},
            })
        doc_path = self.tmp / "pairs.json"
        doc_path.write_text(json.dumps({"primary_metric": "passed", "cost_metric": "tokens", "pairs": pairs}), encoding="utf-8")
        pol = {
            "min_pairs": 30, "gain_bps": 500, "protected_bps": 200, "cost_bps": 1000, "alpha_bps": 500,
            "measurement": {"repeats": 0, "latency_metric": "wall_ms", "groups": ["gA", "gB"], "min_group_pairs": 10, "max_group_loss_bps": 100},
        }
        pol_path = self.tmp / "pol.json"
        pol_path.write_text(json.dumps(pol), encoding="utf-8")

        g1 = run_opt("rsi-gate", "--input", str(doc_path), "--policy", str(pol_path), "--attempt", "1")
        self.assertEqual(g1.returncode, 0, g1.stdout + g1.stderr)
        self.assertEqual(json.loads(g1.stdout)["status"], "ready_for_human_review")

        g10 = run_opt("rsi-gate", "--input", str(doc_path), "--policy", str(pol_path), "--attempt", "10")
        self.assertEqual(g10.returncode, 1)
        rep10 = json.loads(g10.stdout)
        self.assertEqual(rep10["status"], "blocked")
        self.assertEqual(rep10["review"]["verdict"], "insufficient_evidence")

        # Cost explosion blocks gate even at attempt 1
        bad_cost_pairs = json.loads(doc_path.read_text(encoding="utf-8"))
        for row in bad_cost_pairs["pairs"]:
            row["candidate"]["tokens"] = 500
        bc_path = self.tmp / "bad_cost.json"
        bc_path.write_text(json.dumps(bad_cost_pairs), encoding="utf-8")
        gbc = run_opt("rsi-gate", "--input", str(bc_path), "--policy", str(pol_path), "--attempt", "1")
        self.assertEqual(gbc.returncode, 1)
        self.assertTrue(json.loads(gbc.stdout)["review"]["guards"]["cost"]["breach"])

        # Graded Hoeffding repeats=2 mode
        graded_pairs = {
            "primary_metric": "quality",
            "pairs": [
                {
                    "case_id": f"q{i}",
                    "baseline": {"judge_version": "j/v1", "quality": [0.3, 0.3]},
                    "candidate": {"judge_version": "j/v1", "quality": [0.9, 0.9]},
                }
                for i in range(40)
            ],
        }
        g_doc = self.tmp / "graded.json"
        g_doc.write_text(json.dumps(graded_pairs), encoding="utf-8")
        g_pol = self.tmp / "graded_pol.json"
        g_pol.write_text(json.dumps({
            "min_pairs": 30, "gain_bps": 500, "alpha_bps": 500,
            "measurement": {"repeats": 2, "judge_version": "j/v1"},
        }), encoding="utf-8")
        gg = run_opt("rsi-gate", "--input", str(g_doc), "--policy", str(g_pol), "--attempt", "1")
        self.assertEqual(gg.returncode, 0, gg.stdout + gg.stderr)
        self.assertEqual(json.loads(gg.stdout)["review"]["admission"]["method"], "one_sided_paired_hoeffding_fixed_n/v1")

    def test_perfitrsi_exact_early_stop_screen_and_session_cache_reuse(self):
        # 100 required + 100 control tasks; c1 fails required, c2 regresses control, c3 qualifies!
        parent_req = [i < 50 for i in range(100)]
        parent_ctrl = [i < 80 for i in range(100)]
        panel = {
            "context": "bench_v1",
            "parent_id": "parent",
            "candidates": ["c1_weak", "c2_ctrl_regress", "c3_winner"],
            "minimum_deltas": [5, 0],
            "batch_width": 8,
            "scores": {
                "parent": {"required": parent_req, "control": parent_ctrl},
                "c1_weak": {"required": [i < 20 for i in range(100)], "control": parent_ctrl},
                "c2_ctrl_regress": {"required": [i < 75 for i in range(100)], "control": [i < 40 for i in range(100)]},
                "c3_winner": {"required": [i < 90 for i in range(100)], "control": [i < 95 for i in range(100)]},
            },
        }
        p_path = self.tmp / "panel.json"
        cache_path = self.tmp / "screen_cache.json"
        p_path.write_text(json.dumps(panel), encoding="utf-8")

        r1 = run_opt("rsi-screen", "--panel", str(p_path), "--session-cache", str(cache_path), "--verify-exact")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        out1 = json.loads(r1.stdout)
        self.assertEqual(out1["terminal"], "qualified")
        self.assertEqual(out1["candidate"], "c3_winner")
        self.assertTrue(out1["exact_verified"])
        self.assertGreater(out1["savings_pct"], 25.0)

        # Second round reuses cached parent + candidate cells via SessionHistory -> huge cache hits & near-zero reads!
        r2 = run_opt("rsi-screen", "--panel", str(p_path), "--session-cache", str(cache_path), "--verify-exact")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        out2 = json.loads(r2.stdout)
        self.assertEqual(out2["candidate"], "c3_winner")
        self.assertTrue(out2["exact_verified"])
        self.assertLess(out2["cells_read"], out1["cells_read"] // 10)
        self.assertGreaterEqual(out2["cache_hits"], 200)

        # Fixed parent-order run followed by zero-budget replay hits 100% cache (0 new reads)
        r3 = run_opt("rsi-screen", "--panel", str(p_path), "--session-cache", str(cache_path), "--order", "parent", "--verify-exact")
        self.assertEqual(r3.returncode, 0, r3.stderr)
        r4 = run_opt("rsi-screen", "--panel", str(p_path), "--session-cache", str(cache_path), "--order", "parent", "--budget", "0", "--verify-exact")
        self.assertEqual(r4.returncode, 0, r4.stderr)
        out4 = json.loads(r4.stdout)
        self.assertEqual(out4["candidate"], "c3_winner")
        self.assertEqual(out4["cells_read"], 0)
        self.assertGreater(out4["cache_hits"], 200)

    def test_single_unblind_holdout_study_lock(self):
        reg = self.tmp / "study_reg.json"
        holdout = self.tmp / "holdout.json"
        holdout.write_text('["h1","h2","h3"]\n', encoding="utf-8")

        self.assertEqual(run_opt(
            "rsi-study-lock", "--registry", str(reg), "--action", "register",
            "--study-id", "study_01", "--cases-file", str(holdout),
        ).returncode, 0)
        self.assertEqual(run_opt(
            "rsi-study-lock", "--registry", str(reg), "--action", "unblind",
            "--study-id", "study_01", "--receipt-sha256", "abc123",
        ).returncode, 0)
        # Second unblind fails closed
        self.assertEqual(run_opt(
            "rsi-study-lock", "--registry", str(reg), "--action", "unblind",
            "--study-id", "study_01",
        ).returncode, 1)
        # Re-registering the same confirmation holdout hash under a new study fails closed
        self.assertEqual(run_opt(
            "rsi-study-lock", "--registry", str(reg), "--action", "register",
            "--study-id", "study_02", "--cases-file", str(holdout),
        ).returncode, 1)

    def test_evals_rsi_gate_check_script(self):
        skills = ["execution", "compete", "optimization", "learn", "looper"]
        base_rows, cand_rows = [], []
        for idx in range(30):
            sk = skills[idx % len(skills)]
            base_rows.append({"id": f"{sk}-{idx}", "skill": sk, "passed": idx < 10, "loaded_tokens": 2000, "wall_ms": 100})
            cand_rows.append({"id": f"{sk}-{idx}", "skill": sk, "passed": idx < 28, "loaded_tokens": 1800, "wall_ms": 95})
        bf = self.tmp / "base.json"
        cf = self.tmp / "cand.json"
        bf.write_text(json.dumps(base_rows), encoding="utf-8")
        cf.write_text(json.dumps(cand_rows), encoding="utf-8")
        res = subprocess.run([sys.executable, str(EVAL_GATE), "--baseline", str(bf), "--candidate", str(cf)],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(json.loads(res.stdout)["status"], "ready_for_human_review")


if __name__ == "__main__":
    unittest.main()
