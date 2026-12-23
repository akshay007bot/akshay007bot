# Production pipeline (commands)

`SK` = this skill's folder. Work in a project folder, e.g. `~/ioceane/<client>_reel/`. Every script prints what it made.
Tools expected (all free): ffmpeg, Python with kokoro-onnx, faster-whisper, numpy, scipy, soundfile, Pillow; Node with Playwright + Chromium.

## 1. Research
```bash
node $SK/scripts/capture_site.js https://ioceane.com/case-studies/<slug> site cs      # cs.txt = case study text
node $SK/scripts/capture_site.js https://<client-site>/ site client                     # screenshots + logo URLs
curl -sO <client logo url>;  python $SK/scripts/trim_logo.py logo.png client_trim.png
```
Look at the screenshots (Read the PNGs) to learn the client's palette and type. Sample the logo colour with Pillow if needed.
Instagram needs a login and won't load. The owner's reels are public at facebook.com/ioceanebranding/reels (Playwright can read captions and screenshot frames).

## 2. Voiceover
```bash
python $SK/scripts/voiceover.py lines.json audio --voice am_michael --speed 1.12
```
Check the printed transcript says "iOcean" where the script says Eye-Ocean, and that the length is ≤ 39 s. `audio/lines.json` has per-line times, `audio/words.json` per-word times — use word starts as `data-t` values in the overlay.

## 3. Music
Set the sections from the VO timings: hook-end = start of the "twist" line, drop-end = start of the reveal line, main-end = start of the CTA question, impacts on the first frame, the twist, the reveal and the logo.
```bash
python $SK/scripts/music.py audio/music.wav --dur 40 --hook-end 13.35 --drop-end 16.1 --main-end 34.7 --hats 24.1 --impacts 0.1,13.4,16.1,38.6
```

## 4. Footage + plate
```bash
node $SK/scripts/mixkit_search.js walkie-talkie control-room radio-antenna
curl -o stock/<ID>.mp4 https://assets.mixkit.co/videos/<ID>/<ID>-720.mp4
ffmpeg -ss 5 -i stock/<ID>.mp4 -frames:v 1 -vf scale=480:-1 thumb.jpg     # look at it; note the subject's x for "cx"
python $SK/scripts/plate.py shots.json plate.mp4 --grade warm --bg 0A0A0A
```
Stock scenes sit under transparent overlay scenes; all other time is a solid gap covered by opaque HTML scenes.

## 5. Overlay (HTML → PNG frames)
Start from `assets/example_overlay_mr.html` (the approved MR reel). Its structure:
- `.sc` scenes with time windows in `const S={id:[start,end,fadeIn,fadeOut]}`; `.op` = opaque scene.
- `.w` words with `data-t` = Whisper word start → blur-up reveal.
- `#pill` co-brand pill, `.lockup` logo pairing, `.chap` chapter label, `.stat` counters + `.dots`.
- `window.render(t)` sets every style from t — rendering is deterministic, frame by frame.
Restyle the CSS variables, fonts (Google Fonts CSS saved next to the HTML) and scenes for the new client. Copy logos, screenshots and `assets/ioceane_logo_white_trim.png` next to the HTML.
```bash
node $SK/scripts/render_overlay.js overlay/index.html prev preview 2.4,9.6,15.9,20.2,30,36.6,39.5
ffmpeg -pattern_type glob -i 'prev/p_*.jpg' -vf scale=270:-1,tile=6x2 sheet.jpg     # look, fix, repeat
$SK/scripts/render_all.sh overlay/index.html frames 1200                              # 40 s × 30 fps
```

## 6. Finish
```bash
$SK/scripts/finish.sh plate.mp4 frames audio/vo_clean.wav audio/music.wav ~/ioceane/<Client>_Case_Study_Reel.mp4 40
```
Read the `_qc.jpg` it writes before delivering.

## Pitfalls already hit
- `cd` inside a backgrounded `( … ) &` group doesn't carry over — use absolute paths.
- Concatenating clips with different SAR fails → everything goes through `setsar=1` (plate.py does it).
- faster-whisper can't decode files on some PyAV versions → pass a numpy array (voiceover.py does it).
- Mixkit pages return a Cloudflare 429 to curl → use mixkit_search.js (real browser); the CDN works with curl.
- Kokoro adds edge silence → trimmed per line; otherwise reels run 45 s+.
