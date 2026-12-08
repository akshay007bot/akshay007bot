# Notes for Claude

The user is a content creator for their company. Prefer free, local tools over paid credit-based services.

A free creator stack is installed in `/opt/creator` by the cloud environment's setup script (copy in `creator-tools/setup.sh`). See `creator-tools/README.md` for every command.

- At session start, put the helpers on PATH: `ln -sf $PWD/creator-tools/bin/creator $PWD/creator-tools/bin/make-short $PWD/case-study/bin/case-study /usr/local/bin/`
- If `/opt/creator` is missing, run `bash creator-tools/setup.sh`.
- One-shot short: `make-short "topic"`. Long video to clips: `creator clips <url|file>`. Services: `creator <ollama|moneyprinter|comfyui|n8n|shortmaker>`.
- Python tools live in `/opt/creator/venv` (faster-whisper, kokoro, edge-tts, rembg, auto-editor, yt-dlp, moviepy).
- No GPU: avoid image/video diffusion here.
- Outputs are lost when the session ends unless committed.
- iOceane case-study reels: `case-study new <slug>` → you sharpen `case-study/work/<slug>/reel.json` (Gate 1, rules in `case-study/rules/`) → `case-study make <slug>`. See `case-study/README.md` and the `ioceane-case-study` skill.

## iOceane designer automations
- `ln -sf $PWD/ioceane-studio/studio /usr/local/bin/studio`, then `studio init <client pack zip>`. See `ioceane-studio/README.md`.
- Brief → `studio check` → `studio make`. Never send a deliverable without its `spec.md` QC and points to confirm.
