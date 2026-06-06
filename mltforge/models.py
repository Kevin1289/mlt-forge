"""Core dataclasses."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass
class Verdict:
    passed: bool
    score: float
    detail: str
    expected: Any = None
    got: Any = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Candidate:
    """A candidate timeline.

    ``perturb`` is the edit applied to the task's IR to build this candidate
    (None = the correct compile). ``produced`` is the recorded render fingerprint
    used for offline grading.
    """

    name: str
    label: str  # "correct" | "wrong"
    perturb: dict | None = None
    produced: Any = None
    failure_class: str | None = None
    description: str = ""


@dataclass
class Task:
    id: str
    title: str
    category: str
    difficulty: str
    prompt: str
    solvable: bool
    verifier: Any
    spec: dict = field(default_factory=dict)  # the edit IR
    expected: dict = field(default_factory=dict)
    dir: Path | None = None
    golden: Any = None

    @property
    def verifier_specs(self) -> list[dict]:
        return self.verifier if isinstance(self.verifier, list) else [self.verifier]


@dataclass
class Result:
    task_id: str
    category: str
    candidate: str
    label: str
    failure_class: str | None
    verdict: Verdict

    def to_dict(self) -> dict:
        d = asdict(self)
        d["verdict"] = self.verdict.to_dict()
        return d
