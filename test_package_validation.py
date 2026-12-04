import json
from types import SimpleNamespace

from package_validation import validate_task_directories


def fake_task(root, name="task-one"):
    task = root / name
    task.mkdir()
    (task / "task.toml").write_text("[task]\nname='sample/task'\n", encoding="utf-8")
    return task


def test_finds_harbor_tasks_in_name_order(tmp_path):
    second = fake_task(tmp_path, "b-task")
    first = fake_task(tmp_path, "a-task")
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        if args[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="0.25.0\n", stderr="")
        return SimpleNamespace(returncode=0, stdout="[]", stderr="")

    result = validate_task_directories(tmp_path, run=run)
    assert result["valid"]
    assert result["tasks"] == [str(first.resolve()), str(second.resolve())]
    assert result["runtime_validation"] == "not_run"
    assert calls[1][1:3] == ["lint", "--json"]


def test_rejects_wrong_harbor_minor_version(tmp_path):
    fake_task(tmp_path)
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        return SimpleNamespace(returncode=0, stdout="0.26.0", stderr="")

    result = validate_task_directories(tmp_path, run=run)
    assert not result["valid"]
    assert "Expected Harbor 0.25.x" in result["error"]
    assert len(calls) == 1


def test_reports_harbor_lint_findings(tmp_path):
    fake_task(tmp_path)

    def run(args, **kwargs):
        if args[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="Harbor 0.25.4", stderr="")
        issue = {"rule": "invalid-task-files", "message": "missing instruction"}
        return SimpleNamespace(returncode=1, stdout=json.dumps([issue]), stderr="")

    result = validate_task_directories(tmp_path, run=run)
    assert not result["valid"]
    assert result["findings"][0]["rule"] == "invalid-task-files"


def test_reports_empty_directory_without_running_harbor(tmp_path):
    result = validate_task_directories(tmp_path, run=lambda *args, **kwargs: None)
    assert not result["valid"]
    assert result["error"] == "No Harbor task.toml files found"


def test_accepts_single_task_path(tmp_path):
    task = fake_task(tmp_path)

    def run(args, **kwargs):
        if args[-1] == "--version":
            return SimpleNamespace(returncode=0, stdout="0.25.0", stderr="")
        return SimpleNamespace(returncode=0, stdout="[]", stderr="")

    result = validate_task_directories(task, run=run)
    assert result["valid"]
    assert result["tasks"] == [str(task.resolve())]
