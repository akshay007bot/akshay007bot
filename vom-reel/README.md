# VOM · Exhibit 006 · The VOM Standard (Reel R3)

40 s, 1080×1920, 30 fps, H.264 High + AAC 320k, −14 LUFS. Built only from VOM's own website photos (`photos/`).

- `python build_reel.py` renders `out/VOM_The_Standard_Reel.mp4` (score is made by `score.py` on first run; delete `out/score.wav` to regenerate)
- `python build_reel.py --preview [t …]` writes a key-frame sheet to `out/preview.jpg`
- `python cover.py` writes `out/VOM_The_Standard_Cover.jpg`

Use `/opt/creator/venv/bin/python` (numpy, scipy, opencv, pillow). Fonts: Michroma (OFL, `fonts/`), Inter, JetBrains Mono.
Music and sound design are original, synthesised in `score.py` (no samples, no licensing needed).
To swap in real footage later: replace entries in the shot list `S` in `build_reel.py`.

## v2 (premium cut with voice-over) — `out/VOM_The_Standard_Reel_v2.mp4`
1. `python vo.py` — male neural voice (en-US Andrew, free Edge-TTS via Hugging Face Space), pitch −4 Hz, bass-warmed EQ. Edit `LINES` to change the script.
2. `python vom_standard_v2.py` — picture (bloom, anamorphic streaks, rack focus, impact shake, brand bug) + `score2.py` mix (VO ducks the music). `--preview` for a key-frame sheet.

## v3 (cinematic, re-voiced) — `out/VOM_The_Standard_Reel_v3.mp4`
`python vo.py` then `python vom_standard_v3.py` (`--preview` for key frames). Adds 2.5D depth parallax on hero shots
(rembg masks cached in `out/masks/`), drifting haze + dust, zoom-blur impacts, an engine cold-open (synthesised in `score2.py`).
Voice: en-US Brian (clearest of 8 free voices in a Whisper-scored audition), no pitch shift, bass via EQ.
