"""Create independent draft parameter-type tasks on the pinned Click checkout."""
import json
import subprocess
from pathlib import Path

PIN = "8b19813f2bfca99f1018a587a8cf54fc959f2e5d"
REPO = Path("repositories/click")
def write(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data)
    if name.endswith('.sh'): path.chmod(0o755)

def build():
    import textwrap
    import os, sys, tempfile
    if subprocess.check_output(['git','-C',REPO,'rev-parse','HEAD'],text=True).strip() != PIN: raise ValueError("Unexpected Click commit")
    from factory import specs
    import difflib
    if subprocess.check_output(['git','-C',REPO,'status','--porcelain']).strip():
        raise ValueError('Clean Click checkout required')
    if subprocess.check_output(['git','-C',REPO,'remote','get-url','origin'],text=True).strip() != 'https://github.com/pallets/click.git':
        raise ValueError('Unexpected Click repository')
    with tempfile.TemporaryDirectory() as temp:
        report = Path(temp)/'passed.json'
        env = dict(os.environ, CF_BASELINE_REPORT=str(report), PYTHONPATH=str(Path(__file__).resolve().parent), PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
        subprocess.run([sys.executable,'-m','pytest','-q','-p','baseline_plugin'],cwd=REPO,env=env,check=True)
        baseline_ids = report.read_text()
        if not json.loads(baseline_ids): raise RuntimeError('No passing baseline tests')
    for name, brief, body, good, bad in specs(REPO):
        root = Path('generated') / name.lower()
        write(root,'instruction.md',f'In pallets/click at {PIN}, expose click.{name} as a ParamType subclass with a zero-argument constructor. {brief} Raise click.BadParameter for malformed strings and non-string input to convert.\n')
        impl = f'\nclass {name}(ParamType):\n    name = "{name.lower()}"\n    def convert(self, value, param, ctx):\n        if isinstance(value, str):\n' + textwrap.indent(body,'            ') + '\n        self.fail("Invalid value", param, ctx)\n'
        patch = ''
        for filename,addition in [('types.py',impl),('__init__.py',f'from .types import {name} as {name}\n')]:
            path = 'src/click/'+filename
            original=(REPO/path).read_text()
            patch += ''.join(difflib.unified_diff(original.splitlines(True),(original+addition).splitlines(True),'a/'+path,'b/'+path))
        write(root,'solution/reference.patch',patch)
        write(root,'solution/solve.sh','#!/bin/sh\nset -eu\ncd /app\ngit apply /solution/reference.patch\n')
        write(root,'tests/test_feature.py',f'import click\nimport pytest\n\n@pytest.mark.parametrize("raw, expected", {list(good.items())!r})\ndef test_valid(raw, expected):\n    assert click.{name}().convert(raw,None,None) == expected\n\n@pytest.mark.parametrize("raw", {bad+[42]!r})\ndef test_invalid(raw):\n    with pytest.raises(click.BadParameter): click.{name}().convert(raw,None,None)\n')
        write(root,'environment/Dockerfile',f'FROM python:3.12.16\nRUN apt-get update && apt-get install -y --no-install-recommends less && rm -rf /var/lib/apt/lists/*\nRUN git clone https://github.com/pallets/click.git /app && git -C /app checkout --detach {PIN}\nWORKDIR /app\nRUN pip install pytest==9.2.0 -e .\n')
        write(root,'tests/Dockerfile',(root/'environment/Dockerfile').read_text() + 'COPY . /tests/\n')
        write(root,'task.toml',f'schema_version = "1.4"\nartifacts = ["/app/src/click"]\n[task]\nname = "contractforge/{name.lower()}"\n[verifier]\nenvironment_mode = "separate"\n')

        for index,(test,items) in enumerate([('test_valid',good),('test_invalid',bad+[42])]):
            path=root/'tests/test_feature.py'
            text=path.read_text()
            needle=')\ndef '+test
            path.write_text(text.replace(needle,', ids='+repr([str(i) for i in range(len(items))])+needle))
        ids=[f'test_feature.py::{test}[{i}]' for test,count in [('test_valid',len(good)),('test_invalid',len(bad)+1)] for i in range(count)]
        if name == "IntIncreasing":
            integration = """
from click.testing import CliRunner

def test_command_option():
    @click.command()
    @click.option("--plan", type=click.IntIncreasing())
    def command(plan):
        click.echo(repr(plan))
    runner = CliRunner()
    valid = runner.invoke(command, ["--plan", "-2..4/3,7"])
    assert valid.exit_code == 0 and valid.output.strip() == "(-2, 1, 4, 7)"
    invalid = runner.invoke(command, ["--plan", "1..3,3"])
    assert invalid.exit_code == 2 and "--plan" in invalid.output

def test_exact_capacity():
    assert click.IntIncreasing().convert("1..4096", None, None) == tuple(range(1, 4097))
"""
            with (root / 'tests/test_feature.py').open('a') as stream:
                stream.write(integration)
            ids.extend(["test_feature.py::test_command_option", "test_feature.py::test_exact_capacity"])
        write(root,'tests/fail_to_pass.json',json.dumps(ids,indent=2))
        write(root,'tests/pass_to_pass.json',baseline_ids)
        write(root,'tests/grade_task.py',Path('grade_task.py').read_text())
        write(root,'tests/test.sh',Path('verifier.sh').read_text())
        with (root/'task.toml').open('a') as meta:
            meta.write(f'\n[metadata]\nrepository = "https://github.com/pallets/click"\nbase_commit = "{PIN}"\nlicense = "BSD-3-Clause"\n')

if __name__ == '__main__': build()
