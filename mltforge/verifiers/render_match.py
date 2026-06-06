"""Grade a render fingerprint against golden: loads + exact frame count + exact
duration + exact decoded-frame hash. A wrong timeline either fails to load
(dangling producer) or renders the wrong number/content of frames."""
from __future__ import annotations

from typing import Any

from ..models import Task, Verdict


def verify(task: Task, produced: Any, params: dict) -> Verdict:
    g = task.golden or {}
    if not isinstance(produced, dict):
        return Verdict(False, 0.0, "no render fingerprint", g, produced)
    if not produced.get("loads"):
        return Verdict(False, 0.0, "project failed to load / render", g, produced)

    tol = params.get("duration_tol_s", 0.06)
    fails = []
    if produced.get("nframes") != g.get("nframes"):
        fails.append(f"frames {produced.get('nframes')} vs {g.get('nframes')}")
    if abs(produced.get("duration_s", 0.0) - g.get("duration_s", 0.0)) > tol:
        fails.append(f"duration {produced.get('duration_s')}s vs {g.get('duration_s')}s")
    if produced.get("frame_hash") != g.get("frame_hash"):
        fails.append("content (frame hash differs)")

    if not fails:
        return Verdict(True, 1.0,
                       f"render matches golden ({g.get('nframes')} frames, {g.get('duration_s')}s)", g, produced)
    return Verdict(False, 0.0, "render differs: " + "; ".join(fails), g, produced)
