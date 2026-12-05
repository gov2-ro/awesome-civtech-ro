"""Tests that keep the Baby INA deploy files honest (ina/deploy/; brief docs/briefs/baby-ina-deploy.md, part A). Stdlib only, offline, no VPS."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INA = ROOT / "ina"
DEPLOY = INA / "deploy"


def settings_read_by_server() -> set:
    return set(re.findall(r'"(INA_[A-Z_]+)"', (INA / "server.py").read_text(encoding="utf-8")))


def example_lines() -> dict:
    found = {}
    for line in (DEPLOY / "ina.env.example").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            name, _, value = line.partition("=")
            found[name] = value
    return found


def pin(path: Path) -> str:
    match = re.search(r'^# dependencies = \[.*"(mcp==[0-9][0-9A-Za-z.]*)".*\]', path.read_text(encoding="utf-8"), re.M)
    return match.group(1) if match else ""


class DeployFiles(unittest.TestCase):
    def test_the_example_holds_every_setting_of_the_server_and_no_other(self):
        self.assertEqual(set(example_lines()), settings_read_by_server())

    def test_the_example_values_follow_the_brief(self):
        values = example_lines()
        self.assertEqual(values["INA_INDEX"], "https://civtech.gov2.ro/ina/index.json")
        self.assertEqual(values["INA_ALLOWED_HOSTS"], "api-civtech.gov2.ro")
        self.assertEqual(values["INA_INDEX_MAX_AGE_S"], "86400")
        self.assertEqual(values["INA_LOG_CALLS"], "true")
        self.assertTrue(values["INA_CACHE_DIR"] and values["INA_LOG_DIR"])

    def test_the_example_is_a_valid_set_of_settings_for_the_server(self):
        import sys
        sys.path.insert(0, str(INA))
        import server
        settings = server.ServerSettings.from_env(example_lines(), http=True)
        self.assertEqual(settings.index_max_age_s, 86400)
        self.assertEqual(settings.allowed_hosts, ("api-civtech.gov2.ro",))

    def test_the_example_holds_no_secret(self):
        text = (DEPLOY / "ina.env.example").read_text(encoding="utf-8").lower()
        for word in ("key=", "token", "password", "secret="):
            self.assertNotIn(word, text)

    def test_the_mcp_pin_is_the_same_in_the_server_and_the_check(self):
        self.assertTrue(pin(INA / "server.py"))
        self.assertEqual(pin(INA / "server.py"), pin(INA / "check_server.py"))

    def test_the_unit_binds_to_the_loopback_address_only(self):
        unit = (DEPLOY / "baby-ina.service").read_text(encoding="utf-8")
        starts = [l for l in unit.splitlines() if l.startswith("ExecStart=")]
        self.assertEqual(len(starts), 1)
        self.assertRegex(starts[0], r"--http 127\.0\.0\.1:\d+\s*$")
        self.assertNotRegex(unit, r"0\.0\.0\.0|\[::\]|--host|--stdio")
        for line in unit.splitlines():
            if line.startswith("ExecStart="):
                self.assertIn("/opt/baby-ina/venv/bin/python", line, "the start uses the environment, not uv")
        for option in ("User=baby-ina", "MemoryMax=", "Restart=on-failure", "NoNewPrivileges=true", "ProtectSystem=strict", "PrivateTmp=true",
                       "EnvironmentFile=/etc/baby-ina/ina.env"):
            self.assertIn(option, unit)

    def test_the_unit_paths_match_the_settings_and_the_ingress_port_matches_the_unit(self):
        unit = (DEPLOY / "baby-ina.service").read_text(encoding="utf-8")
        values = example_lines()
        self.assertIn(f"CacheDirectory={Path(values['INA_CACHE_DIR']).name}", unit)
        self.assertEqual(Path(values["INA_CACHE_DIR"]).parent, Path("/var/cache"))
        self.assertIn(f"LogsDirectory={Path(values['INA_LOG_DIR']).name}", unit)
        port = re.search(r"--http 127\.0\.0\.1:(\d+)", unit).group(1)
        ingress = (DEPLOY / "cloudflared-ingress.yml").read_text(encoding="utf-8")
        self.assertIn(f"service: http://127.0.0.1:{port}", ingress)
        self.assertIn("hostname: api-civtech.gov2.ro", ingress)
        self.assertIn(values["INA_ALLOWED_HOSTS"], ingress)

    @unittest.skipUnless(shutil.which("bash"), "no bash")
    def test_deploy_script_dry_run_changes_nothing_and_refuses_a_missing_setting(self):
        script = str(DEPLOY / "deploy.sh")
        ok = subprocess.run(["bash", script, "--dry-run", "--env-file", str(DEPLOY / "ina.env.example")], capture_output=True, text=True)
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn(pin(INA / "server.py"), ok.stdout)
        self.assertIn("[dry-run] systemctl restart baby-ina", ok.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "ina.env"
            bad.write_text("".join(l + "\n" for l in (DEPLOY / "ina.env.example").read_text().splitlines() if not l.startswith("INA_ALLOWED_HOSTS=")))
            refused = subprocess.run(["bash", script, "--dry-run", "--env-file", str(bad)], capture_output=True, text=True)
            self.assertEqual(refused.returncode, 1)
            self.assertIn("INA_ALLOWED_HOSTS", refused.stderr)
        missing = subprocess.run(["bash", script, "--dry-run", "--env-file", "/nonexistent/ina.env"], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 1)

    @unittest.skipUnless(shutil.which("bash"), "no bash")
    def test_deploy_script_syntax(self):
        self.assertEqual(subprocess.run(["bash", "-n", str(DEPLOY / "deploy.sh")], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
