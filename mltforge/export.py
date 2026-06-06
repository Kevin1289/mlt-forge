"""Export the benchmark as AI-training data (records + chosen/rejected pairs).

The chosen/rejected payloads are the compiled MLT XML — exactly the artifact a
model is asked to produce — so this is directly usable for instruction tuning / DPO.
"""
from __future__ import annotations

import json
from pathlib import Path

from .compiler import compile_mlt
from . import loader, runner

ROOT = Path(__file__).resolve().parent.parent


def build() -> tuple[list[dict], list[dict]]:
    records, pairs = [], []
    for task, cands in loader.load_all():
        compiled = {}
        for c in cands:
            try:
                compiled[c.name] = compile_mlt(task.spec, c.perturb)
            except Exception as exc:
                compiled[c.name] = f"(compile error: {exc})"
            v = runner.run_offline(task, c)
            records.append({
                "task_id": task.id, "category": task.category, "difficulty": task.difficulty,
                "prompt": task.prompt, "spec": task.spec, "candidate": c.name, "label": c.label,
                "failure_class": c.failure_class, "rationale": c.description,
                "mlt_xml": compiled[c.name], "produced": c.produced,
                "passed": v.passed, "verifier_detail": v.detail,
            })
        correct = next((c for c in cands if c.label == "correct"), None)
        if correct:
            for c in cands:
                if c.label == "wrong":
                    pairs.append({
                        "task_id": task.id, "category": task.category, "prompt": task.prompt,
                        "chosen": {"mlt_xml": compiled[correct.name], "produced": correct.produced},
                        "rejected": {"mlt_xml": compiled[c.name], "produced": c.produced},
                        "failure_class": c.failure_class, "why_rejected": c.description,
                    })
    return records, pairs


def write(out_dir: Path) -> tuple[int, int]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    records, pairs = build()
    (out_dir / "records.jsonl").write_text("\n".join(json.dumps(r) for r in records) + "\n")
    (out_dir / "preference_pairs.jsonl").write_text("\n".join(json.dumps(p) for p in pairs) + "\n")
    return len(records), len(pairs)
