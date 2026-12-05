"""Create independent draft parameter-type tasks on the pinned Click checkout."""
import json
import subprocess
from pathlib import Path

PIN = "8b19813f2bfca99f1018a587a8cf54fc959f2e5d"
REPO = Path("repositories/click")
# Each brief, implementation and example set is authored. Packaging is automatic.
SPECS = [
 ("DurationSeconds", "Accept one or more ASCII digits followed by s, m or h. Return integer seconds.", "m = re.fullmatch(r'([0-9]+)([smh])', value)\nif m: return int(m[1]) * {'s':1,'m':60,'h':3600}[m[2]]", {"0s":0,"02m":120,"3h":10800}, ["2","-1s","1.2m"]),
 ("PortInterval", "Accept two ASCII decimal ports separated by two dots. Return an inclusive (low, high) tuple when 1 <= low <= high <= 65535.", "m = re.fullmatch(r'([0-9]+)\\.\\.([0-9]+)', value)\nif m:\n    a,b = map(int,m.groups())\n    if 1 <= a <= b <= 65535: return (a,b)", {"1..65535":(1,65535),"80..80":(80,80)}, ["0..2","4..3","80","1..65536"]),
 ("EscapedList", "Split on unescaped commas, including empty fields. Backslash escapes comma or backslash. Reject any other escape and a trailing backslash. Return a tuple.", """parts = ['']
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
    if not escaped: return tuple(parts)""", {"a,b":("a","b"),"a\\,b,,":("a,b","",""),"":("",),"a\\\\b":("a\\b",)}, ["a\\","x\\q"]),
 ("ByteQuantity", "Accept ASCII decimal digits followed by B, KiB or MiB. Return the byte count using powers of 1024. Suffix matching is case sensitive.", "m = re.fullmatch(r'([0-9]+)(B|KiB|MiB)', value)\nif m: return int(m[1]) * {'B':1,'KiB':1024,'MiB':1048576}[m[2]]", {"0B":0,"2KiB":2048,"3MiB":3145728}, ["2KB","2kib","-2B"]),
 ("KeyValueMap", "Parse comma-separated key=value fields into a dict. Keys match [A-Za-z_][A-Za-z_0-9]*. Reject duplicate keys. Values may be empty or contain equals signs.", """result = {}
for field in value.split(','):
    key, sep, val = field.partition('=')
    if not sep or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',key) or key in result: break
    result[key] = val
else: return result""", {"a=,b=x=y":{"a":"","b":"x=y"},"_2=v":{"_2":"v"}}, ["a=1,a=2","1x=y","x","a=b,"])
]

def write(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    if name.endswith('.sh'): path.chmod(0o755)

def build():
    import textwrap
    assert subprocess.check_output(['git','-C',REPO,'rev-parse','HEAD'],text=True).strip() == PIN
    for name, brief, body, good, bad in SPECS:
        root = Path('drafts') / name.lower()
        write(root,'instruction.md',f'In pallets/click at {PIN}, expose click.{name} as a ParamType subclass with a zero-argument constructor. {brief} Raise click.BadParameter for malformed strings and non-string input to convert.\n')
        impl = f'\nclass {name}(ParamType):\n    name = "{name.lower()}"\n    def convert(self, value, param, ctx):\n        import re\n        if isinstance(value, str):\n' + textwrap.indent(body,'            ') + '\n        self.fail("Invalid value", param, ctx)\n'
        write(root,'solution/solve.sh',f"#!/bin/sh\nset -eu\ncd /app\ncat >> src/click/types.py <<'END'\n{impl}END\necho 'from .types import {name} as {name}' >> src/click/__init__.py\n")
        write(root,'tests/test_feature.py',f'import click\nimport pytest\n\n@pytest.mark.parametrize("raw, expected", {list(good.items())!r})\ndef test_valid(raw, expected):\n    assert click.{name}().convert(raw,None,None) == expected\n\n@pytest.mark.parametrize("raw", {bad+[42]!r})\ndef test_invalid(raw):\n    with pytest.raises(click.BadParameter): click.{name}().convert(raw,None,None)\n')
        write(root,'environment/Dockerfile',f'FROM python:3.12.16\nRUN git clone https://github.com/pallets/click.git /app && git -C /app checkout --detach {PIN}\nWORKDIR /app\nRUN pip install pytest==9.2.0 -e .\n')
        write(root,'tests/test.sh','#!/bin/sh\nset -eu\ncd /app\nmkdir -p /logs/verifier\necho 0 > /logs/verifier/reward.txt\npython -m pytest -q /tests/test_feature.py && python -m pytest -q tests && echo 1 > /logs/verifier/reward.txt\n')
        write(root,'tests/Dockerfile',(root/'environment/Dockerfile').read_text() + 'COPY . /tests/\n')
        write(root,'task.toml',f'schema_version = "1.4"\nartifacts = ["/app/src/click"]\n[task]\nname = "contractforge/{name.lower()}"\n[verifier]\nenvironment_mode = "separate"\n')

if __name__ == '__main__': build()
