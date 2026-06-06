# Plan: `mlt-forge` — Audio & Video Production (MLT / melt / ffmpeg)

> Status: PLANNED. Sibling to `geo-eval-forge` (reference implementation). Spec only; no code yet.

## Goal (one sentence)

An **MLT-XML compiler with a render-in-the-loop oracle**: it turns a structured edit spec into a `melt`-renderable project file that **provably loads and produces the exact frames intended**, and ships the dataset that pinpoints where LLMs break on timeline files — with a dashboard that plays the rendered output next to a visual timeline.

## Why this project (pain + where AI fails + demand)

The open-source A/V stack stores projects as schema-bound, cross-referenced text (MLT XML for Shotcut/Kdenlive; `.ardour`/`.mmp` for the DAWs) and renders headlessly via `melt`/`ffmpeg`. That's *exactly* what AI should be able to generate — and routinely can't:

- **AI can't hand-author valid project files** — MLT XML needs unique producer/playlist/tractor IDs and their cross-references, per-clip in/out frame math, cumulative playlist offsets, and transition track indices. The MLT docs themselves call localizing a filter to one clip "horrifically impractical." LLM output crashes on load or silently desyncs.
- **LLM `ffmpeg`/`melt` `filter_complex` commands are wrong ~22% of the time** (ELLMPEG: even agentic RAG tops ~78%) and there's **no error-feedback loop** wired up by default.
- **Docs are reference-heavy but example-starved** across the whole stack.

**Where AI fails:** producing *structurally valid, internally consistent* artifacts — correct ID linkage, cumulative-offset reasoning to place a filter on clip N, exact sample/frame timing — not describing them. The dangerous failures load-but-desync or render-but-wrong.

**Demand:** expert A/V RLHF / tool-use data is actively bought ($40–100+/hr); third-party tools (node-mlt, llmpeg, ELLMPEG) exist only because the native path is too hard.

## Design principle

**Proven, not asserted.** Every emitted file is round-trip verified: `melt` must render it, `ffprobe` must confirm stream count + exact duration, and a **frame-hash** check against a reference render confirms the output matches the spec. Hard negatives are auto-mined by perturbing a known-good file (break an ID ref, off-by-one a clip length, swap a transition track) and confirming via `melt` that it now fails or renders wrong.

## Repository layout (target)

```
mlt-forge/
├── README.md  LICENSE (MIT)  LICENSE-DATA (CC BY 4.0)  SECURITY.md  CONTRIBUTING.md
├── Makefile  pyproject.toml  docker-compose.yml  .dockerignore  .gitignore
├── infra/worker/Dockerfile             # MLT + melt + ffmpeg/ffprobe (pinned, deterministic)
├── schema/{task.schema.json, ir.schema.json}   # the edit-spec Intermediate Representation
├── mltforge/                            # compiler + harness (Python)
│   ├── ir.py compiler.py                # IR -> MLT XML (IDs, in/out, offsets, transitions)
│   ├── models.py loader.py runner.py score.py export.py cli.py
│   └── verifiers/{loads, stream_duration, frame_hash}.py
├── tasks/<id>/{spec.json, golden/, candidates/}  # NL/IR spec -> verified render
├── assets/                              # tiny CC0 stills + a short audio bed (deterministic)
├── results/results.json
├── tests/{test_schema,test_compiler,test_verifiers}.py
├── dashboard/                           # Next.js: timeline view + video player + failure gallery
└── .github/workflows/{ci.yml, pages.yml}
```

## Tasks (each a spec → verified render, with broken twins)

1. **crossfade slideshow** — N stills, 1.5 s each, xfade transitions over a music bed. Wrong twin: cumulative-offset error → clips desync.
2. **burned-in SRT captions** — subtitle track that survives a cut. Wrong twin: caption timing breaks when a clip is moved (the documented Shotcut bug).
3. **audio duck under VO** — gain automation on the bed under a voice region. Wrong twin: gain applied to the wrong region.
4. **filter localized to clip N** — apply a filter to only the 3rd clip on a track (cumulative length math). Wrong twin: applies to whole track.
5. **palettegen→paletteuse GIF export** (ffmpeg `filter_complex`). Wrong twin: missing palette pairing → banded output (frame-hash mismatch).
6. **dangling-ID** (auto-mined) — a broken producer reference that fails to load.

Each: `spec.json` (the intent/IR), `golden/` (the verified MLT XML + reference frame hashes), `candidates/manifest.json` (recorded produced + the solution).

## The 🌟 UI/UX showcase

Static dashboard (Next.js):

- **Visual timeline** — the generated MLT project drawn as tracks/clips (vis-timeline).
- **Embedded video player** (video.js) — play the actual `melt` render per task.
- **Pass/fail panel** — loads? duration match? frame-hash match? — and a **failure-class gallery** of the auto-mined broken files with the exact symptom.

## Toolchain notes

- `melt` (MLT) + `ffmpeg`/`ffprobe` pinned in the worker image for deterministic renders; outputs precomputed so the dashboard is static.
- Frame-hash = perceptual + exact hashes of sampled frames; tolerance configured per task.
- Ardour `.ardour` emitter is a **clearly-flagged stretch goal** (its session ID graph + headless `luasession` export are brittle) — milestone targets MLT XML only.

## First milestone

Compiler (IR → MLT XML) + render oracle (Dockerized melt + ffprobe + frame-hash) + 6 tasks + offline/live runners + CLI + pytest + timeline/video dashboard + CI. Prove in-session: a generated MLT file renders via `melt`, matches duration + frame hash, and a perturbed file fails.

## AI tier

🟡 — the compiler + render oracle are fully deterministic; an LLM gateway is only needed for the optional frontier-LLM baseline (and an optional self-correcting ffmpeg agent loop, borrowed from the `filterbench` idea).

## Out of scope (→ roadmap)

Ardour/LMMS emitters; the full `filter_complex` self-correction benchmark (`filterbench`); LV2 plugin work (`lv2-kickstart`).

## Verification (end-to-end)

```
make up
make run          # compile specs -> MLT XML -> melt render -> verify -> results.json
make test         # pytest: compiler ID/offset math, loads/duration/frame-hash oracles
make export       # dataset/{records,preference_pairs}.jsonl
make dashboard    # static site: timeline + video player + failure gallery
```
Success = every golden spec compiles to a file that loads and renders frame-identical to its reference, every perturbed file fails in its documented way, and the dashboard plays the renders.
