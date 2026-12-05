"""Record precise upstream node IDs that passed the baseline call phase."""
import json
import os
from pathlib import Path

passed = set()

def pytest_runtest_logreport(report):
    if report.when == "call" and report.passed and not hasattr(report, "wasxfail"):
        passed.add(report.nodeid)
    if report.failed or report.skipped:
        passed.discard(report.nodeid)

def pytest_sessionfinish(session, exitstatus):
    if exitstatus == 0:
        Path(os.environ["CF_BASELINE_REPORT"]).write_text(json.dumps(sorted(passed), indent=2))
