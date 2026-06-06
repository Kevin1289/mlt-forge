"""Grade candidates — offline from recorded fingerprints, or live by rendering."""
from __future__ import annotations

from typing import Any

from .compiler import compile_mlt
from .models import Candidate, Task, Verdict
from .verifiers import get_verifier


def grade_produced(task: Task, produced: Any) -> Verdict:
    verdicts = []
    for spec in task.verifier_specs:
        verdicts.append((spec["name"], get_verifier(spec["name"])(task, produced, spec.get("params", {}))))
    passed = all(v.passed for _, v in verdicts)
    score = sum(v.score for _, v in verdicts) / len(verdicts)
    detail = " ; ".join(f"[{n}] {v.detail}" for n, v in verdicts)
    return Verdict(passed, score, detail)


def run_offline(task: Task, candidate: Candidate) -> Verdict:
    if candidate.produced is None:
        return Verdict(False, 0.0, f"candidate '{candidate.name}' has no recorded fingerprint", None, None)
    return grade_produced(task, candidate.produced)


def run_live(task: Task, candidate: Candidate) -> Verdict:
    from . import render

    try:
        mlt = compile_mlt(task.spec, candidate.perturb)
        fps = int({**{"fps": 25}, **task.spec.get("profile", {})}["fps"])
        produced = render.render_fingerprint(mlt, fps=fps)
    except Exception as exc:
        return Verdict(False, 0.0, f"live render error: {type(exc).__name__}: {exc}", None, None)
    return grade_produced(task, produced)
