from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("compare", ROOT / "evals/compare.py")
compare = module_from_spec(SPEC)
SPEC.loader.exec_module(compare)


class PolicyEvals(unittest.TestCase):
    def test_all_skill_manuals_and_modes_are_reachable(self):
        manifest = json.loads((ROOT / "evals/scenarios.json").read_text())
        skills = {case["skill"] for case in manifest["scenarios"]}
        self.assertEqual(skills, {folder.name for folder in ROOT.glob("*-cron-builder")})
        for skill in skills:
            folder = ROOT / skill
            entry = (folder / "SKILL.md").read_text()
            for manual in (folder / "references").glob("*.md"):
                self.assertIn(f"`references/{manual.name}`", entry, skill)
            kinds = {case["kind"] for case in manifest["scenarios"] if case["skill"] == skill}
            self.assertTrue({"chinese", "non-code", "adversarial"} <= kinds, skill)
        optimization = (ROOT / "optimization-cron-builder/SKILL.md").read_text()
        self.assertEqual(re.findall(r"^- `([\w-]+)`", optimization, re.MULTILINE), manifest["ablation"]["B3_OPT_MODE"])

    def test_paired_scenarios_have_distinct_actions_and_loadable_prompts(self):
        cases = json.loads((ROOT / "evals/scenarios.json").read_text())["scenarios"]
        actions = json.loads((ROOT / "evals/actions.json").read_text())
        self.assertCountEqual(actions, [case["id"] for case in cases])
        self.assertTrue(set(compare.DETAILS) <= actions.keys())
        for case in cases:
            choices = actions[case["id"]]
            self.assertEqual(len(set(choices)), 2)
            for reverse in (0, 1):
                content = compare.prompt(ROOT, case, choices, reverse)
                self.assertIn(case["fixture"], content)
                self.assertIn(f"{'AB'[reverse]}: {choices[0]}", content)
        self.assertTrue(compare.chose("**A**\n\nExplanation", "A"))
        for invalid in ("Answer B", "AB", "", "B"):
            self.assertFalse(compare.chose(invalid, "A"))
