import argparse
import ast
import json
import subprocess
import sys
import re
from discovery import save_discovery
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()


def inspect_source(root):
    records = []
    for path in sorted(root.rglob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                records.append({'file': str(path.relative_to(root)), 'name': node.name,
                                'kind': type(node).__name__, 'line': node.lineno,
                                'docstring': ast.get_docstring(node)})
    return records


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--output', type=Path, default=Path('evidence'))
    args = p.parse_args()
    repo = args.repo.resolve()
    remote = git(repo, 'remote', 'get-url', 'origin')
    if remote.rstrip('/') not in {'https://github.com/pallets/click.git', 'https://github.com/pallets/click', 'git@github.com:pallets/click.git'}:
        raise SystemExit('Only the approved Click origin is supported')
    if git(repo, 'status', '--porcelain'):
        raise SystemExit('Repository must be clean')
    commit = git(repo, 'rev-parse', 'HEAD')
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise SystemExit('Expected a full 40-character commit hash')
    args.output = args.output.resolve()
    if args.output.is_relative_to(repo):
        raise SystemExit('Evidence must be outside the baseline checkout')
    if not (repo / 'src/click').is_dir() or not (repo / 'tests').is_dir():
        raise SystemExit('Missing expected Click repository structure')
    args.output.mkdir(parents=True, exist_ok=True)
    probe = subprocess.check_output([sys.executable, '-c', 'import click; print(click.__file__)'], cwd=repo, text=True).strip()
    if not Path(probe).resolve().is_relative_to(repo / 'src/click'):
        raise SystemExit('Install the verified checkout with pip install -e <repo> first')
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q'], cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (args.output / 'baseline.log').write_text(result.stdout, encoding='utf-8')
    if result.returncode:
        raise SystemExit('Baseline tests failed; inspect baseline.log')
    if git(repo, 'status', '--porcelain') or git(repo, 'rev-parse', 'HEAD') != commit:
        raise SystemExit('Baseline checkout changed during testing')
    data = {'repository': remote, 'base_commit': commit, 'baseline_exit_code': result.returncode,
            'source_symbols': inspect_source(repo / 'src' / 'click'),
            'test_symbols': inspect_source(repo / 'tests')}
    (args.output / 'repository.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    count = save_discovery(repo, args.output, commit)
    print(f'Discovered {count} candidate capabilities (not approved features)')
    print(f'Baseline passed: {commit}. Evidence saved to {args.output}')


if __name__ == '__main__':
    main()
