#!/bin/sh
set -eu
cd /app
mkdir -p /logs/verifier
reward=/logs/verifier/reward.txt
echo 0 > "$reward"
python -m pytest -q tests || exit 0
python -m pytest -q /tests/test_feature.py --junitxml=/tmp/features.xml || [ "$?" = 1 ]
python - <<'PY'
import json
from pathlib import Path
from xml.etree import ElementTree
cases = ElementTree.parse('/tmp/features.xml').findall('.//testcase')
required = json.loads(Path('/tests/fail_to_pass.json').read_text())
if len(cases) == len(required) and required:
    passed = sum(all(case.find(tag) is None for tag in ('failure','error','skipped')) for case in cases)
    Path('/logs/verifier/reward.txt').write_text(str(passed / len(required)))
PY
