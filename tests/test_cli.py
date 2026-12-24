import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from network_lab.cli import MAX_JSON_DEPTH, load_json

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

class JsonNestingLimitTests(unittest.TestCase):
    def _run_plan(self, payload):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "segments.json"
            fixture.write_text(payload, encoding="utf-8")
            return subprocess.run([sys.executable, "-m", "network_lab", "plan", "--parent", "10.2.0.0/24", "--segments", str(fixture)], cwd=ROOT, text=True, capture_output=True)

    def assertControlledInputError(self, result):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("maximum nesting depth", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("RecursionError", result.stderr)

    def test_plan_rejects_100000_level_nesting_as_input_error(self):
        self.assertControlledInputError(self._run_plan("[" * 100_000 + "]" * 100_000))

    def test_policy_rejects_100000_level_nesting_as_input_error(self):
        payload = '{"a":' * 100_000 + "0" + "}" * 100_000
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "rules.json"
            fixture.write_text(payload, encoding="utf-8")
            result = subprocess.run([sys.executable, "-m", "network_lab", "policy-check", "--rules", str(fixture), "--source", "USERS", "--destination", "DB", "--protocol", "tcp", "--port", "5432"], cwd=ROOT, text=True, capture_output=True)
        self.assertControlledInputError(result)

    def test_depth_limit_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "payload.json"
            fixture.write_text("[" * MAX_JSON_DEPTH + "]" * MAX_JSON_DEPTH, encoding="utf-8")
            parsed = load_json(str(fixture))
            fixture.write_text("[" * (MAX_JSON_DEPTH + 1) + "]" * (MAX_JSON_DEPTH + 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "maximum nesting depth"):
                load_json(str(fixture))
        self.assertIsInstance(parsed, list)

    def test_brackets_inside_strings_do_not_count_towards_depth(self):
        content = "[" * (MAX_JSON_DEPTH * 100) + "]" * (MAX_JSON_DEPTH * 100)
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / "payload.json"
            fixture.write_text(json.dumps([content]), encoding="utf-8")
            parsed = load_json(str(fixture))
        self.assertEqual(parsed, [content])

if __name__ == "__main__":
    unittest.main()
