from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "04_Meta_Ads_Optimization"
M = "meta.html"

SCENES = [
    S("Part 4 · Optimisation", """Welcome to part four, optimisation. Your campaigns are running. Now, how do you know what's working,
      and what should you change? We'll learn the key numbers, how to find problems, and how to scale what works.""",
      slide({"type": "title", "kicker": "Meta Ads course · Part 4", "title": "Read Results & Optimise",
             "sub": "Key metrics · Find the problem · Kill losers · Scale winners · Rules · A/B tests",
             "foot": "Practice replica of Meta's screens for learning"})),

    S("Key metrics", """First, the key metrics. C P M is what you pay for a thousand impressions. C T R is the percentage of people who click.
      C P C is the cost of one click. Cost per result, or C P A, is the cost of one sale or lead.
      ROAS is revenue divided by ad spend. And frequency is how many times one person saw your ad.""",
      slide({"type": "formula", "title": "The 6 numbers you must know", "show": 0, "items": [
          {"name": "CPM", "f": "Spend ÷ Impressions × 1000", "p": "Cost to show 1,000 times. India fashion: ₹80–₹300."},
          {"name": "CTR (link)", "f": "Link clicks ÷ Impressions", "p": "Is the ad interesting? Aim for 1%+ (Reels 1.5%+)."},
          {"name": "CPC (link)", "f": "Spend ÷ Link clicks", "p": "Cost of one visitor."},
          {"name": "Cost per result (CPA)", "f": "Spend ÷ Purchases (or leads)", "p": "THE main number. Compare with your profit per order."},
          {"name": "ROAS", "f": "Purchase value ÷ Spend", "p": "₹3 back for ₹1 spent = 3.0 ROAS."},
          {"name": "Frequency", "f": "Impressions ÷ Reach", "p": "Above ~3 on cold audiences = ad fatigue."}]}),
      step(1), step(2), step(3), step(4), step(5), step(6)),

    S("Break-even", """Before judging any number, know your break-even. If a kurti sells for one thousand two hundred rupees and your profit before ads
      is five hundred, then you can pay up to five hundred rupees per sale. That is your maximum cost per purchase, and your break-even ROAS is about two point four.""",
      slide({"type": "cards", "title": "Know your break-even first", "cols": 3, "show": 0, "items": [
          {"icon": "🏷", "h": "Order value ₹1,200", "p": "Average amount per order (AOV)"},
          {"icon": "💰", "h": "Profit before ads ₹500", "p": "After product cost, shipping, returns, GST"},
          {"icon": "🎯", "h": "Max CPA ₹500 · ROAS 2.4", "p": "Below ₹500 per sale = profit. 1,200 ÷ 500 = 2.4", "hl": True}]}),
      step(1), step(2), step(3)),

    S("When to judge", """Second rule: don't judge too early. Wait until an ad set has spent at least two to three times your target cost per sale,
      or three to five days. One bad day means nothing.""",
      slide({"type": "list", "title": "Patience rules", "show": 0, "items": [
          ["Wait for learning to finish", "3–5 days, or ~50 results per week"],
          ["Spend 2–3× your target CPA before killing", "Target ₹500 → wait until ₹1,000–₹1,500 spent"],
          ["Look at 7-day data, not today", "Daily numbers jump up and down"],
          ["Change one thing at a time", "Then you know what worked"]]}),
      step(1), step(2), step(3), step(4)),

    S("Read the table", """Open Ads Manager. Look at Results and Cost per result first. Festive sale: one hundred eighteen purchases at about two hundred seventy-five rupees.
      Below our break-even of five hundred, so it's profitable. Retargeting is even cheaper, one hundred seventy-seven.""",
      page(M, "go('home')"), zoom("#am-table", 10, 1.25), mark("#row-camp-0 td[data-c=res]", "#row-camp-0 td[data-c=cpr]"),
      pause(2), unmark(), mark("#row-camp-1 td[data-c=cpr]"), pause(1), unmark(), unzoom()),

    S("Columns", """The default columns don't show everything. Click Columns, and choose Performance and clicks.
      Now we see frequency, C P M, click-through rate and cost per click.""",
      click("#cols-dd"), click("#col-clicks"), zoom("#am-table", 10, 1.25)),

    S("Frequency", """Look at frequency. Retargeting is at three point nine. That's normal for a small retargeting audience,
      but on a cold audience above three, people are getting tired of your ad.""",
      mark("#row-camp-1 td[data-c=freq]"), pause(2), unmark(), unzoom()),

    S("Custom columns", """Better: make your own column set. Click Columns, then Customise columns. Tick amount spent, impressions, frequency,
      C T R, C P C, adds to cart, purchases, cost per purchase and purchase ROAS. Save it as a preset called Sales funnel, and apply.""",
      click("#cols-dd"), click("#col-custom"), zoom("#m-cols .modal", 20, 1.4), mark("#m-cols .grid2"), pause(2), unmark(),
      mark("#cc-name"), pause(1), unmark(), unzoom(), click("#cc-apply"), zoom("#am-table", 10, 1.25)),

    S("Find the problem", """Now you can find where the problem is, like a funnel. If C T R is low, people don't like the ad, so change the creative.
      If clicks are fine but few adds to cart, the problem is your website, price or offer. If many add to cart but few buy, check the checkout, shipping cost and payment options.""",
      unzoom(),
      slide({"type": "table", "title": "Find the problem in the funnel", "show": 0, "head": ["What you see", "Likely problem", "What to do"], "rows": [
          ["High CPM (₹400+)", "Narrow audience, low ad quality", "Go broader, improve creative"],
          ["Low CTR (< 0.8%)", "Ad is not stopping the scroll", "New hook, video, clear offer"],
          ["Good CTR, few add-to-carts", "Landing page / price / trust", "Faster page, reviews, better offer"],
          ["Many carts, few purchases", "Checkout problem", "COD, free shipping, fewer steps"],
          ["Frequency > 3, rising CPA", "Ad fatigue", "Fresh creatives every 2–3 weeks"]]}),
      step(1), step(2), step(3), step(4), step(5)),

    S("Ad sets", """Let's go deeper. Open the Ad sets tab. We have three audiences. Broad and lookalike are around two hundred thirty rupees per sale.
      The interest ad set is at four hundred sixty-six and says Learning limited, which means it can't get enough results.""",
      page(M, "go('home');S.cols_dd='Sales funnel';$('#cols-dd .val').textContent='Sales funnel';refresh()"),
      click("#tab-adset"), zoom("#am-table", 10, 1.25), mark("#row-adset-0 td[data-c=cpr]", "#row-adset-2 td[data-c=cpr]"),
      pause(1.5), unmark(), mark("#row-adset-1")),

    S("Turn off losers", """It has spent much more than two times our target, so turn it off. The campaign budget will move to the better ad sets automatically.""",
      unmark(), click("#sw-adset-1")),

    S("Ads", """Now the Ads tab. The Reel video has a two point six percent click-through rate and the cheapest sales.
      The static image has only zero point seven percent and frequency four point two. People are bored of it. Turn it off, and make more videos like the winner.""",
      unzoom(), click("#tab-ad"), zoom("#am-table", 10, 1.25), mark("#row-ad-0"), pause(2), unmark(), mark("#row-ad-2"),
      pause(1.5), unmark(), click("#sw-ad-2"), unzoom()),

    S("Breakdown · Age", """Breakdowns show who is buying. Go to Campaigns, click Breakdown, and choose Age.
      Twenty-five to forty-four year olds bring the cheapest sales. Use this to plan creatives for this age group.
      But don't narrow your targeting too quickly. Meta is already putting more money there.""",
      click("#tab-camp"), click("#bd-dd"), click("#bd-age"), zoom("#am-table", 10, 1.25)),

    S("Breakdown · Placement", """Now break down by placement. Instagram Reels gives the cheapest sales, and Audience Network is very expensive.
      This tells you to make more vertical Reels videos.""",
      unzoom(), click("#bd-dd"), click("#bd-plc"), zoom("#am-table", 10, 1.25), pause(2), unzoom(), click("#bd-dd"), click("#bd-none")),

    S("Scaling", """When something is profitable, scale it. There are two ways. Vertical scaling: increase the budget slowly,
      about twenty percent every two or three days. A big jump, like doubling, can restart learning and raise costs.
      Horizontal scaling: duplicate the winner to new audiences, or add new creatives.""",
      slide({"type": "compare", "title": "How to scale winners", "show": 0,
             "left": {"h": "⬆ Vertical", "items": ["Raise budget 15–20%", "Every 2–3 days", "Only if CPA stays under target", "Simple, safe"]},
             "right": {"h": "➡ Horizontal", "items": ["Duplicate to new audiences", "Lookalikes 1–3%, new cities", "Launch new creatives", "Finds new buyers"]}}),
      step(1), step(2)),

    S("Increase budget", """Our festive sale is profitable. Click the budget, and raise it by twenty percent, from fifteen hundred to eighteen hundred rupees. Save.""",
      page(M, "go('home')"), click("#bud-0", js="editBudget(0)"), zoom("#pop-budget", 60, 1.8),
      typ("#pop-inp", "₹1,800.00"), unzoom(), click("#pop-save"), mark("#bud-0")),

    S("Automated rules", """You can let Meta watch your ads with automated rules. Click Rules. Name it Stop expensive ad sets.
      Apply to all active ad sets. Action: turn off ad sets. Condition: cost per result greater than five hundred rupees, and impressions greater than eight thousand,
      over the last three days. Click Create. Now Meta checks every thirty minutes.""",
      unmark(), click("#rules-btn"), zoom("#m-rule .modal", 20, 1.4), typ("#rule-name", "Stop expensive ad sets"),
      click("#rule-apply"), click("#ra-adsets"), click("#rule-action"), click("#act-off"),
      typ("#rule-v1", "₹500"), typ("#rule-v2", "8000"), mark("#rule-time"), pause(1), unmark(), unzoom(), click("#rule-create")),

    S("A/B test", """To learn what works, run A B tests. Click A B test, choose Creative, and test one thing only, for example video versus image,
      or two different hooks. Pick cost per result as the key metric, run it for seven days, then keep the winner.""",
      click("#ab-btn"), zoom("#m-ab .modal", 20, 1.4), click("#ab-creative"), mark("#m-ab .help"), pause(1.5), unmark(), unzoom(), click("#ab-create")),

    S("Weekly routine", """Here is a simple routine. Every day, only check that ads are running and spending. Twice a week, turn off losers and scale winners by twenty percent.
      Every week, add two or three new creatives. Every month, review your break-even and test a new offer.""",
      slide({"type": "table", "title": "Your optimisation routine", "show": 0, "head": ["When", "What to do"], "rows": [
          ["Daily (5 min)", "Ads delivering? Spending? Any rejected ads? Don't edit."],
          ["Twice a week", "Turn off ads/ad sets above 2–3× target CPA. Scale winners +20%."],
          ["Weekly", "Launch 2–3 new creatives. Check frequency & breakdowns."],
          ["Monthly", "Recheck break-even ROAS. Test a new offer or landing page."]]}),
      step(1), step(2), step(3), step(4)),

    S("Summary", """That completes Meta Ads. Know your break-even, wait for enough data, find the problem in the funnel,
      kill losers, scale winners slowly, and keep adding fresh creatives. In part five, we start with Google Ads.""",
      slide({"type": "list", "title": "Part 4 done ✅", "icons": ["✓"] * 6, "items": [
          "Break-even CPA & ROAS first", "Wait: 3–5 days or 2–3× target CPA", "Custom 'Sales funnel' columns",
          "CTR → creative · Carts → website · Checkout → offer", "Scale +20% every 2–3 days", "Fresh creatives weekly, rules & A/B tests"],
          "foot": "Next: Part 5 · Google Ads setup & Search campaign"})),
]
