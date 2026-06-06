"""Unit tests for the compiler + render_match verifier + offline invariant."""
from __future__ import annotations

import xml.etree.ElementTree as ET

import pytest

from mltforge import loader, runner
from mltforge.compiler import compile_mlt, total_frames
from mltforge.models import Task
from mltforge.verifiers import render_match

IR = {"profile": {"fps": 25}, "clips": [{"color": "#ff0000", "frames": 25},
                                        {"color": "#00ff00", "frames": 25},
                                        {"color": "#0000ff", "frames": 25}]}


def test_compile_is_valid_xml_with_unique_ids():
    root = ET.fromstring(compile_mlt(IR))
    pids = [p.get("id") for p in root.findall("producer")]
    assert pids == ["p0", "p1", "p2"]
    entries = root.find("playlist").findall("entry")
    assert [e.get("producer") for e in entries] == ["p0", "p1", "p2"]


def test_perturbations_change_structure():
    assert total_frames(IR, {"type": "drop_clip", "index": 1}) == 50
    assert total_frames(IR, {"type": "set_frames", "index": 0, "frames": 10}) == 60
    root = ET.fromstring(compile_mlt(IR, {"type": "dangling_producer", "index": 1}))
    refs = [e.get("producer") for e in root.find("playlist").findall("entry")]
    assert "p_missing" in refs


def _task(**kw):
    base = dict(id="t", title="t", category="timing", difficulty="easy", prompt="p",
                solvable=True, verifier={"name": "render_match"}, spec=IR)
    base.update(kw)
    return Task(**base)


def test_render_match():
    g = {"loads": True, "nframes": 75, "duration_s": 3.0, "frame_hash": "abc"}
    t = _task(golden=g)
    assert render_match.verify(t, dict(g), {}).passed
    assert not render_match.verify(t, {"loads": False}, {}).passed
    assert not render_match.verify(t, {**g, "nframes": 60, "duration_s": 2.4}, {}).passed
    assert not render_match.verify(t, {**g, "frame_hash": "zzz"}, {}).passed


@pytest.mark.parametrize("task,cand",
                         [(t, c) for t, cands in loader.load_all() for c in cands],
                         ids=lambda x: getattr(x, "id", getattr(x, "name", "")))
def test_offline_invariant(task, cand):
    v = runner.run_offline(task, cand)
    if cand.label == "correct":
        assert v.passed, f"{task.id}/{cand.name} should PASS: {v.detail}"
    elif cand.label == "wrong":
        assert not v.passed, f"{task.id}/{cand.name} should FAIL: {v.detail}"
