# Meta Ads + Google Ads course (screen-recording style)

Seven videos that walk through realistic copies of Meta Ads Manager and Google Ads, with a moving
cursor, clicks, typing, zoom-ins, highlights, an English voiceover and burned-in subtitles.
The sample business is a fictional kurti shop, "Bloom Kurtis". Amounts are in ₹.

| # | Video | Covers |
|---|-------|--------|
| 1 | `out/01_Meta_Ads_Setup_and_Basics.mp4` | What Meta ads are, auction, business portfolio, ad account (INR / IST), UPI payment, Pixel + Conversions API, standard events, campaign structure, Ads Manager tour |
| 2 | `out/02_Meta_Ads_Sales_Campaign_Step_by_Step.mp4` | Full Sales campaign: objective, CBO budget, bid strategies, conversion event, schedule, audience controls, Advantage+ audience, placements, ad creative, preview, UTM, publish, learning phase |
| 3 | `out/03_Meta_Ads_All_Campaign_Objectives.mp4` | Awareness (reach, frequency cap), Traffic (landing page views), Engagement (click-to-WhatsApp), Leads (instant forms), App promotion |
| 4 | `out/04_Meta_Ads_Optimization.mp4` | Key metrics, break-even CPA/ROAS, custom columns, funnel diagnosis, kill losers, breakdowns, scaling, automated rules, A/B tests, weekly routine |
| 5 | `out/05_Google_Ads_Setup_and_Search_Campaign.mp4` | Google vs Meta, Ad Rank & Quality Score, account + billing, conversion tracking (Google tag, enhanced conversions), match types, full Search campaign with RSA + assets |
| 6 | `out/06_Google_Ads_All_Campaign_Types.mp4` | Performance Max, Shopping, Display remarketing, YouTube Video, Demand Gen, App |
| 7 | `out/07_Google_Ads_Optimization.mp4` | Metrics, segments, search terms & negative keywords, Quality Score fixes, ad strength, recommendations, target CPA, routine |

Each video has a matching `.srt` subtitle file.

The screens are practice copies built for learning (`ui/`), not real Meta/Google pages, and the
real products change their layout often, so buttons may look slightly different in your account.

## Rebuild

```bash
pip install piper-tts pillow numpy
# voice: https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/hfc_female/medium
#   put en_US-hfc_female-medium.onnx(+.json) in build/voices/
python3 build.py p1_meta_setup      # or p2_meta_sales, ..., p7_google_optimize
```

Needs ffmpeg, Node and Playwright with Chromium. Scripts live in `parts/` (narration + clicks per
scene); `engine/capture.mjs` drives the UI and takes screenshots, `engine/compose.py` adds the cursor,
zooms, highlights, subtitles, voice and music.
