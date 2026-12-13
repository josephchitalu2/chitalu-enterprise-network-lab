import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class CliTests(unittest.TestCase):
    def test_plan_outputs_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "segments.json"
            fixture.write_text(json.dumps([{"name": "USERS", "hosts": 25}]), encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "network_lab", "plan", "--parent", "10.2.0.0/24", "--segments", str(fixture)], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["segments"][0]["network"], "10.2.0.0/27")

    def test_policy_cli_reports_default_deny(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "rules.json"
            fixture.write_text("[]", encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "network_lab", "policy-check", "--rules", str(fixture), "--source", "USERS", "--destination", "DB", "--protocol", "tcp", "--port", "5432"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["decision"], "DENY")

if __name__ == "__main__":
    unittest.main()
