# Free creator stack

Free, open-source replacements for paid content tools, installed in `/opt/creator` on every cloud session by the environment setup script (same as `setup.sh` here).

## Quick commands

| Command | Replaces | What it does |
|---|---|---|
| `make-short "topic"` | Pictory, InVideo, CapCut AI | Ollama writes the script, Edge-TTS speaks it, Whisper times every word, ffmpeg renders a 1080×1920 MP4 with highlighted captions. Add `--bg clip.mp4`, `--voice hi-IN-MadhurNeural`, `--script my.txt`, `--seconds 45`, `--out name.mp4` |
| `creator clips <YouTube URL or file>` | OpusClip, Vidyo, Klap | Finds the best moments in a long video and exports vertical shorts with face-tracking crop to `output/` |
| `creator moneyprinter` | InVideo AI | Web UI on port 8501: topic → script → stock footage → voice → subtitles → music. Needs a free Pexels key in `config.toml` |
| `creator shortmaker` | — | REST + MCP server on port 3123 that agents can call to make shorts. Needs `PEXELS_API_KEY` |
| `creator ollama` | ChatGPT / Claude API for bulk text | Local LLM `llama3.2:3b` at `http://127.0.0.1:11434` (OpenAI-compatible at `/v1`) |
| `creator comfyui` | Midjourney, Firefly | ComfyUI on port 8188 with Manager. CPU-only here, so image generation is slow; add models in `models/` |
| `creator n8n` | Zapier, Make | Automation workflows on port 5678 |
| `edge-tts --voice en-IN-NeerjaNeural --text "..." --write-media out.mp3` | ElevenLabs | Free neural voices, incl. Indian English, Hindi, Kannada (`kn-IN-SapnaNeural`) |
| Kokoro (Python) | ElevenLabs (offline) | Fully offline TTS; used automatically if Edge-TTS is unreachable |
| `rembg i in.png out.png` | remove.bg, Canva BG remover | Background removal |
| `auto-editor video.mp4` | Descript silence removal | Cuts silences and dead air |
| `yt-dlp URL` | — | Download reference videos |
| `creator status` / `creator stop` | | See or stop running services |

## Limits

- No GPU in cloud sessions: AI image/video generation (ComfyUI, LTX-Video, Wan) is impractically slow here. Run those on a PC with an NVIDIA GPU.
- Cloud sessions are wiped when they end. Tools come back from the setup script; **save outputs by committing them or downloading them**.
- Edge-TTS uses Microsoft's free online voices; for fully offline voice use Kokoro.

## Licenses for company use

MIT/Apache: MoneyPrinterTurbo, short-video-maker, AI-Youtube-Shorts-Generator, faster-whisper, Kokoro, rembg. ComfyUI is GPL (fine to use, not to resell closed). n8n is free for internal use. Remotion (inside short-video-maker) needs a paid license for companies with 4+ employees.
