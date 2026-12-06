"""Score the exact pytest node IDs declared in a ContractForge package."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


class Results:
    def __init__(self):
        self.seen = set()
        self.passed = set()

    def pytest_runtest_logreport(self, report):
        self.seen.add(report.nodeid)
        if report.when == "call" and report.passed and not hasattr(report, "wasxfail"):
            self.passed.add(report.nodeid)
        if report.failed or report.skipped:
            self.passed.discard(report.nodeid)

    def pytest_sessionfinish(self, session, exitstatus):
        Path(os.environ["CF_RESULTS"]).write_text(json.dumps({
            "seen": sorted(self.seen), "passed": sorted(self.passed)
        }))


def suite(root, target, manifest, allow_failures):
    required = json.loads((HERE / manifest).read_text())
    if not required or len(set(required)) != len(required):
        raise ValueError(f"Empty or duplicate test IDs in {manifest}")
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "results.json"
        env = dict(os.environ, CF_RESULTS=str(report), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
        run = subprocess.run([sys.executable, __file__, "--collect-results",
                              "--rootdir", str(root), "-q", str(target)], cwd=root, env=env)
        if run.returncode not in ((0, 1) if allow_failures else (0,)):
            return 0.0
        results = json.loads(report.read_text())
    if not set(required).issubset(results["seen"]):
        return 0.0
    return len(set(required).intersection(results["passed"])) / len(required)


def grade(app, reward):
    reward.parent.mkdir(parents=True, exist_ok=True)
    reward.write_text("0\n")
    if suite(app, app / "tests", "pass_to_pass.json", False) == 1:
        score = suite(HERE, HERE / "test_feature.py", "fail_to_pass.json", True)
        reward.write_text(f"{score}\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--collect-results"]:
        import pytest
        sys.exit(pytest.main(sys.argv[2:], plugins=[Results()]))
    grade(Path(sys.argv[1]), Path(sys.argv[2]))
