from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "02_Meta_Ads_Sales_Campaign_Step_by_Step"
M = "meta.html"

SCENES = [
    S("Part 2 · Sales campaign", """Welcome to part two. Today we build a complete Sales campaign in Meta Ads Manager,
      every setting, from the first click to publish. Our sample shop, Bloom Kurtis, wants online orders for its festive sale.""",
      slide({"type": "title", "kicker": "Meta Ads course · Part 2", "title": "Create a Sales Campaign, Step by Step",
             "sub": "Campaign → Ad set → Ad · Budget · Bid strategy · Audience · Placements · Creative · Publish",
             "foot": "Practice replica of Meta's screens for learning"})),

    S("Before you start", """Before you start, keep these ready. The pixel must be sending Purchase events.
      A fast landing page on mobile. Three to five ad creatives, ideally videos. And a budget that can give you
      around fifty purchases a week. A simple rule: daily budget should be at least five times the cost of one sale.""",
      slide({"type": "list", "title": "Ready before you click Create", "show": 0, "items": [
          ["Pixel firing Purchase with value", "Check Events Manager: green dot on Purchase"],
          ["Landing page that loads fast on mobile", "Under 3 seconds. Price and Buy button visible."],
          ["3–5 creatives", "Reels-style videos (9:16) + square images (1:1)"],
          ["Enough budget", "Daily budget ≈ 5 × your target cost per sale. ₹250 target → ₹1,250/day"],
          ["A clear offer", "e.g. Flat 40% off, free shipping, COD available"]]}),
      step(1), step(2), step(3), step(4), step(5)),

    S("Create", """Open Ads Manager. This is a new ad account, so it's empty. Click the green Create button.""",
      page(M, "S.empty=true;go('home');renderTable()"), click("#create-btn")),

    S("Objective", """Meta asks for your campaign objective. This is the most important choice, because Meta will
      find people who are likely to do exactly this action. Awareness is for reach. Traffic for clicks.
      Engagement for messages and video views. Leads for forms. App promotion for installs. And Sales for purchases.""",
      zoom("#m-create .modal", 30, 1.5), click("#obj-awareness"), click("#obj-traffic"), click("#obj-engagement"),
      click("#obj-leads"), click("#obj-app")),

    S("Objective", """We want online orders, so choose Sales. Keep buying type as Auction, and click Continue.""",
      click("#obj-sales"), mark("#obj-info"), pause(1), unmark(), unzoom(), click("#create-continue")),

    S("Campaign · Name", """This is the editor. On the left you see the three levels: campaign, ad set and ad.
      We start at campaign level. Give a clear name. A good habit: shop, offer, objective and month.""",
      mark(".tree"), pause(1.2), unmark(), zoom("#c-namecard", 40, 1.8), typ("#c-name", "Festive Sale – Sales – Dec 2026"), unzoom()),

    S("Campaign · Special categories", """Special ad categories: you must declare this only if your ads are about loans
      or credit cards, jobs, housing, or politics. These have extra targeting limits. For a clothing shop, leave it empty.""",
      mark("#c-sac"), pause(1), unmark(), click("#c-sac-dd"), pause(1.2), click("#c-sac-dd .opt-i:last-child")),

    S("Campaign · Advantage+", """Next you see Advantage plus campaign. It means Meta's automation is on for budget,
      audience and placements. For most small businesses this works well. We will still look at each setting, so you understand it.""",
      scroll("#c-col", "#c-advplus", 20), mark("#c-advplus")),

    S("Campaign · Budget", """Now the budget. Advantage plus campaign budget, also called CBO, is switched on.
      It means you set one budget for the whole campaign, and Meta moves money to the ad set that performs best.""",
      unmark(), scroll("#c-col", "#c-budgetcard", 20), mark("#c-budgetcard .desc")),

    S("Campaign · Daily or lifetime", """You can choose a daily budget, the average you spend each day,
      or a lifetime budget, the total for the whole campaign. Daily is easier to control. Let's keep Daily, and type one thousand rupees.""",
      unmark(), click("#c-budtype"), pause(1.5), click("#c-budtype .opt-i:first-child"),
      zoom("#c-budgetcard", 40, 1.7), typ("#c-budget", "₹1,000.00"), unzoom()),

    S("Campaign · Bid strategy", """Next, the bid strategy. Highest volume gets the most purchases for your budget.
      Use it to start. Cost per result goal keeps your average cost near a target. ROAS goal aims for a return,
      like three times your spend. And bid cap is for experts. Choose Highest volume.""",
      click("#c-bid"), zoom("#c-bid .menu", 30, 1.7), pause(3), unzoom(), click("#bid-hv")),

    S("Campaign · A/B test", """Leave A B test off for now. We'll learn testing in the optimisation part. Click Next to go to the ad set.""",
      scroll("#c-col", "#c-ab", 120), mark("#c-ab"), pause(1), unmark(), click("#ed-next")),

    S("Ad set · Name", """Now the ad set level. This is about who, where and when. Name it by the audience, for example Broad, India, women 22 to 45.""",
      zoom("#as-col .card:first-child", 40, 1.8), typ("#as-name", "Broad – India – Women 22-45"), unzoom()),

    S("Ad set · Conversion location", """Conversion location: where do you want the sale to happen?
      Website, app, WhatsApp chat, or a phone call. Our shop sells on its website, so keep Website.""",
      mark("#as-conv .rad.sel"), pause(1), unmark(), zoom("#as-conv", 30, 1.5), pause(1)),

    S("Ad set · Performance goal", """Performance goal tells Meta what to optimise for. Maximise number of conversions gets the most orders.
      Maximise value finds people who spend more, which is good when your products have very different prices. Keep number of conversions.""",
      click("#as-goal"), pause(2.5), click("#as-goal .opt-i")),

    S("Ad set · Conversion event", """Now choose the dataset, which is our pixel, and the conversion event. Select Purchase.
      If your shop is new and has fewer than about fifty purchases a week, you can start with Add to cart, then switch to Purchase later.""",
      mark("#as-pixel"), pause(1), unmark(), click("#as-event"), pause(1.2), click("#ev-purchase"), unzoom()),

    S("Ad set · Cost goal", """Cost per result goal is optional. Leave it empty at the start, so Meta can learn freely.""",
      mark("#as-costgoal"), pause(1.5)),

    S("Ad set · Schedule", """Budget and schedule. The budget is already set at campaign level. Choose a start date.
      Our festive sale ends on the seventeenth, so tick Set an end date. For an always-on campaign, you can leave it open.""",
      unmark(), scroll("#as-col", "#as-budget", 20), click("#as-end"), mark("#as-budget")),

    S("Ad set · Locations", """Audience controls are hard limits. Location: India is already added. If you deliver only to some cities,
      remove India and add those cities. Minimum age is eighteen.""",
      unmark(), scroll("#as-col", "#as-aud", 20), zoom("#as-aud", 30, 1.5), mark("#aud-locbox"), pause(1.5), unmark(), mark("#aud-min")),

    S("Ad set · Exclusions", """Here you can exclude custom audiences. A smart move: exclude people who bought in the last seven days,
      so you don't pay to show them the same offer again.""",
      unmark(), typ("#aud-excl", "Purchasers – last 7 days"), unzoom()),

    S("Ad set · Advantage+ audience", """Advantage plus audience is on. Meta's AI finds buyers on its own. The fields here are only suggestions,
      a starting hint. Let's suggest age twenty-two to forty-five, and women.""",
      scroll("#as-col", "#as-advaud", 20), zoom("#as-advaud", 30, 1.5),
      click("#aud-agemin"), click("#age-22"), click("#aud-agemax"), click("#age-45"), click("#g-women")),

    S("Ad set · Detailed targeting", """Detailed targeting lets you add interests and behaviours, like ethnic wear or online shopping.
      Tip: start broad. When the pixel has data, broad targeting often gives cheaper sales than narrow interests.""",
      typ("#aud-int", "Ethnic wear"), js("addChip('#aud-int-chips','Ethnic wear (Interest)');fill('#aud-int','')"),
      typ("#aud-int", "Online shopping"), js("addChip('#aud-int-chips','Engaged shoppers (Behaviour)');fill('#aud-int','');setAudSize('21.6M – 25.4M','2.1K – 6.2K','3 – 8')"),
      unzoom(), mark("#r-auddef")),

    S("Ad set · Placements", """Placements: where the ads appear. Advantage plus placements is recommended. Meta shows your ad
      across Facebook, Instagram, Messenger, Threads and the Audience Network, and spends more where it works.""",
      unmark(), scroll("#as-col", "#as-plc", 20), mark("#plc-adv")),

    S("Ad set · Manual placements", """With manual placements you choose yourself. For example, for a fashion brand you may keep only Facebook and Instagram,
      and turn off Audience Network, which can bring low-quality clicks. For beginners, Advantage plus placements is fine. Let's go back to it.""",
      unmark(), click("#plc-manual"), zoom("#as-plc", 30, 1.5), click("#pl-an"), mark("#pl-apps"), pause(1), unmark(), unzoom(), click("#plc-adv")),

    S("Ad set · Estimates", """On the right, check the audience definition and the estimated daily results. These are only estimates. Click Next to create the ad.""",
      mark("#r-adset"), pause(1.5), unmark(), click("#ed-next")),

    S("Ad · Identity", """Ad level. This is what people will see. Name the ad by its creative, for example Reel, Diwali try-on.
      Under Identity, choose your Facebook Page and Instagram account. The ad will show from these.""",
      typ("#ad-name", "Image – Festive 40% off"), mark("#ad-identity")),

    S("Ad · Format", """Ad setup: choose Create ad. Then the format. Single image or video is one picture or video.
      Carousel shows two to ten cards people can swipe, great for many products. Collection opens a full screen shop from your catalogue.""",
      unmark(), scroll("#ad-col", "#ad-setup", 20), zoom("#ad-setup", 30, 1.6), click("#fmt-carousel"), click("#fmt-collection"), click("#fmt-single"), unzoom()),

    S("Ad · Destination", """Destination: Website. Paste the page where people can buy, ideally the sale page, not just your home page.""",
      scroll("#ad-col", "#ad-dest", 20), typ("#ad-url", "https://bloomkurtis.in/festive-sale")),

    S("Ad · Media", """Now add your creative. Click Add media and choose the image or video. Use square for feeds and vertical
      nine by sixteen for Reels and Stories. Select it and click Done. The preview on the right updates.""",
      scroll("#ad-col", "#ad-creative", 20), click("#ad-media"), click("#th-a"), click("#media-done"), mark("#pv-card")),

    S("Ad · Primary text", """Primary text is the text above the image. Start with the hook, the offer, in the first line, because only about
      125 characters show before See more. Then add a reason to act now.""",
      unmark(), typ("#ad-primary", "Festive Sale is LIVE 🌸 Flat 40% OFF on 500+ kurtis. Free shipping + COD. Sale ends 17 Dec!"),
      mark("#pv-card .pt")),

    S("Ad · Headline", """Headline: short and clear, around forty characters. Description is optional. Then the call to action button.
      For an online shop, Shop now is the best choice.""",
      unmark(), typ("#ad-headline", "Flat 40% Off Festive Kurtis"), typ("#ad-desc", "Free shipping · Easy returns"),
      click("#ad-cta"), pause(1), click("#cta-shop"), mark("#pv-card .pb")),

    S("Ad · Preview", """Always check the preview in different placements. Here is how it looks in Instagram Stories.
      If text is cut or the image looks bad in vertical placements, add a nine by sixteen version.""",
      unmark(), click("#pv-plc"), click("#pv-ig"), mark("#r-ad"), pause(1), unmark(), click("#pv-plc"), click("#pv-plc .opt-i:first-child")),

    S("Ad · Tracking", """Finally, Tracking. Website events are on with our pixel. Add U T M parameters, so you can also see these sales in Google Analytics.""",
      scroll("#ad-col", "#ad-track", 20), zoom("#ad-track", 30, 1.7),
      typ("#ad-utm", "utm_source=facebook&utm_medium=paid&utm_campaign=festive_sale"), unzoom()),

    S("Publish", """Everything is ready. Click Publish. Meta now reviews your ad, usually within a few hours, maximum twenty-four hours.""",
      click("#ed-publish"), zoom("#m-pub .modal", 40, 1.6), pause(1), unzoom(), click("#pub-ok")),

    S("In review", """Back in Ads Manager, your campaign shows In review. When it is approved, it changes to Active and starts spending.""",
      mark("#row-camp-0")),

    S("Learning phase", """After it goes live, the ad set enters the Learning phase. Meta is testing who buys.
      Results jump up and down in the first few days. It needs around fifty results in a week to exit learning.
      So don't edit anything for the first three to five days. Big edits restart learning.""",
      slide({"type": "flow", "title": "After you publish: the learning phase", "show": 0, "items": [
          {"icon": "🕵️", "h": "Review", "p": "Up to 24 hours"},
          {"icon": "🧪", "h": "Learning", "p": "Meta tests who converts. Costs are unstable."},
          {"icon": "🎯", "h": "~50 results / week", "p": "Needed to exit learning"},
          {"icon": "✅", "h": "Active (stable)", "p": "Now judge performance and optimise"}],
          "note": "Don't touch budget, audience or creative for 3–5 days. Big edits restart learning."}),
      step(1), step(2), step(3), step(4), step(5)),

    S("Summary", """That's a complete Sales campaign. In part three, we'll see how the other objectives are different:
      Awareness, Traffic, Engagement with WhatsApp, Leads with instant forms, and App promotion.""",
      slide({"type": "list", "title": "Part 2 done ✅", "icons": ["✓"] * 6, "items": [
          ["Campaign", "Sales objective · ₹1,000/day CBO · Highest volume"],
          ["Ad set", "Website · Purchase · India · Advantage+ audience & placements"],
          ["Ad", "Single image · Strong hook · Shop now · UTM tracking"],
          ["Exclude recent buyers", "Don't pay to show them the same offer"],
          ["Don't edit during learning", "Wait 3–5 days before judging"]],
          "foot": "Next: Part 3 · The other 5 objectives"})),
]
