"""Exercise generated verifiers on clean Git archives without a container."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

from build_tasks import PIN, REPO


def main():
    snapshot = subprocess.check_output(["git", "-C", REPO, "archive", PIN])
    results = {}
    for task in sorted(Path("generated").resolve().iterdir()):
        if not (task / "task.toml").is_file():
            continue
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            with tarfile.open(fileobj=io.BytesIO(snapshot)) as archive:
                archive.extractall(app, filter="data")
            env = dict(os.environ, PYTHONPATH=str(app / "src"))
            assert Path(subprocess.check_output([sys.executable, "-c", "import click;print(click.__file__)"],
                                                env=env, cwd=app, text=True).strip()).is_relative_to(app)
            results[task.name] = {}
            modes = ["baseline", "reference"]
            if task.name == "intruns":
                modes.extend(["mutated_feature", "mutated_regression"])
            expected = {"baseline": 0, "reference": 1, "mutated_feature": 0.5, "mutated_regression": 0}
            for mode in modes:
                if mode == "reference":
                    subprocess.run(["git", "apply", str(task / "solution/reference.patch")], cwd=app, check=True)
                if mode == "mutated_feature":
                    types = app / "src/click/types.py"
                    original = types.read_text()
                    operation = "return tuple((key,sum(1 for _ in group)) for key,group in groupby(values))"
                    assert original.count(operation) == 1
                    types.write_text(original.replace(operation, "return ()"))
                if mode == "mutated_regression":
                    target = app / "tests/test_arguments.py"
                    target.write_text(target.read_text() + "\ndef test_deliberate_regression():\n    assert False\n")
                reward = app / "reward.txt"
                subprocess.run([sys.executable, str(task / "tests/grade_task.py"), str(app), str(reward)],
                               env=env, cwd=app, check=True)
                score = float(reward.read_text())
                results[task.name][mode] = score
                if score != expected[mode]:
                    raise RuntimeError(f"{task.name} {mode} scored {score}")
    Path("evidence/local-verifier-scores.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
