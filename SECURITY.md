# Security

## Reporting a vulnerability

Please report security issues privately via GitHub's **"Report a vulnerability"**
(Security → Advisories) rather than opening a public issue.

## Scope & expectations

`mlt-forge` is a research/benchmark tool, not a production service.

- **No secrets in the repo.** Do not commit `.env`, API keys, or credentials.
  Excluded by `.gitignore`. The benchmark needs no credentials.
- **Untrusted input.** The live runner invokes `melt`/`ffmpeg` on generated MLT
  projects. Generated projects use only `color:` producers (no external media),
  but treat any task input as code you are about to render.
- **Network.** Offline grading makes no network calls; the dashboard loads only
  local, pre-rendered assets.
