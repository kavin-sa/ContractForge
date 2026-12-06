#!/bin/sh
set -eu
cd /app
cat >> src/click/types.py <<'END'

class EscapedList(ParamType):
    name = "escapedlist"
    def convert(self, value, param, ctx):
        import re
        if isinstance(value, str):
            parts = ['']
            escaped = False
            for ch in value:
                if escaped:
                    if ch not in (',', chr(92)): break
                    parts[-1] += ch
                    escaped = False
                elif ch == chr(92): escaped = True
                elif ch == ',': parts.append('')
                else: parts[-1] += ch
            else:
                if not escaped: return tuple(parts)
        self.fail("Invalid value", param, ctx)
END
echo 'from .types import EscapedList as EscapedList' >> src/click/__init__.py
