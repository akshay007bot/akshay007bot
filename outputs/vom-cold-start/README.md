# VOM "Cold Start" — new voiceover + sound design

| File | What |
|---|---|
| `vom-cold-start-FINAL.mp4` | Final 1080×1920 reel: Microsoft neural voice (en-GB Ryan, via free edge-tts), music bed, sound design (−14.6 LUFS, social-ready) |
| `voiceover-only.wav` | Voice track alone, for re-editing in CapCut/Premiere |
| `full-audio-mix.mp3` | Full audio mix alone |
| `captions.srt` | Upload as platform captions (YouTube/Facebook/LinkedIn) |
| `post-copy.md` | Caption, hashtags, Shorts titles, hook variants |

All audio made locally and free: voice = edge-tts en-GB-RyanNeural (earlier Kokoro take kept as `alt-kokoro-voice.mp4`); music and SFX synthesized from scratch, so there's no licensing or Content ID risk.
Rebuild: `python src/vo.py bm_george vo2/g 1.0 < src/script.txt` (in /opt/creator/venv), then `python src/mix.py <workdir>`. Edit `src/script.txt` to change the words.

## v3 — real photos (client feedback: "rest is fine, just use pictures from the gallery")
`vom-cold-start-REAL-PHOTOS.mp4` — same voiceover, music and VOM logo cards; every AI visual replaced with photos from the client's "VOM Car Pix" iCloud album (v5: script-matched, mixed brands, one gauge only — album #881 Audi in fog, #159 battery tester, #24 rev counter, #771 Aston START/STOP, #1 technicians; numbers refer to photo-options numbering in src/album-index.json). Type: Michroma (display), Inter (body), JetBrains Mono (labels). Built with `src/render_photos.py`.

## v6 (client picks)
Client chose 3 Bugatti photos: #122 steering column (battery line), #847 gauges (idle line), #123 START button (slow-start line). Opening (#881 Audi in fog) and DM card (#1 technicians) kept.

## v7 (client: "remove the first Audi pic, just use [the 3 photos]")
Only #123 START button (opener close-up + slow-start scene), #122 steering column, #847 gauges. Audi and technicians removed; DM card on black.

## v8 — FINAL (vom-cold-start-FINAL-v8.mp4)
Client notes: start with the steering pic; no boxes (all full-bleed, uniform); only the 3 Bugatti photos. Tight VO timing (no dead air), crossfades, self-drawn VOM cards, sharper resize from originals. Built with `src/build_v8.py`.

## v9 — FINAL (vom-cold-start-FINAL-v9.mp4)
Less crop: photos shown near full width, feathered top/bottom into a blurred copy (no box edges). Built with `src/build_v9.py`.
