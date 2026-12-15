# iOceane Studio · designer automations

Turns the iOceane client pack into on-brand, QC'd deliverables with free local tools
(Python + Chromium/Playwright for design, ffmpeg + Edge-TTS/Kokoro for reel animatics). No paid credits.

```bash
ln -sf $PWD/ioceane-studio/studio /usr/local/bin/studio      # once per session
studio init path/to/iOceane_Client_Pack.zip                  # once per pack (re-run when the brief changes)
```

## What it automates

| Step | Command | What happens |
|---|---|---|
| Brand profiles | `studio init <zip>` · `studio clients onewolf` | Reads `00_Client_Master_Brief.md` and builds every client's palette (with colour roles), fonts, contacts, CTA, banned phrases, required phrases, AI label, disclaimer, VO pronunciation fixes, open questions, past hooks and usual hashtags. Nothing is hard-coded per client: edit the brief, re-run `init`. |
| Weekly cycle | `studio plan --start 2026-12-14` | Day 1 static · Day 2 carousel · Day 3 reel brief for every client, pre-filled with brand rules, hashtags, boxed-text / real-photo settings. |
| One brief | `studio new vedrx static "Your hook"` | Scaffolds a brief and checks the hook immediately. |
| Copy QC | `studio check brief.yaml` | Freshness vs. everything already used (exact hooks + repeated 4-word phrases, with brief facts, prices and contacts allowed), banned phrases, missing contact, AI labels, disclaimers, client voice (e.g. VOM: no "!"), unconfirmed claims (₹38,999, Goa, pets…), caption length and hashtags. |
| Make | `studio make brief.yaml [more.yaml…]` | Renders 4:5 PNGs at 2160×2700 (statics, carousels + contact sheet) or 1080×1920 reel frames + `reel_animatic.mp4` with voice-over and `.srt`. Text auto-fits; fonts come from Google Fonts or the client's own TTFs; the logo variant is picked for the background. Writes `caption.txt`, `qc.json` and `spec.md`. |
| Ledger | `studio used reputick "Hook"` | Marks a hook as used so future checks reject it. |

`spec.md` is the house deliverable: concept, copy, HEX colours and fonts, caption, an honest QC score with every
deduction listed, a checklist of client rules a script cannot verify, and 2–4 points to confirm.

## Themes (picked from the brief, override with `theme:`)
- `bold` — house style: dark, accent second headline line, labelled cards, mono strip, big contact (MR, VedRx, ANNOVA, Reputick, OSEO). `boxed: true` gives VedRx-style boxed text.
- `estate` — One Wolf feed: sky gradient, centred gold mark, serif + green italic, terracotta rule/box, numbered circles, dark-green pill.
- `atelier` — VOM: monochrome, Michroma caps, mono labels, no colour.

## Brief cheatsheet
```yaml
client: onewolf            # any unique part of the name
format: static             # static | carousel | reel   (size: linkedin | story | square for other ratios)
eyebrow: NORTHERN COUNTY
headline: ["Line one,", "accent line."]
subhead: One sentence.
points: [{label: FACT, text: "…"}]          # cards / numbered circles
strip: [Service, Service]                   # mono strip / icon strip
credentials: ["20+ years"]
background: {image: photo.jpg, ai: true}    # or asset:OneWolf/nc-map-hq.png; kind: representative
slides: [{headline: "…", body: "…", num: "15"}]          # carousel
beats: [{secs: 3, text: ["On screen"], vo: "Spoken"}]    # reel
caption: {hook, body, bullets, close, hashtags}          # or a plain string
confirm: ["anything the client must confirm"]
```
See `examples/` for a full static, carousel and reel.

## Notes
- The client pack and outputs live in `pack/` and `work/` and are git-ignored (this repo is public). Download or move outputs before the session ends.
- Edge-TTS cannot get through the cloud sandbox proxy, so reels fall back to offline Kokoro (British male voice). On a normal connection Edge-TTS Indian/Australian voices are used automatically.
- Animatics are for timing and approval; drop real footage or labelled AI clips over the same beats for the final edit.
- Contrast is checked on flat brand colours, not over photos: always eyeball the PNGs.
