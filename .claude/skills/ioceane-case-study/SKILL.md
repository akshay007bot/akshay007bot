---
name: ioceane-case-study
description: Make an iOceane co-branded case-study reel ("[client] × iOceane") from ioceane.com/case-studies with the local case-study automation. Use when the user asks for a case study reel/video, a client reel, "make a reel about <client>", "next case study", or to batch case studies.
---

# iOceane case-study reel (automated)

Tool: `case-study` (in `case-study/bin`, put on PATH with `ln -sf $PWD/case-study/bin/case-study /usr/local/bin/`). Read `case-study/README.md` once.

1. `case-study list` to find the slug (or `case-study next`). Then `case-study new <slug>` (add `--client-url` if no client site was found).
2. **Gate 1: you are the creative director.** Read `case-study/rules/house-style.md` and `brand-and-rules.md`, `work/<slug>/research/cs.txt` and `research.json`, then rewrite `work/<slug>/reel.json`: a fresh curiosity hook (never a line listed in the rules), a short client intro with their real facts, the challenge, one chapter per service actually in the case study ("we" voice), proof using only real facts, a question CTA and a new keyword not in `registry.json`. 85–105 words. Fill the caption fields. Show the user the concept + script table and wait for "go", unless they already said to go ahead.
3. `case-study preview <slug>`, then Read `work/<slug>/preview_sheet.jpg`. Fix empty or unreadable moments in reel.json, then `case-study make <slug> --reuse-audio`.
4. Read `output/..._qc.jpg`. Deliver: the MP4 (SendUserFile), the caption, an honest score out of 100 with what holds it back, and the confirm-before-posting bullets from `_notes.md`.
