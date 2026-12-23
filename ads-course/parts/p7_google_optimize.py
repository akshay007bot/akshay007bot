from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "07_Google_Ads_Optimization"
G = "google.html"

SCENES = [
    S("Part 7 · Optimise Google", """Welcome to the last part. Your Google campaigns are running. Let's learn how to read the numbers and improve them:
      search terms, negative keywords, Quality Score, ad strength, recommendations and bidding.""",
      slide({"type": "title", "kicker": "Google Ads course · Part 7", "title": "Optimise Google Ads",
             "sub": "Metrics · Search terms & negatives · Quality Score · Ad strength · Recommendations · Bidding",
             "foot": "Practice replica of Google Ads screens for learning"})),

    S("Key metrics", """The key numbers in Google are similar to Meta. C T R shows if your ad matches the search. Conversion rate shows if your website convinces people.
      Cost per conversion is your main number. Conversion value per cost is the same as ROAS. And search impression share tells you how often you showed, out of all possible times.""",
      slide({"type": "formula", "title": "Google Ads numbers to watch", "show": 0, "items": [
          {"name": "CTR", "f": "Clicks ÷ Impressions", "p": "Search: aim 5%+ (brand 20%+)."},
          {"name": "Conversion rate", "f": "Conversions ÷ Clicks", "p": "Website quality. Shops: 2–4% is decent."},
          {"name": "Cost / conv.", "f": "Cost ÷ Conversions", "p": "Compare with your max CPA (break-even)."},
          {"name": "Conv. value / cost", "f": "Revenue ÷ Cost", "p": "Google's name for ROAS."},
          {"name": "Search impression share", "f": "Your impressions ÷ possible", "p": "Low because of budget or rank? Shows room to grow."},
          {"name": "Quality Score", "f": "1–10 per keyword", "p": "7+ is good. Higher = cheaper clicks."}]}),
      *[step(i) for i in range(1, 7)]),

    S("Campaigns table", """Open Campaigns. The brand campaign has a twenty-seven percent C T R and costs only fifty-two rupees per conversion. Generic search is at three hundred thirty-four,
      and P Max at three hundred eight, both below our break-even of five hundred. The YouTube campaign was paused, because each sale cost over eleven hundred.""",
      page(G, "go('gm');gp('camps')"), zoom("#gc-table", 10, 1.2), mark("#gc-1"), pause(1.5), unmark(), mark("#gc-0", "#gc-2"),
      pause(1.5), unmark(), mark("#gc-3"), pause(1), unmark(), unzoom()),

    S("Segment by device", """Use Segment to break down the data. Choose Device. Mobile brings most conversions. Computers convert cheaper here.
      You can set bid adjustments by device in settings, but with Smart bidding Google already adjusts automatically.""",
      click("#seg-dd"), click("#seg-device"), zoom("#gc-table", 10, 1.25), pause(2), unzoom()),

    S("Search terms", """The most important report: Search terms. It shows what people actually typed before clicking your ad. Look at these.
      Kurti stitching near me, free kurti design images, kurti jobs in Bangalore. They spent money but never bought.""",
      click("#gs-st"), zoom("#st-table", 10, 1.25), mark("#st-2", "#st-3", "#st-4")),

    S("Add negatives", """Select them, and click Add as negative keyword. Use single words like stitching, free and jobs, so every search containing them is blocked.
      Add them to a negative keyword list, so they apply to all your campaigns.""",
      unmark(), click("#stc-2"), click("#stc-3"), click("#stc-4"), unzoom(), click("#st-neg"), zoom("#m-neg .modal", 30, 1.5),
      click("#neg-list"), typ("#neg-box", "stitching\nfree\njobs\nimages"), unzoom(), click("#neg-save")),

    S("Negative keywords", """Now they show as Excluded. Check search terms twice a week in the first month, then weekly. This alone can save twenty to thirty percent of your budget.""",
      mark("#st-2", "#st-3", "#st-4"), pause(1.5), unmark(), click("#gs-neg"), mark("#neg-table")),

    S("Good search terms", """The report also shows winners. Kurtis for women online got six conversions. If a good search term isn't a keyword yet, add it as a keyword, in phrase or exact match.""",
      unmark(), click("#gs-st"), mark("#st-0"), pause(2)),

    S("Quality Score", """Next, Quality Score. Open Search keywords. Most keywords are seven or eight, which is good. Anarkali kurti is only three out of ten.
      The breakdown shows ad relevance and landing page experience are below average. Our ad talks about cotton kurtis, and the page has no anarkalis.""",
      unmark(), click("#gs-kw"), zoom("#kw-table", 10, 1.25), mark("#kw-4"), pause(1), unmark(), unzoom(), click("#qs-low", js="show('qs-pop')"), mark("#qs-pop")),

    S("Fix Quality Score", """How to fix a low Quality Score. Put the keyword in its own ad group. Write an ad with that word in the headline. And send it to a page that shows exactly that product.
      If you don't sell it, pause the keyword.""",
      slide({"type": "table", "title": "Fix a low Quality Score", "show": 0, "head": ["Part", "If below average", "Fix"], "rows": [
          ["Expected CTR", "People rarely click your ad", "Stronger offer in headline, add assets"],
          ["Ad relevance", "Ad doesn't match the search", "Keyword in headline, tighter ad groups"],
          ["Landing page", "Page doesn't match / slow", "Send to the exact product page, speed up"]]}),
      step(1), step(2), step(3)),

    S("Ad strength", """Now check Ads. One ad has Poor ad strength, with fewer headlines. Edit it: add more unique headlines and descriptions, like we did in part five.
      Better ad strength usually means more impressions and clicks.""",
      page(G, "go('gm');gp('ads')"), mark("#ad-r0"), pause(1), unmark(), mark("#ad-str-poor")),

    S("Recommendations", """Open Recommendations. The optimisation score is seventy-four percent. It's a useful checklist, but not every suggestion is good for you.
      Adding sitelinks is good, so Apply.""",
      unmark(), click("#gs-recs"), mark("#opt-score"), pause(1), unmark(), click("#rec-sl-apply"), mark("#opt-score")),

    S("Careful with recommendations", """Be careful with others. Add broad match keywords and raise your budget mainly help you spend more. Dismiss them unless your results are very profitable.
      And keep auto-apply recommendations turned off, so Google doesn't change your account without asking.""",
      unmark(), mark("#rec-broad"), pause(1), unmark(), click("#rec-broad-dismiss"), mark("#rec-bud"), pause(1), unmark(), mark("#rec-auto")),

    S("Target CPA", """After about thirty conversions in a month, add a target to your bidding. Open campaign settings, tick Set a target cost per action,
      and enter a value close to your current cost per conversion, here three hundred thirty rupees. Setting it too low will stop your ads.""",
      unmark(), click("#gs-set"), zoom("#set-bid", 30, 1.5), click("#set-tcpa-cb"), typ("#set-tcpa", "₹330"), mark("#set-bid .info"), pause(1), unmark(), click("#set-save"), unzoom()),

    S("Schedule & locations", """You can also use an ad schedule, for example no ads late at night when sales are low, and adjust bids for locations or devices.
      Change these slowly, one at a time, and wait one to two weeks to see the effect.""",
      mark("#set-sched", "#set-loc"), pause(2)),

    S("Weekly routine", """Here's your Google Ads routine. Twice a week: search terms and negatives. Weekly: pause keywords with high cost and no conversions, check ad strength and recommendations.
      Monthly: review bidding targets, budgets and landing pages.""",
      unmark(),
      slide({"type": "table", "title": "Your Google Ads routine", "show": 0, "head": ["When", "What to do"], "rows": [
          ["Twice a week", "Search terms → add negatives, add good terms as keywords"],
          ["Weekly", "Pause keywords spending 2–3× target CPA with 0 conversions"],
          ["Weekly", "Ad strength, Quality Score, recommendations (apply only useful ones)"],
          ["Monthly", "Target CPA/ROAS, budgets, device & location data, landing pages"],
          ["Always", "Change one thing at a time; wait 1–2 weeks"]]}),
      *[step(i) for i in range(1, 6)]),

    S("Course summary", """Congratulations, you've finished the course! Remember the basics. Track conversions correctly. Know your break-even. Use Google for people who are searching,
      and Meta to create demand. Start small, wait for data, cut what doesn't work, and slowly scale what does. All the best with your campaigns!""",
      slide({"type": "compare", "title": "Course complete 🎉", "show": 0,
             "left": {"h": "Meta Ads", "items": ["Pixel + Conversions API", "Sales campaign, broad + Advantage+", "Fresh creatives every week", "Scale +20% every 2–3 days"]},
             "right": {"h": "Google Ads", "items": ["Conversion tag + enhanced conversions", "Search + brand, then PMax", "Search terms & negatives weekly", "Target CPA after 30+ conversions"]}}),
      step(1), step(2)),
]
