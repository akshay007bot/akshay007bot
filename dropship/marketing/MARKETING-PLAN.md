# Marketing pack (drafts only — nothing is posted or paid without your approval)

## Strategy for ₹0–₹1,500 of ad money
1. **Weeks 1–2, free:** post a faceless Reel every day on Instagram (@rasoiware) and YouTube Shorts. Hands, product, counter. No face, no voice needed (on-screen text + music, or a free AI voice from `make-short`).
2. **Week 3:** the best Reel by saves/shares gets a **₹100/day boost for 5 days** (₹500, **needs your approval**).
3. **Keep going only if** cost per sale < profit per sale (blender: below ₹400). The bot's `/profit` tracks it after you log ad spend with `/expense 500 ads`.

## Audience suggestions (Meta Ads)
| Audience | Age | Interests | Product |
|---|---|---|---|
| Working urban professionals | 22–35 | Fitness, protein, gym, smoothies | Blender |
| Young home-makers / new couples | 24–38 | Cooking, home décor, kitchen | Chopper, board |
| Hostel / PG students | 18–24 | Fitness, college, healthy eating | Blender |
Locations: Bengaluru, Mumbai, Pune, Hyderabad, Delhi NCR, Chennai (faster delivery and more prepaid buyers). Placements: Reels + Stories only.

## Reel scripts (15–20 s, faceless)
**Blender: "Desk smoothie"**
- 0–2 s: banana + milk drop into the bottle. Text: *"Smoothie at my desk in 40 seconds"*
- 2–8 s: press button, blending close-up.
- 8–13 s: unscrew, sip, put back in bag. Text: *"No mixer jar to wash."*
- 13–17 s: charging from laptop. Text: *"USB charge · 380 ml · ₹799 · free delivery"*
- CTA: *"Link in bio"*

**Chopper: "Garlic in 5 seconds"**
- 0–2 s: hand peeling garlic, annoyed. Text: *"Daily tadka problem 👇"*
- 2–7 s: cloves in, one press, minced. Text: *"5 seconds. No smelly fingers."*
- 7–12 s: same for ginger, chilli.
- 12–15 s: Text: *"250 ml · USB rechargeable · ₹549"*

**Board: "The smell test"**
- 0–3 s: wooden board with turmeric stain. Text: *"Your board smells of last week's onion?"*
- 3–9 s: chop onion on steel board, rinse, wipe dry, shine.
- 9–14 s: Text: *"Steel. Made in India. 31 × 20 cm. ₹549"*

Make any of them into a video with the free tool already in this repo: `make-short --script script.txt --bg clip.mp4`.

## Ad copy (primary text)
- *Blender:* "Fresh smoothie, zero mixer jar to wash. Blend and sip from the same 380 ml bottle — charges by USB. ₹799, free delivery across India."
- *Chopper:* "Garlic, ginger, chilli — minced in one press. Small, cordless, rinse-clean. ₹549 with free delivery."
- *Board:* "Stainless steel doesn't hold onion or meat smells. Made in India, 31 × 20.5 cm with a measuring edge. ₹549."
Rules: no "best in India", no fake "70% OFF", no health claims, no invented reviews.

## 4-week calendar
| Week | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| 1 | Brand intro carousel | Blender Reel | Board Reel | Chopper Reel | "3 hostel kitchen hacks" | Blender recipe (banana-oat) | Bot sends next week's ideas |
| 2 | Chopper Reel v2 | "Steel vs wood board" | Blender protein shake | Tadka in 2 min | FAQ carousel (delivery, returns) | Behind the box (packing) | Review week |
| 3 | Best Reel boosted (approval) | Recipe Reel | Board care tip | Chopper onion test | Prep-kit bundle | User question answered | Review spend |
| 4 | Repost top Reel | New recipe | "What's in our kitchen" | Comparison myth-buster | Bundle reminder | Poll story | Monthly review |

The n8n workflow "05 Marketing" sends new draft hooks to Telegram every Sunday. If you later add a local AI (Ollama), the drafts are richer.

## Performance tracking
Log every rupee of ads: `/expense 100 ads boost reel 3`. `/profit` then shows net profit after ads. In Meta Ads Manager, read **Cost per purchase**. If it's above the product's "profit before ads" from the research table, pause the ad.
