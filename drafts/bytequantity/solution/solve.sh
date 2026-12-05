#!/bin/sh
set -eu
cd /app
cat >> src/click/types.py <<'END'

class ByteQuantity(ParamType):
    name = "bytequantity"
    def convert(self, value, param, ctx):
        import re
        if isinstance(value, str):
            m = re.fullmatch(r'([0-9]+)(B|KiB|MiB)', value)
            if m: return int(m[1]) * {'B':1,'KiB':1024,'MiB':1048576}[m[2]]
        self.fail("Invalid value", param, ctx)
END
echo 'from .types import ByteQuantity as ByteQuantity' >> src/click/__init__.py
