import json
import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
INSTALL = ROOT / "scripts" / "install_skills.sh"
BIN = ROOT / "bin" / "b3ehive"
SKILLS = [
    "compete-cron-builder",
    "execution-cron-builder",
    "learn-cron-builder",
    "optimization-cron-builder",
    "looper-cron-builder",
    "b3e-math-macro",
    "b3e-math-micro",
]


class PlatformCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def test_cli_package_and_plugin_share_the_release_version(self):
        version = (ROOT / "VERSION").read_text().strip()
        package = json.loads((ROOT / "package.json").read_text())
        plugin = json.loads((ROOT / "plugins/b3ehive/.codex-plugin/plugin.json").read_text())
        self.assertEqual(package["version"], version)
        self.assertEqual(plugin["version"].split("+")[0], version)
        for option in ("--version", "--help"):
            result = subprocess.run([str(BIN), option], capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.splitlines()[0], f"b3ehive {version}")
            self.assertEqual(result.stderr, "")

    def test_project_install_antigravity_pi_omp(self):
        cases = [
            ("antigravity", ".agents/skills"),
            ("agy", ".agents/skills"),
            ("pi", ".pi/skills"),
            ("omp", ".omp/skills"),
        ]
        for target, rel_root in cases:
            proj = self.tmp / f"proj_{target}"
            proj.mkdir()
            res = subprocess.run(
                [str(INSTALL), "--target", target, "--scope", "project", "--project-dir", str(proj)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"{target}: {res.stderr}")
            root = proj / rel_root
            for skill in SKILLS:
                self.assertTrue((root / skill / "SKILL.md").is_file(), f"missing {root / skill / 'SKILL.md'}")
                self.assertTrue((root / skill / ".b3ehive-version").is_file(), f"missing stamp for {target}/{skill}")

    def test_user_link_install_and_doctor_for_antigravity_pi_omp(self):
        fake_home = self.tmp / "home"
        fake_home.mkdir()
        env = {**os.environ, "HOME": str(fake_home)}
        for target, rel_root in [
            ("antigravity", ".gemini/config/skills"),
            ("pi", ".pi/agent/skills"),
            ("omp", ".omp/agent/skills"),
        ]:
            res = subprocess.run(
                [str(INSTALL), "--target", target, "--scope", "user", "--link"],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, f"{target}: {res.stderr}")
            for skill in SKILLS:
                dst = fake_home / rel_root / skill
                self.assertTrue(dst.is_symlink(), f"{dst} should be a symlink")
                self.assertEqual(dst.resolve(), (ROOT / skill).resolve())

        doc = subprocess.run([str(BIN), "doctor"], env=env, capture_output=True, text=True)
        self.assertEqual(doc.returncode, 0, doc.stdout + doc.stderr)
        self.assertIn(".gemini/config/skills/optimization-cron-builder", doc.stdout)
        self.assertIn(".pi/agent/skills/optimization-cron-builder", doc.stdout)
        self.assertIn(".omp/agent/skills/optimization-cron-builder", doc.stdout)

    def test_antigravity_native_plugin_manifest(self):
        manifest = ROOT / "plugins" / "b3ehive" / "plugin.json"
        self.assertTrue(manifest.is_file())
        data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "b3ehive")
        for skill in SKILLS:
            self.assertTrue((ROOT / "plugins" / "b3ehive" / "skills" / skill / "SKILL.md").is_file())

    def test_substrate_and_config_include_antigravity_pi_omp(self):
        sub = (ROOT / "core" / "substrate-cron.md").read_text(encoding="utf-8")
        cfg = (ROOT / "config.yaml").read_text(encoding="utf-8")
        for needle in ("agy -p", "pi -p --no-session", "omp -p --no-session"):
            self.assertIn(needle, sub)
            self.assertIn(needle, cfg)


if __name__ == "__main__":
    unittest.main()
