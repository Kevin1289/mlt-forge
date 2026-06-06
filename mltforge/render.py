"""Render an MLT project with melt and fingerprint it deterministically.

Renders to lossless FFV1 so the per-frame hashes (ffmpeg framemd5) are exact and
codec-independent. Returns {loads, nframes, duration_s, frame_hash}.
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import tempfile
from pathlib import Path

FAIL = {"loads": False, "nframes": 0, "duration_s": 0.0, "frame_hash": None}


def tools_available() -> bool:
    return all(shutil.which(t) for t in ("melt", "ffmpeg", "ffprobe"))


def render_fingerprint(mlt_text: str, fps: int = 25) -> dict:
    with tempfile.TemporaryDirectory() as d:
        dp = Path(d)
        (dp / "t.mlt").write_text(mlt_text)
        out = dp / "out.mkv"
        proc = subprocess.run(
            ["melt", str(dp / "t.mlt"), "-consumer", f"avformat:{out}", "vcodec=ffv1", "an=1"],
            capture_output=True, text=True, timeout=180,
        )
        if proc.returncode != 0 or not out.exists() or out.stat().st_size == 0:
            return dict(FAIL)
        # frame count
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
             "-show_entries", "stream=nb_read_frames", "-of", "default=nw=1:nk=1", str(out)],
            capture_output=True, text=True,
        )
        try:
            nframes = int(pr.stdout.strip() or 0)
        except ValueError:
            nframes = 0
        if nframes == 0:
            return dict(FAIL)
        # exact per-frame hash of decoded pixels
        fm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-f", "framemd5", "-"],
                            capture_output=True, text=True)
        lines = [ln for ln in fm.stdout.splitlines() if ln and not ln.startswith("#")]
        frame_hash = hashlib.md5("\n".join(lines).encode()).hexdigest()
        return {"loads": True, "nframes": nframes,
                "duration_s": round(nframes / fps, 3), "frame_hash": frame_hash}


def render_web_mp4(mlt_text: str, out_path: Path, fps: int = 25) -> bool:
    """Render a browser-playable H.264 mp4 for the dashboard (not used for grading)."""
    with tempfile.TemporaryDirectory() as d:
        dp = Path(d)
        (dp / "t.mlt").write_text(mlt_text)
        tmp = dp / "out.mp4"
        proc = subprocess.run(
            ["melt", str(dp / "t.mlt"), "-consumer", f"avformat:{tmp}",
             "vcodec=libx264", "an=1", "pix_fmt=yuv420p", "crf=18"],
            capture_output=True, text=True, timeout=180,
        )
        if proc.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(tmp, out_path)
            return True
        return False
