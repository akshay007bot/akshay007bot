# Marketing pack (drafts only — nothing is posted or paid without your approval)

## Strategy for ₹0–₹1,500 of ad money
1. **Weeks 1–2, free:** post a faceless Reel every day on Instagram (@rasoiware) and YouTube Shorts. Hands, product, counter. No face, no voice needed (on-screen text + music, or a free AI voice from `make-short`).
2. **Week 3:** the best Reel by saves/shares gets a **₹100/day boost for 5 days** (₹500, **needs your approval**).
3. **Keep going only if** cost per sale < profit per sale (about ₹160–220 per order, see `research/PRODUCT-RESEARCH.md`). The bot's `/profit` tracks it after you log ad spend with `/expense 500 ads`.

## Audience suggestions (Meta Ads)
| Audience | Age | Interests | Product |
|---|---|---|---|
| Office chai lovers | 22–35 | Tea, office life, memes, desi humour | Cutting Chai Club mug |
| Gift buyers (Diwali, Raksha Bandhan, birthdays, Secret Santa) | 20–40 | Gifts, home décor | Masala mug, bottle |
| Gym / college / hostel | 18–28 | Fitness, college, hydration | Pani Pi Lo bottle |
Locations: Bengaluru, Mumbai, Pune, Hyderabad, Delhi NCR, Chennai. Placements: Reels + Stories only.

## Reel scripts (10–15 s, faceless)
**Cutting Chai Club: "4 PM"**
- 0–2 s: clock hits 4:00. Text: *"4 PM. You know what time it is."*
- 2–8 s: chai pours into the enamel mug, steam, two hands clink mugs.
- 8–12 s: close-up of the print. Text: *"½ glass. Full gossip."*
- 12–15 s: *"Cutting Chai Club mug · ₹499 · free delivery"*

**Adrak · Elaichi · Masala: "Pick your side"**
- 0–3 s: three spice jars on the counter. Text: *"Adrak, elaichi or masala? Comment 👇"*
- 3–10 s: hand grates ginger, crushes cardamom; chai boils.
- 10–14 s: mug turns to the camera. Text: *"My chai, my rules. ₹399"*

**Pani Pi Lo: "Mummy's voice"**
- 0–3 s: text *"POV: you haven't had water since breakfast"*; bottle placed on a desk.
- 3–9 s: the bottle turns, revealing *"PANI PI LO!"*; sip.
- 9–13 s: Text: *"Now Mummy's reminder comes with you. 750 ml steel · ₹599"*

Make any of them into a video with the free tool already in this repo: `make-short --script script.txt --bg clip.mp4`.

## Ad copy (primary text)
- *Chai mug:* "For the 4 PM chai break that nobody skips. Original Cutting Chai Club design on an enamel mug, printed in India. ₹499, free delivery."
- *Masala mug:* "Adrak, elaichi or full masala? Pick your side. Original design, printed to order. ₹399, free delivery."
- *Bottle:* "The reminder every Indian mother gave you, on a 750 ml steel bottle. ₹599, free delivery."
Rules: no "best in India", no fake "70% OFF", no invented reviews, no other brands' or film characters' art or names.

## 4-week calendar
| Week | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| 1 | Brand intro carousel (the 3 designs) | 4 PM Reel | Pick-your-side Reel | Pani Pi Lo Reel | "Chai types of India" carousel | Behind the print (Qikink mock-up → parcel) | Bot sends next week's ideas |
| 2 | Comment-poll Reel (adrak vs elaichi) | Office chai meme | Bottle at gym/desk | Gift-idea Reel | FAQ carousel (delivery, made to order) | Unboxing | Review week |
| 3 | Best Reel boosted (approval) | New design teaser (ask followers to vote) | Chai recipe | Desk setup | Gift bundle | User question answered | Review spend |
| 4 | Repost top Reel | Winning new design launch | "Chai stops of India" | Myth-buster | Bundle reminder | Poll story | Monthly review |

The n8n workflow "05 Marketing" sends new draft hooks to Telegram every Sunday. If you later add a local AI (Ollama), the drafts are richer.

## Performance tracking
Log every rupee of ads: `/expense 100 ads boost reel 3`. `/profit` then shows net profit after ads. In Meta Ads Manager, read **Cost per purchase**. If it's above the product's "profit before ads" from the research table, pause the ad.
