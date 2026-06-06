"""Every task validates; each has a correct + wrong candidate."""
from __future__ import annotations

import json

import pytest

from mltforge import loader

TASK_DIRS = loader.task_dirs()


def test_there_are_tasks():
    assert TASK_DIRS


@pytest.mark.parametrize("task_dir", TASK_DIRS, ids=lambda p: p.name)
def test_task_validates(task_dir):
    data = json.loads((task_dir / "task.json").read_text())
    loader.validate_task_dict(data)
    assert data["id"] == task_dir.name


@pytest.mark.parametrize("task_dir", TASK_DIRS, ids=lambda p: p.name)
def test_has_correct_and_wrong(task_dir):
    labels = {c.label for c in loader.load_candidates(loader.load_task(task_dir))}
    assert "correct" in labels and "wrong" in labels
