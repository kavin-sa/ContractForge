#!/bin/sh
set -eu
cd /app
cat >> src/click/types.py <<'END'

class KeyValueMap(ParamType):
    name = "keyvaluemap"
    def convert(self, value, param, ctx):
        import re
        if isinstance(value, str):
            result = {}
            for field in value.split(','):
                key, sep, val = field.partition('=')
                if not sep or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',key) or key in result: break
                result[key] = val
            else: return result
        self.fail("Invalid value", param, ctx)
END
echo 'from .types import KeyValueMap as KeyValueMap' >> src/click/__init__.py
