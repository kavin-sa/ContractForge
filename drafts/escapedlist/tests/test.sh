#!/bin/sh
set -eu
cd /app
mkdir -p /logs/verifier
echo 0 > /logs/verifier/reward.txt
python -m pytest -q /tests/test_feature.py && python -m pytest -q tests && echo 1 > /logs/verifier/reward.txt
