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
