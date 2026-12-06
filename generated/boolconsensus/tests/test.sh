#!/bin/sh
set -eu
exec python /tests/grade_task.py /app /logs/verifier/reward.txt
