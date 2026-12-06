#!/bin/sh
set -eu
cd /app
cat >> src/click/types.py <<'END'

class DurationSeconds(ParamType):
    name = "durationseconds"
    def convert(self, value, param, ctx):
        import re
        if isinstance(value, str):
            m = re.fullmatch(r'([0-9]+)([smh])', value)
            if m: return int(m[1]) * {'s':1,'m':60,'h':3600}[m[2]]
        self.fail("Invalid value", param, ctx)
END
echo 'from .types import DurationSeconds as DurationSeconds' >> src/click/__init__.py
