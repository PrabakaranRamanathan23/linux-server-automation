
import unittest
import subprocess
import sys
from pathlib import Path


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "scripts"
    / "healthcheck.py"
)


class TestHealthCheck(unittest.TestCase):

    def run_check(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30
        )

    def test_healthy_server(self):
        result = self.run_check()

        self.assertEqual(result.returncode, 0)
        self.assertIn(
            "Overall status: PASS",
            result.stdout
        )

    def test_disk_warning(self):
        result = self.run_check(
            "--warn", "30",
            "--critical", "90"
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn(
            "Overall status: WARN",
            result.stdout
        )

    def test_critical_disk_usage(self):
        result = self.run_check(
            "--warn", "20",
            "--critical", "30"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "Overall status: FAIL",
            result.stdout
        )

    def test_http_connection_failure(self):
        result = self.run_check(
            "--url",
            "http://127.0.0.1:9999/health"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "[FAIL] HTTP check failed",
            result.stdout
        )

    def test_invalid_thresholds(self):
        result = self.run_check(
            "--warn", "90",
            "--critical", "80"
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn(
            "Thresholds must satisfy",
            result.stderr
        )


if __name__ == "__main__":
    unittest.main()
