"""Compile an edit IR into MLT XML, optionally applying a perturbation.

This owns the bookkeeping LLMs get wrong: unique producer ids and their
cross-references, per-clip in/out frame math, and the playlist→tractor wiring.
Perturbations generate the contrastive "wrong" candidates:

- drop_clip(index)        : remove a clip            -> shorter timeline
- set_frames(index, n)    : change a clip's length   -> wrong duration
- swap_order(i, j)        : reorder clips            -> wrong content (frames differ)
- dangling_producer(index): entry points at a missing producer id -> fails to load
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.dom import minidom

DEFAULT_PROFILE = {"width": 320, "height": 180, "fps": 25}


def _prop(parent, name, value):
    el = ET.SubElement(parent, "property", name=name)
    el.text = str(value)
    return el


def compile_mlt(ir: dict, perturb: dict | None = None) -> str:
    clips = [dict(c) for c in ir["clips"]]
    prof = {**DEFAULT_PROFILE, **ir.get("profile", {})}
    dangling_index = None

    if perturb:
        t = perturb["type"]
        if t == "drop_clip":
            del clips[perturb["index"]]
        elif t == "set_frames":
            clips[perturb["index"]]["frames"] = perturb["frames"]
        elif t == "swap_order":
            i, j = perturb["i"], perturb["j"]
            clips[i], clips[j] = clips[j], clips[i]
        elif t == "dangling_producer":
            dangling_index = perturb["index"]
        else:
            raise ValueError(f"unknown perturbation '{t}'")

    mlt = ET.Element("mlt", title=ir.get("title", "mlt-forge"))
    ET.SubElement(mlt, "profile", width=str(prof["width"]), height=str(prof["height"]),
                  frame_rate_num=str(prof["fps"]), frame_rate_den="1", progressive="1")

    pids = []
    for i, c in enumerate(clips):
        pid = f"p{i}"
        pids.append(pid)
        p = ET.SubElement(mlt, "producer", id=pid, **{"in": "0", "out": str(c["frames"] - 1)})
        _prop(p, "length", str(c["frames"]))
        _prop(p, "mlt_service", "color")
        # bare color value (a "color:" prefix here renders black — verified)
        _prop(p, "resource", c["color"])

    pl = ET.SubElement(mlt, "playlist", id="pl0")
    for i, c in enumerate(clips):
        ref = "p_missing" if dangling_index == i else pids[i]
        ET.SubElement(pl, "entry", producer=ref, **{"in": "0", "out": str(c["frames"] - 1)})

    tr = ET.SubElement(mlt, "tractor", id="t0")
    ET.SubElement(tr, "track", producer="pl0")

    raw = ET.tostring(mlt, encoding="unicode")
    return minidom.parseString(raw).toprettyxml(indent="  ")


def total_frames(ir: dict, perturb: dict | None = None) -> int:
    clips = [dict(c) for c in ir["clips"]]
    if perturb and perturb["type"] == "drop_clip":
        del clips[perturb["index"]]
    elif perturb and perturb["type"] == "set_frames":
        clips[perturb["index"]]["frames"] = perturb["frames"]
    return sum(c["frames"] for c in clips)
