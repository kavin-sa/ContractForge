"""Static capability discovery. Candidates are evidence, not approved features."""
import ast
import json
from pathlib import Path


def discover(root):
    root = Path(root)
    candidates = []
    for path in sorted((root / 'src/click').rglob('*.py')):
        tree = ast.parse(path.read_text(encoding='utf-8'))
        for owner in [tree, *[n for n in tree.body if isinstance(n, ast.ClassDef)]]:
            for node in owner.body:
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if node.name.startswith('_') and node.name != '__init__':
                    continue
                if isinstance(owner, ast.ClassDef) and owner.name.startswith('_'):
                    continue
                branches = [ast.unparse(n.test) for n in ast.walk(node) if isinstance(n, ast.If)]
                errors = [ast.unparse(n.exc) for n in ast.walk(node) if isinstance(n, ast.Raise) and n.exc]
                if not branches and not errors:
                    continue
                name = (owner.name + '.' if isinstance(owner, ast.ClassDef) else '') + node.name
                candidates.append(dict(symbol=name, file=str(path.relative_to(root)), line=node.lineno,
                    parameters=ast.unparse(node.args), conditions=branches, exceptions=errors,
                    documentation=ast.get_docstring(node), status='candidate_only',
                    score=len(branches)+len(errors)))
    return sorted(candidates, key=lambda x: (-x['score'], x['file'], x['symbol']))


def save_discovery(repo, output, commit):
    candidates = discover(repo)
    (Path(output)/'capabilities.json').write_text(json.dumps({'base_commit':commit,'candidates':candidates},indent=2),encoding='utf-8')
    return len(candidates)
