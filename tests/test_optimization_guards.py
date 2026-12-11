from contextlib import redirect_stderr, redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from itertools import combinations, product
import json
import math
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("optimization_modes", ROOT / "optimization-cron-builder/scripts/optimization_modes.py")
modes = module_from_spec(SPEC)
SPEC.loader.exec_module(modes)


class OptimizationGuards(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.parser = modes.build_parser()
        self.template = json.loads((ROOT / "templates/rubric.json").read_text())
        self.rubric = self.root / "rubric.json"
        self.ledger = self.root / "ledger.tsv"

    def write(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def call(self, *args, reject=False):
        parsed = self.parser.parse_args(list(map(str, args)))
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            status = parsed.func(parsed)
        if reject:
            self.assertIn(status, (1, 2), out.getvalue())
            self.assertIn("ERROR:", err.getvalue())
            return
        self.assertEqual(status, 0, err.getvalue())
        return json.loads(out.getvalue())

    def freeze(self, rubric):
        self.write(self.rubric, rubric)
        return self.call("rubric-validate", "--rubric", self.rubric)["rubric_sha256"]

    def score(self, data, *args, reject=False):
        return self.call("rubric-score", "--rubric", self.rubric, "--round", 1,
                         "--grades", self.write("grades.json", data), *args, reject=reject)

    def test_linear_and_well_on_every_template_vector(self):
        criteria = self.template["criteria"]
        weights = [item["weight"] for item in criteria]
        vectors = list(product(range(3), repeat=len(criteria)))

        def sweep(spec):
            digest = self.freeze(spec)
            for levels in vectors:
                grades = [{"id": item["id"], "grade": "差中好"[level], "evidence": "fixture"}
                          for item, level in zip(criteria, levels)]
                yield self.score({"grades": grades}, "--expected-sha", digest)

        linear = [result["weighted_score"] for result in sweep(self.template)]
        well = dict(self.template, scoring="well-v1")
        scores = {}
        eligible = []
        for levels, baseline, result in zip(vectors, linear, sweep(well)):
            mean = sum(weight * level / 2 for weight, level in zip(weights, levels)) / sum(weights)
            variance = sum(weight * (level / 2 - mean) ** 2 for weight, level in zip(weights, levels)) / sum(weights)
            energy = (1 - mean) ** 2 + variance
            self.assertAlmostEqual(result["potential"], energy, places=12)
            self.assertEqual(result["linear_score"], baseline)
            self.assertAlmostEqual(baseline, 100 * mean)
            score = result["weighted_score"]
            self.assertAlmostEqual(score, 100 * (1 - math.sqrt(energy)), delta=0.00005001)
            self.assertTrue(0 <= score <= baseline <= 100)
            veto = any(not level and item.get("veto") for level, item in zip(levels, criteria))
            self.assertEqual(result["decision"], "veto_rejected" if veto else "keep")
            if veto:
                self.assertTrue(result["next_round_priority"][0]["veto"])
            else:
                eligible.append((baseline, score))
            scores[levels] = score
            for index, level in enumerate(levels):
                if level:
                    lower = levels[:index] + (level - 1,) + levels[index + 1:]
                    self.assertLess(scores[lower], score)
        self.assertEqual([scores[(level,) * len(criteria)] for level in range(3)], [0, 50, 100])
        differences = [(left[0] - right[0], left[1] - right[1]) for left, right in combinations(eligible, 2)]
        self.assertEqual(len(differences), 5778)
        self.assertEqual(sum(before * after < 0 for before, after in differences), 546)
        self.assertEqual(sum(before == 0 and after != 0 for before, after in differences), 166)
        scaled = [dict(item, weight=item["weight"] * 100) for item in criteria]
        self.assertEqual([row["weighted_score"] for row in sweep(dict(well, criteria=scaled))], list(scores.values()))

    def test_pin_conflicts_ledger_isolation_and_four_decimal_ties(self):
        digest = self.freeze(self.template)
        grades = [{"id": item["id"], "grade": "mid", "evidence": "receipt"} for item in self.template["criteria"]]
        data = {"grades": grades}
        self.write(self.rubric, dict(self.template, rubric_sha256=digest))
        self.score(data, reject=True)
        self.score(dict(data, rubric_sha256="0" * 64), "--expected-sha", digest, reject=True)
        linear = self.score(dict(data, rubric_sha256=digest), "--ledger", self.ledger)
        self.assertEqual(linear["scoring"], "linear")
        original = self.ledger.read_text()
        self.assertEqual(original.splitlines()[1].split("\t")[1], digest)
        well = self.freeze(dict(self.template, scoring="well-v1"))
        self.assertNotEqual(well, digest)
        self.score(dict(data, rubric_sha256=well), reject=True)
        self.score(data, "--expected-sha", digest, reject=True)
        locked = ["--expected-sha", well]
        self.score(data, *locked, "--ledger", self.ledger, reject=True)
        self.assertEqual(self.ledger.read_text(), original)
        self.ledger.write_text(original.replace(digest, well[:16]))
        self.score(data, *locked, "--ledger", self.ledger, reject=True)
        self.ledger.write_text(original.replace(digest, well).rstrip())
        self.score(data, *locked, "--ledger", self.ledger, reject=True)
        self.assertEqual(self.score(data, *locked, "--best-score", 49.99999)["decision"], "revert")
        self.assertEqual(self.score(data, *locked, "--best-score", 49.9999)["decision"], "keep")
        self.assertEqual(self.score(dict(data, guard_regressed=True), *locked)["decision"], "regressed_reverted")
        self.score(dict(data, guard_regressed="false"), *locked, reject=True)
        for invalid in (grades[:-1], grades + grades[:1], [dict(grades[0], grade="unknown"), *grades[1:]]):
            self.score({"grades": invalid}, *locked, reject=True)

    def test_documented_score_example(self):
        example = ROOT / "examples/rubric"
        digest = self.freeze(json.loads((example / "well.json").read_text()))
        for guide in ("rubric.md", "rubric.zh-CN.md"):
            self.assertIn(f"pin={digest}", (ROOT / "docs" / guide).read_text())
        for name, expected in (("split", 29.2893), ("balanced", 50)):
            result = self.score(json.loads((example / f"{name}.json").read_text()), "--expected-sha", digest)
            self.assertEqual(result["linear_score"], 50)
            self.assertEqual(result["weighted_score"], expected)

    def test_evidence_scale_and_weight_validation(self):
        criterion = self.template["criteria"][0]
        spec = {"criteria": [criterion], "grade_scale": {"poor": -2, "mid": 0, "good": 6}}
        grade = {"id": criterion["id"], "grade": "mid", "evidence": "gate.log"}
        for scoring in ("linear", "well-v1"):
            digest = self.freeze(dict(spec, scoring=scoring, criteria=[dict(criterion, weight=1e307)]))
            self.assertEqual(self.score({"grades": [grade]}, "--expected-sha", digest)["weighted_score"], 25)
            for empty in (None, False, [], {}, 1, "  "):
                data = {"grades": [dict(grade, evidence=empty)], "guard_regressed": True}
                result = self.score(data, "--expected-sha", digest)
                self.assertEqual(result["downgraded_missing_evidence"], 1)
                self.assertEqual(result["decision"], "veto_rejected")
        for invalid in (0, -1, True, float("inf"), float("nan"), 10**400):
            self.write(self.rubric, dict(spec, criteria=[dict(criterion, weight=invalid)]))
            self.call("rubric-validate", "--rubric", self.rubric, reject=True)
        self.write(self.rubric, dict(spec, scoring="well-v2"))
        self.call("rubric-validate", "--rubric", self.rubric, reject=True)

    def test_cartesian_axis_weighting_and_unrounded_priority(self):
        values = [{"id": "primary", "weight": 3}, {"id": "secondary"}]
        axes = [{"name": "area", "values": [{"id": "cli"}]}, {"name": "property", "values": values}]
        spec = {"axes": axes, "scoring": "well-v1"}
        built = self.call("rubric-cartesian", "--axes", self.write("axes", spec), "--out", self.rubric)
        grades = [{"id": "cli.primary", "grade": "good", "evidence": "fixture"}, {"id": "cli.secondary", "grade": "poor"}]
        result = self.score({"grades": grades}, "--expected-sha", built["rubric_sha256"])
        self.assertEqual((result["linear_score"], result["weighted_score"], result["axis_breakdown"]["axis0:cli"]), (75, 50, 50))
        grades[0]["grade"] = "mid"
        values[0]["weight"], values[1]["weight"] = 7e-9, 3e-9
        spec["normalize_weights"] = False
        built = self.call("rubric-cartesian", "--axes", self.write("axes", spec), "--out", self.rubric)
        result = self.score({"grades": grades}, "--expected-sha", built["rubric_sha256"])
        self.assertEqual(result["next_round_priority"][0]["id"], "cli.secondary")
        values[0].pop("id")
        self.call("rubric-cartesian", "--axes", self.write("axes", spec), "--out", self.rubric, reject=True)

    def test_ngp_invalid_batches_and_catastrophes(self):
        state = self.root / "state"
        self.call("ngp-init", "--zoo-size", 5, "--out", state)
        initial = state.read_bytes()
        leader = dict(id="leader", score=100, oracle_passed=True)

        def update(*others, reject=False):
            path = self.write("results", {"candidates": [leader, *others]})
            return self.call("ngp-update", "--state", state, "--results", path, "--inhibited-ledger", self.ledger, reject=reject)

        for invalid in (dict(score=101), dict(oracle_passed=True), dict(score=101, oracle_passed="false"),
                        dict(score=float("inf"), oracle_passed=True), dict(score=True, oracle_passed=True)):
            update(dict(id="invalid", **invalid), reject=True)
            self.assertEqual(state.read_bytes(), initial)
            self.assertFalse(self.ledger.exists())
        summary = update(dict(leader, id="declared", score=110, oracle_catastrophe=True),
                         dict(leader, id="legacy", score=120, catastrophe=True),
                         dict(leader, id="low", role="weird", score=1), dict(leader, id="grace", role="weird", score=95))
        self.assertEqual(summary["leader_id"], "leader")
        self.assertEqual(set(summary["survivor_ids"]), {"leader", "grace"})
        self.assertEqual(set(summary["bad_inhibited_ids"]), {"declared", "legacy", "low"})
        self.assertIn("catastrophe_evicted", self.ledger.read_text())
        self.assertNotIn("low", summary["contrastive_hint"]["push_toward"])

    def test_blind_aliases_vote_identity_and_seal_binding(self):
        fields = ["artifact_path", "diff_path", "oracle_receipt_path"]
        rounds = [dict(round=index, author="writer", oracle_passed=True, regressed=False,
                       **{field: f"writer/round_{index}/{field}" for field in fields}) for index in (0, 1)]
        private = self.root / "master_sealed_map.json"

        def seal(reject=False):
            manifest = dict(open_phase_complete=True, rounds=rounds, stop_reason="private reason")
            self.call("blind-seal", "--rounds-manifest", self.write("rounds", manifest), "--out-dir", self.root,
                      "--seed", 7, reject=reject)

        seal()
        public = (self.root / "blind_manifest.json").read_text()
        for secret in ("writer", "round_", "private reason"):
            self.assertNotIn(secret, public)
        self.assertEqual(len({row[key] for row in json.loads(public)["candidates"] for key in fields}), 6)
        sealed = json.loads(private.read_text())
        votes = []
        for row in sealed["candidates"]:
            for field in fields:
                self.assertEqual(row[field], rounds[row["round"]][field])
            votes.append(dict(candidate_id=row["candidate_id"], reviewer_id="reader", score=60 + row["round"], **{"pass": True}))

        def tally(rows, reject=False):
            data = dict(blind_manifest_sha256=sealed["blind_manifest_sha256"], verdicts=rows)
            return self.call("blind-unseal", "--sealed-map", private, "--verdicts", self.write("votes", data), reject=reject)

        self.assertEqual(tally(votes)["selected_round"], 1)
        for invalid in ({}, {"reviewer_id": " "}, {"reviewer_id": " reader "}, {"reviewer_id": "other", "pass": "false"},
                        {"reviewer_id": "other", "score": float("nan")}, {"reviewer_id": "other", "rank": True}):
            tally(votes + [dict(votes[0], **invalid)], reject=True)
        seal()
        tally(votes, reject=True)
        rounds[0]["author"] = ""
        seal(reject=True)
