"""Run Harbor 0.25 static checks against generated task directories."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys


VERSION_PATTERN = re.compile(r"\b(\d+)\.(\d+)\.(\d+)\b")


def resolve_harbor(executable):
    resolved = shutil.which(str(executable))
    if resolved:
        return resolved
    local_executable = Path(sys.executable).absolute().with_name(Path(executable).name)
    if local_executable.is_file():
        return str(local_executable)
    return str(executable)


def find_task_directories(root):
    root = Path(root).resolve()
    if (root / "task.toml").is_file():
        return [root]
    if not root.is_dir():
        return []
    return sorted(
        (path.resolve() for path in root.iterdir()
         if path.is_dir() and (path / "task.toml").is_file()),
        key=lambda path: path.name,
    )


def harbor_version(harbor, run=subprocess.run):
    result = run([str(harbor), "--version"], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Could not read Harbor version")
    match = VERSION_PATTERN.search(result.stdout + " " + result.stderr)
    if not match:
        raise RuntimeError("Harbor did not report a semantic version")
    return tuple(int(part) for part in match.groups())


def validate_task_directories(root, harbor="harbor", run=subprocess.run):
    tasks = find_task_directories(root)
    if not tasks:
        return {"valid": False, "scope": "static_only", "error": "No Harbor task.toml files found", "tasks": []}
    harbor = resolve_harbor(harbor)

    try:
        version = harbor_version(harbor, run=run)
    except (OSError, RuntimeError) as exc:
        return {"valid": False, "scope": "static_only", "error": str(exc), "tasks": [str(p) for p in tasks]}

    if version[0:2] != (0, 25):
        return {
            "valid": False,
            "scope": "static_only",
            "error": f"Expected Harbor 0.25.x, found {'.'.join(map(str, version))}",
            "tasks": [str(p) for p in tasks],
        }

    result = run(
        [str(harbor), "lint", "--json", *map(str, tasks)],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        findings = json.loads(result.stdout or "[]")
        if not isinstance(findings, list):
            raise ValueError("Harbor lint JSON must be an array")
    except (json.JSONDecodeError, ValueError) as exc:
        return {
            "valid": False,
            "scope": "static_only",
            "harbor_version": ".".join(map(str, version)),
            "error": f"Could not parse Harbor lint output: {exc}",
            "stdout": result.stdout,
            "stderr": result.stderr,
            "tasks": [str(p) for p in tasks],
        }

    return {
        "valid": result.returncode == 0 and not findings,
        "scope": "static_only",
        "harbor_version": ".".join(map(str, version)),
        "exit_code": result.returncode,
        "findings": findings,
        "tasks": [str(p) for p in tasks],
        "runtime_validation": "not_run",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", type=Path, help="One Harbor task directory or a directory of task directories")
    parser.add_argument("--harbor", default="harbor", help="Harbor 0.25.x executable")
    args = parser.parse_args(argv)
    result = validate_task_directories(args.tasks, args.harbor)
    print(json.dumps(result, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
