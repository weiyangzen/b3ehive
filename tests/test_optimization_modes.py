import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "optimization-cron-builder" / "scripts" / "optimization_modes.py"
BIN = ROOT / "bin" / "b3ehive"


def run_opt(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


class OptimizationModesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    # -------------------------------------------------------------------------
    # Mode 1.X: NGP-Boost (3-good [3x] / 1-bad [inhibit] / 1-weird [grace] + zoo Z)
    # -------------------------------------------------------------------------
    def test_ngp_boost_portfolio_zoo_cap_inhibition_and_weird_overtake(self):
        state_path = self.tmp / "zoo.json"
        ledger_path = self.tmp / "ngp_zoo_ledger.tsv"
        inhibited_path = self.tmp / "ngp_inhibited.tsv"

        r_init = run_opt("ngp-init", "--zoo-size", "4", "--grace-rounds", "2", "--out", str(state_path))
        self.assertEqual(r_init.returncode, 0, r_init.stderr)

        r_plan = run_opt("ngp-plan", "--state", str(state_path), "--round", "1")
        self.assertEqual(r_plan.returncode, 0, r_plan.stderr)
        plan = json.loads(r_plan.stdout)
        self.assertEqual(plan["counts"], {"good": 3, "bad": 1, "weird": 1})
        roles = [s["role"] for s in plan["slots"]]
        self.assertEqual(roles.count("good"), 3)
        self.assertEqual(roles.count("bad"), 1)
        self.assertEqual(roles.count("weird"), 1)
        for s in plan["slots"]:
            if s["role"] == "good":
                self.assertEqual(s["step_mult"], 3.0)
            elif s["role"] == "bad":
                self.assertLessEqual(s["step_mult"], 0.35)
            elif s["role"] == "weird":
                self.assertEqual(s["grace_rounds"], 2)

        # Round 1: 3 good, 1 bad (inhibited), 1 weird (slightly subprime -> survives via grace)
        r1 = {
            "round": 1,
            "candidates": [
                {"id": "c_g1", "role": "good", "lineage": "lin_cache", "mechanism": "cache_tiling", "tags": ["cache", "tile"], "score": 82.0, "oracle_passed": True},
                {"id": "c_g2", "role": "good", "lineage": "lin_vec", "mechanism": "simd_unroll", "tags": ["simd", "unroll"], "score": 85.0, "oracle_passed": True},
                {"id": "c_g3", "role": "good", "lineage": "lin_soup", "mechanism": "tile_simd_soup", "tags": ["cache", "simd"], "score": 84.0, "oracle_passed": True},
                {"id": "c_b1", "role": "bad", "lineage": "lin_naive_lock", "mechanism": "coarse_mutex", "tags": ["mutex"], "score": 60.0, "oracle_passed": True, "reason": "lock contention spike"},
                {"id": "c_w1", "role": "weird", "lineage": "lin_fractal", "mechanism": "hilbert_curve_layout", "tags": ["hilbert", "space_filling"], "score": 76.0, "oracle_passed": True},
            ],
        }
        r1_path = self.tmp / "r1.json"
        r1_path.write_text(json.dumps(r1), encoding="utf-8")

        u1 = run_opt("ngp-update", "--state", str(state_path), "--results", str(r1_path),
                     "--ledger", str(ledger_path), "--inhibited-ledger", str(inhibited_path))
        self.assertEqual(u1.returncode, 0, u1.stderr)
        s1 = json.loads(u1.stdout)
        self.assertLessEqual(s1["pool_size"], 4)
        self.assertEqual(s1["leader_id"], "c_g2")
        self.assertIn("c_g2", s1["good_accel_ids"])
        self.assertIn("c_b1", s1["bad_inhibited_ids"])
        self.assertIn("c_w1", s1["weird_trial_ids"])
        self.assertIn("c_w1", s1["survivor_ids"])  # weird protected by grace + diversity!
        self.assertNotIn("c_b1", s1["survivor_ids"])
        self.assertIn("coarse_mutex", s1["contrastive_hint"]["push_away_from"])

        # Round 2: retrying inhibited lineage without new_evidence is blocked; weird child overtakes leader!
        r2 = {
            "round": 2,
            "candidates": [
                {"id": "c_retry_bad", "role": "good", "lineage": "lin_naive_lock", "mechanism": "coarse_mutex", "score": 99.0, "oracle_passed": True, "new_evidence": False},
                {"id": "c_g4", "role": "good", "lineage": "lin_vec", "mechanism": "simd_unroll_v2", "tags": ["simd"], "score": 87.0, "oracle_passed": True},
                {"id": "c_w2_breakthrough", "role": "weird", "origin_role": "weird", "lineage": "lin_fractal", "mechanism": "hilbert_curve_v2", "tags": ["hilbert"], "score": 94.0, "oracle_passed": True},
                {"id": "c_w_catastrophe", "role": "weird", "lineage": "lin_bad_weird", "mechanism": "unsafe_cast", "score": 10.0, "oracle_passed": False, "catastrophe": True},
            ],
        }
        r2_path = self.tmp / "r2.json"
        r2_path.write_text(json.dumps(r2), encoding="utf-8")

        u2 = run_opt("ngp-update", "--state", str(state_path), "--results", str(r2_path),
                     "--ledger", str(ledger_path))
        self.assertEqual(u2.returncode, 0, u2.stderr)
        s2 = json.loads(u2.stdout)
        self.assertLessEqual(s2["pool_size"], 4)
        self.assertIn("c_retry_bad", s2["blocked_inhibited"])
        self.assertEqual(s2["leader_id"], "c_w2_breakthrough")
        self.assertTrue(s2["subprime_overtake"])
        self.assertIn("c_w2_breakthrough", s2["good_accel_ids"])
        self.assertNotIn("c_w_catastrophe", s2["survivor_ids"])
        self.assertTrue(ledger_path.is_file())
        self.assertEqual(len(ledger_path.read_text().strip().splitlines()), 3)

    # -------------------------------------------------------------------------
    # Mode 2: Closed-Loop Weighted Rubric (Cartesian + good/mid/poor + veto)
    # -------------------------------------------------------------------------
    def test_rubric_cartesian_evidence_downgrade_veto_and_tamper_guard(self):
        axes = {
            "title": "API x Property Rubric",
            "axes": [
                {"name": "Surface", "values": [
                    {"id": "core", "label": "Core", "weight": 2.0},
                    {"id": "cli", "label": "CLI", "weight": 1.0},
                ]},
                {"name": "Property", "values": [
                    {"id": "correctness", "label": "Correctness", "weight": 2.0},
                    {"id": "ergonomics", "label": "Ergonomics", "weight": 1.0},
                ]},
            ],
            "excluded_cells": [
                {"axis_tuple": ["cli", "ergonomics"], "reason": "DECIDE exclude cli.ergonomics for unit test"}
            ],
            "cell_overrides": {
                "core.correctness": {"check_type": "gate", "oracle": "make test", "veto": True},
            },
        }
        axes_path = self.tmp / "axes.json"
        rubric_path = self.tmp / "rubric.json"
        ledger_path = self.tmp / "rubric_scores.tsv"
        axes_path.write_text(json.dumps(axes), encoding="utf-8")

        rc = run_opt("rubric-cartesian", "--axes", str(axes_path), "--out", str(rubric_path))
        self.assertEqual(rc.returncode, 0, rc.stderr)
        built = json.loads(rc.stdout)
        self.assertEqual(built["criteria_count"], 3)
        self.assertEqual(built["excluded_count"], 1)
        sha = built["rubric_sha256"]

        rv = run_opt("rubric-validate", "--rubric", str(rubric_path))
        self.assertEqual(rv.returncode, 0, rv.stderr)
        self.assertEqual(json.loads(rv.stdout)["rubric_sha256"], sha)

        # Round 1: Chinese grades 好/中/差; core.ergonomics claims "好" WITHOUT evidence -> downgraded to poor!
        g1 = {
            "rubric_sha256": sha,
            "grades": [
                {"id": "core.correctness", "grade": "好", "evidence": "receipts/test_r1.log"},
                {"id": "core.ergonomics", "grade": "好", "evidence": ""},
                {"id": "cli.correctness", "grade": "中", "evidence": "receipts/cli_r1.log"},
            ],
        }
        g1_path = self.tmp / "g1.json"
        g1_path.write_text(json.dumps(g1, ensure_ascii=False), encoding="utf-8")
        s1_res = run_opt("rubric-score", "--rubric", str(rubric_path), "--grades", str(g1_path),
                         "--round", "1", "--ledger", str(ledger_path))
        self.assertEqual(s1_res.returncode, 0, s1_res.stderr)
        s1 = json.loads(s1_res.stdout)
        self.assertEqual(s1["downgraded_missing_evidence"], 1)
        self.assertEqual(s1["counts"], {"good": 1, "mid": 1, "poor": 1})
        self.assertFalse(s1["veto_failed"])
        self.assertEqual(s1["decision"], "keep")
        best = s1["weighted_score"]

        # Round 2: high score on non-veto items, but veto criterion core.correctness is poor -> veto_rejected!
        g2 = {
            "rubric_sha256": sha,
            "grades": [
                {"id": "core.correctness", "grade": "poor", "evidence": "receipts/test_fail.log"},
                {"id": "core.ergonomics", "grade": "good", "evidence": "review/r2.md"},
                {"id": "cli.correctness", "grade": "good", "evidence": "receipts/cli_r2.log"},
            ],
        }
        g2_path = self.tmp / "g2.json"
        g2_path.write_text(json.dumps(g2), encoding="utf-8")
        s2_res = run_opt("rubric-score", "--rubric", str(rubric_path), "--grades", str(g2_path),
                         "--round", "2", "--best-score", str(best), "--ledger", str(ledger_path))
        self.assertEqual(s2_res.returncode, 0, s2_res.stderr)
        s2 = json.loads(s2_res.stdout)
        self.assertTrue(s2["veto_failed"])
        self.assertEqual(s2["decision"], "veto_rejected")
        self.assertEqual(s2["next_round_priority"][0]["id"], "core.correctness")

        # Tamper test: mutating rubric weight without updating expected sha fails closed
        tampered = json.loads(rubric_path.read_text(encoding="utf-8"))
        tampered["criteria"][0]["weight"] = 0.01
        rubric_path.write_text(json.dumps(tampered), encoding="utf-8")
        t_res = run_opt("rubric-score", "--rubric", str(rubric_path), "--grades", str(g1_path),
                        "--round", "3", "--expected-sha", sha)
        self.assertNotEqual(t_res.returncode, 0)

    # -------------------------------------------------------------------------
    # Mode 3: Deferred Post-Hoc Blind Review (fails closed before open completes)
    # -------------------------------------------------------------------------
    def test_blind_review_defers_until_open_complete_and_detects_over_optimization(self):
        manifest = {
            "open_phase_complete": False,
            "rounds": [
                {"round": 0, "tree_sha": "sha0", "author": "actor_1", "artifact_path": "snap/r0", "oracle_passed": True, "regressed": False},
                {"round": 1, "tree_sha": "sha1", "author": "actor_1", "artifact_path": "snap/r1", "oracle_passed": True, "regressed": False},
                {"round": 2, "tree_sha": "sha2", "author": "actor_1", "artifact_path": "snap/r2", "oracle_passed": True, "regressed": False},
                {"round": 3, "tree_sha": "sha3", "author": "actor_1", "artifact_path": "snap/r3", "oracle_passed": True, "regressed": False},
            ],
        }
        m_path = self.tmp / "rounds.json"
        out_dir = self.tmp / "blind_pack"
        m_path.write_text(json.dumps(manifest), encoding="utf-8")

        # Must refuse while open_phase_complete is false
        early = run_opt("blind-seal", "--rounds-manifest", str(m_path), "--out-dir", str(out_dir), "--seed", "7")
        self.assertNotEqual(early.returncode, 0)
        self.assertIn("open_phase_complete", early.stderr)

        # Complete open phase and seal
        manifest["open_phase_complete"] = True
        manifest["rounds"][3]["regressed"] = False
        m_path.write_text(json.dumps(manifest), encoding="utf-8")
        sealed = run_opt("blind-seal", "--rounds-manifest", str(m_path), "--out-dir", str(out_dir), "--seed", "7")
        self.assertEqual(sealed.returncode, 0, sealed.stderr)

        blind_manifest = json.loads((out_dir / "blind_manifest.json").read_text(encoding="utf-8"))
        sealed_map = json.loads((out_dir / "master_sealed_map.json").read_text(encoding="utf-8"))
        # Reviewer-visible manifest must not leak round numbers or author ids
        for c in blind_manifest["candidates"]:
            self.assertNotIn("round", c)
            self.assertNotIn("author", c)
            self.assertNotIn("tree_sha", c)

        # Independent reviewer prefers round 2 over over-edited round 3; actor_1 self-vote is dropped
        round_to_cid = {c["round"]: c["candidate_id"] for c in sealed_map["candidates"]}
        verdicts = {
            "verdicts": [
                {"candidate_id": round_to_cid[0], "reviewer_id": "rev_x", "score": 60, "rank": 4, "pass": True},
                {"candidate_id": round_to_cid[1], "reviewer_id": "rev_x", "score": 78, "rank": 2, "pass": True},
                {"candidate_id": round_to_cid[2], "reviewer_id": "rev_x", "score": 93, "rank": 1, "pass": True},
                {"candidate_id": round_to_cid[3], "reviewer_id": "rev_x", "score": 74, "rank": 3, "pass": True},
                {"candidate_id": round_to_cid[3], "reviewer_id": "actor_1", "score": 100, "rank": 1, "pass": True},
            ]
        }
        v_path = self.tmp / "verdicts.json"
        v_path.write_text(json.dumps(verdicts), encoding="utf-8")

        sel_path = self.tmp / "selection.json"
        ledger_path = self.tmp / "blind_ledger.tsv"
        unsealed = run_opt("blind-unseal", "--sealed-map", str(out_dir / "master_sealed_map.json"),
                           "--verdicts", str(v_path), "--out", str(sel_path), "--ledger", str(ledger_path))
        self.assertEqual(unsealed.returncode, 0, unsealed.stderr)
        sel = json.loads(unsealed.stdout)
        self.assertEqual(sel["selected_round"], 2)
        self.assertTrue(sel["over_optimization_detected"])
        self.assertEqual(len(sel["dropped_self_votes"]), 1)
        self.assertTrue(sel["requires_master_fresh_rerun"])

    def test_blind_review_disqualifies_failed_or_regressed_round_even_with_top_score(self):
        manifest = {
            "open_phase_complete": True,
            "rounds": [
                {"round": 0, "tree_sha": "s0", "author": "a1", "artifact_path": "r0", "oracle_passed": True, "regressed": False},
                {"round": 1, "tree_sha": "s1", "author": "a1", "artifact_path": "r1", "oracle_passed": True, "regressed": False},
                {"round": 2, "tree_sha": "s2", "author": "a1", "artifact_path": "r2", "oracle_passed": True, "regressed": True},
            ],
        }
        m_path = self.tmp / "m2.json"
        out_dir = self.tmp / "bp2"
        m_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(run_opt("blind-seal", "--rounds-manifest", str(m_path), "--out-dir", str(out_dir), "--seed", "3").returncode, 0)
        sealed = json.loads((out_dir / "master_sealed_map.json").read_text(encoding="utf-8"))
        r2c = {c["round"]: c["candidate_id"] for c in sealed["candidates"]}
        verdicts = {
            "blind_manifest_sha256": sealed["blind_manifest_sha256"],
            "verdicts": [
                {"candidate_id": r2c[0], "reviewer_id": "rev", "score": 50, "rank": 3, "pass": True},
                {"candidate_id": r2c[1], "reviewer_id": "rev", "score": 82, "rank": 2, "pass": True},
                {"candidate_id": r2c[2], "reviewer_id": "rev", "score": 99, "rank": 1, "pass": True},
            ],
        }
        v_path = self.tmp / "v2.json"
        v_path.write_text(json.dumps(verdicts), encoding="utf-8")
        res = run_opt("blind-unseal", "--sealed-map", str(out_dir / "master_sealed_map.json"), "--verdicts", str(v_path))
        self.assertEqual(res.returncode, 0, res.stderr)
        sel = json.loads(res.stdout)
        self.assertEqual(sel["selected_round"], 1)
        disq = [r for r in sel["ranking"] if r["round"] == 2][0]
        self.assertFalse(disq["eligible"])
        self.assertEqual(disq["disqualified_reason"], "guard_regressed")

    def test_cli_bin_b3ehive_optimize_validates_template_rubric(self):
        res = subprocess.run(
            [str(BIN), "optimize", "rubric-validate", "--rubric", str(ROOT / "templates" / "rubric.json")],
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        out = json.loads(res.stdout)
        self.assertTrue(out["valid"])
        self.assertEqual(out["criteria_count"], 5)


if __name__ == "__main__":
    unittest.main()
