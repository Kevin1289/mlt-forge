"""Regenerate committed artifacts: compile + render every candidate with melt,
record its fingerprint, write golden (from the correct candidate) + manifests,
and render a browser-playable mp4 of the correct timeline for the dashboard.
"""
from __future__ import annotations

import json
from pathlib import Path

from . import render
from .compiler import compile_mlt
from .loader import load_task, task_dirs

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def build_task(task_dir: Path) -> None:
    task = load_task(task_dir)
    build = json.loads((task_dir / "build.json").read_text())
    fps = int({**{"fps": 25}, **task.spec.get("profile", {})}["fps"])
    manifest, golden = [], {}

    for c in build["candidates"]:
        mlt = compile_mlt(task.spec, c.get("perturb"))
        produced = render.render_fingerprint(mlt, fps=fps)
        manifest.append({
            "name": c["name"], "label": c["label"], "perturb": c.get("perturb"),
            "failure_class": c.get("failure_class"), "description": c.get("description", ""),
            "produced": produced,
        })
        if c["name"] == build["correct"]:
            golden = produced
            ASSETS.mkdir(exist_ok=True)
            render.render_web_mp4(mlt, ASSETS / f"{task.id}.mp4", fps=fps)

    (task_dir / "golden").mkdir(exist_ok=True)
    (task_dir / "golden" / "answer.json").write_text(json.dumps(golden, indent=2))
    (task_dir / "candidates").mkdir(exist_ok=True)
    (task_dir / "candidates" / "manifest.json").write_text(json.dumps({"candidates": manifest}, indent=2))
    print(f"  built {task.id}: golden={golden} ({len(manifest)} candidates)")


def main() -> int:
    if not render.tools_available():
        print("melt/ffmpeg not found — run inside the worker (`make build-data`).")
        return 1
    dirs = task_dirs()
    if not dirs:
        print("no tasks found.")
        return 1
    print(f"building {len(dirs)} task(s) with melt...")
    for d in dirs:
        build_task(d)
    print("done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
