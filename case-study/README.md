# iOceane case-study reel automation

Turns any project on **ioceane.com/case-studies** into a finished 9:16 co-branded reel (1080×1920, 30–40 s, -14 LUFS, < 30 MB), with its caption and a confirm-before-posting list. Every tool is free and runs locally: Playwright, Kokoro TTS, faster-whisper, a synthesised music bed and ffmpeg. It follows the rules from the iOceane Case Studies pack (`rules/`): the 50/50 brand split, equal logos, honest claims only and a fresh comment keyword every time.

## The flow (one approval gate)

```bash
case-study list                 # every case study on ioceane.com, marked done / todo
case-study new globesome        # research + assets + script draft          (~1–3 min)
#   GATE 1: read/edit work/globesome/reel.json   (or ask Claude: "sharpen the globesome script")
case-study preview globesome    # voice + music + key-frame sheet            (~1 min)
case-study make globesome       # full render, then QC sheet + caption        (~3 min)
```

`case-study next` starts the next case study that hasn't been made yet. `case-study auto <slug>` runs everything without stopping, but **don't post an auto reel unreviewed**: the local 3B model's copy is only a starting point.

### What each step does
| Step | Script | Output (in `work/<slug>/`) |
|---|---|---|
| Research | `lib/research.js` | `research/cs.txt` (case-study text, the only facts about our work), parsed chapters (Challenge / Approach / Impact), client site text, desktop and mobile screenshots, ≤14 of the client's own large photos, logo, numbers found (e.g. "30+ Years", "750+ Expeditions") |
| Assets | `lib/prep.py` | trimmed logo (+ whether it needs a cream chip), the real page colour + brand accent, the client's heading font (when it's on Google Fonts), de-duplicated photos, screenshots for device mock-ups |
| Draft (Gate 1) | `lib/draft.py` | `reel.json`: concept, keyword (never a used one), 50/50 layout (rotated), VO lines, scene types, facts, caption fields, confirm list. Uses Ollama when running, otherwise a structural draft from the case-study chapters |
| Voice | `lib/voiceover.py` | Kokoro `am_michael`, edge silence trimmed, cleaned; Whisper word timings drive the on-screen word reveals |
| Music + SFX | `lib/music.py` + `build.py` | original bed with its sections timed from the VO (tension → drop before the work → groove → outro), impacts, a whoosh on each seam move, soft ticks on word reveals |
| Overlay | `lib/template/index.html` | data-driven 50/50 frame: client world (their photos with slow push-ins, font, accent) and iOceane world (#14181F, blue→mint, Sora) split by a moving seam; co-brand pill, chapter labels, device mock-ups scrolling the client's real site, count-up facts, keyword chip, equal-size logo lock-up end card |
| Finish | `lib/render.js` + `lib/finish.sh` | frames rendered in parallel browsers, VO ducks the music, two-pass loudness, vignette + grain, two-pass x264, `_qc.jpg` contact sheet of the final file |
| Deliver | `build.py` | `output/iOceane_x_<Client>_Case_Study_Reel.mp4`, `_qc.jpg`, `_caption.md` (house template), `_notes.md` (concept, VO, colours, sources, confirm list). Adds the reel to `registry.json` |

## reel.json (what you edit at Gate 1)
```jsonc
{
 "concept": "...", "keyword": "RIVER", "layout": "alternate",   // split | diagonal | alternate
 "voice": "am_michael", "speed": 1.1,                            // speed up to 1.15 if the VO runs past 38 s
 "palette": {"client_bg": "#F8F4F1", "client_accent": "#842424", ...}, "client_font": "Bebas Neue",
 "lines": [
  {"type": "hook", "world": "client", "vo": "Thirty years on India's wildest rivers.", "accent": ["rivers."]},
  {"type": "intro", "world": "both", "vo": "...", "sub": "Ladakh · Rishikesh · Nepal",
   "facts": [{"n": 30, "suffix": "+", "label": "Years"}]},
  {"type": "challenge", "world": "client", "label": "The challenge", "vo": "..."},
  {"type": "chapter", "world": "both", "label": "01 · Website", "vo": "We built ...", "device": "laptop", "scroll": 0.0},
  {"type": "proof", "world": "io", "label": "The result", "vo": "...", "facts": []},
  {"type": "cta", "world": "both", "vo": "Is your best story still offline?"}
 ],
 "caption": {...}, "confirm": [...]
}
```
- `type`: hook, line, intro, challenge, chapter, proof, cta (one scene per VO line; the end card is added automatically).
- `world`: `client` = their side, `io` = ours, `both` = 50/50. The seam moves between scenes.
- `text` (optional) shows different on-screen words than the VO says. Write the brand as **Eye-Ocean** in `vo`; the screen shows "iOceane".
- Pronunciation is automatic (`lib/spoken.py`): years as people say them (1995 → "nineteen ninety-five"), 750+ → "seven hundred and fifty plus", 40% → "forty percent", SEO/AEO/GEO/AI spelled out, and Indian names Kokoro gets wrong (Rishikesh, Nepal, Bengaluru, Ayurveda…). Every spoken line is printed as `SAY …` during the build. For a new client name, add `"pronounce": {"Annova": "Ah-nova"}` to reel.json. Check a respelling with: `/opt/creator/venv/bin/python -c "from kokoro_onnx.tokenizer import Tokenizer;print(Tokenizer().phonemize('Rishi-kesh','en-us'))"`
- `facts` on `proof` only when they're real published results (e.g. Organic Express +40%). Never invent numbers.

Small fixes after a render (colour, a line on screen, logo size): edit `reel.json`, then `case-study make <slug> --reuse-audio` (skips the voice and music).

## Setup
`creator-tools/setup.sh` installs everything (Kokoro ONNX voice files go in `/opt/creator/models/kokoro`). In a session: `ln -sf $PWD/case-study/bin/case-study /usr/local/bin/`.

## Known limits
- Visuals are the client's site photos and screenshots (stills with camera moves). Real client video would raise the quality; drop clips in and extend the template if you have them.
- The local model writes weak hooks. The real creative pass is the Gate 1 edit (yourself or Claude).
- Kokoro is clear but synthetic. The pack's Chatterbox cloning (`rules/original-SKILL.md`) sounds more natural but takes 10–20 min on CPU.
