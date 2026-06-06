"""Load and schema-validate tasks and their candidate timelines."""
from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from .models import Candidate, Task

ROOT = Path(__file__).resolve().parent.parent
TASKS_DIR = ROOT / "tasks"
SCHEMA_PATH = ROOT / "schema" / "task.schema.json"


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text())


def validate_task_dict(data: dict, validator: Draft202012Validator | None = None) -> None:
    (validator or Draft202012Validator(load_schema())).validate(data)


def task_dirs() -> list[Path]:
    if not TASKS_DIR.exists():
        return []
    return sorted(p for p in TASKS_DIR.iterdir() if (p / "task.json").exists())


def load_task(task_dir: Path, validator: Draft202012Validator | None = None) -> Task:
    data = json.loads((task_dir / "task.json").read_text())
    validate_task_dict(data, validator)
    task = Task(id=data["id"], title=data["title"], category=data["category"],
                difficulty=data["difficulty"], prompt=data["prompt"], solvable=data["solvable"],
                verifier=data["verifier"], spec=data.get("spec", {}),
                expected=data.get("expected", {}), dir=task_dir)
    gp = task_dir / "golden" / "answer.json"
    if gp.exists():
        task.golden = json.loads(gp.read_text())
    return task


def load_candidates(task: Task) -> list[Candidate]:
    mp = task.dir / "candidates" / "manifest.json"
    if not mp.exists():
        return []
    data = json.loads(mp.read_text())
    return [Candidate(name=c["name"], label=c["label"], perturb=c.get("perturb"),
                      produced=c.get("produced"), failure_class=c.get("failure_class"),
                      description=c.get("description", "")) for c in data.get("candidates", [])]


def load_all() -> list[tuple[Task, list[Candidate]]]:
    v = Draft202012Validator(load_schema())
    return [(t, load_candidates(t)) for d in task_dirs() for t in [load_task(d, v)]]
