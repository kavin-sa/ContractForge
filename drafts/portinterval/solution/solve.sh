#!/bin/sh
set -eu
cd /app
cat >> src/click/types.py <<'END'

class PortInterval(ParamType):
    name = "portinterval"
    def convert(self, value, param, ctx):
        import re
        if isinstance(value, str):
            m = re.fullmatch(r'([0-9]+)\.\.([0-9]+)', value)
            if m:
                a,b = map(int,m.groups())
                if 1 <= a <= b <= 65535: return (a,b)
        self.fail("Invalid value", param, ctx)
END
echo 'from .types import PortInterval as PortInterval' >> src/click/__init__.py
