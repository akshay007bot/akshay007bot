from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "05_Google_Ads_Setup_and_Search_Campaign"
G = "google.html"

HL = ["Kurtis for Women", "Flat 40% Off Festive Kurtis", "Free Shipping Across India", "Cash on Delivery Available",
      "500+ New Designs", "Cotton & Rayon Kurtis", "Easy 7-Day Returns", "Shop Bloom Kurtis",
      "Kurtis from ₹599", "Sale Ends 17 Dec", "Top Rated by 10K Women", "Sizes XS to 5XL"]

SCENES = [
    S("Part 5 · Google Ads", """Welcome to part five. Now we start Google Ads. We'll create the account, set up conversion tracking,
      and build a complete Search campaign with keywords, ads and assets.""",
      slide({"type": "title", "kicker": "Google Ads course · Part 5", "title": "Google Ads: Setup & Search Campaign",
             "sub": "Account · Billing · Conversion tracking · Keywords & match types · Responsive search ads · Assets",
             "foot": "Practice replica of Google Ads screens for learning"})),

    S("Google vs Meta", """How is Google different from Meta? On Meta, you show ads to people who are scrolling. They are not searching for you.
      On Google Search, people are actively looking. Someone types buy kurtis online. They already want to buy. That's called intent.""",
      slide({"type": "compare", "title": "Google Ads vs Meta Ads", "show": 0,
             "left": {"h": "🔍 Google (intent)", "items": ["People search for what they want", "You target keywords", "Search, Shopping, YouTube, Maps, Gmail", "Great for ready-to-buy customers"]},
             "right": {"h": "📱 Meta (discovery)", "items": ["People scroll their feed", "You target people & interests", "Facebook, Instagram, WhatsApp", "Great to create new demand"]}}),
      step(1), step(2)),

    S("Where ads show", """Google Ads can show on many places. Search results. Shopping with product photos and prices. YouTube. Display banners on millions of websites.
      Gmail and Discover. And Maps for local shops.""",
      slide({"type": "cards", "title": "Where Google ads appear", "cols": 3, "show": 0, "items": [
          {"icon": "🔍", "h": "Search", "p": "Text ads above & below results"}, {"icon": "🛒", "h": "Shopping", "p": "Photo, price, shop name"},
          {"icon": "▶️", "h": "YouTube", "p": "Video ads, Shorts, in-feed"}, {"icon": "🖼", "h": "Display", "p": "Banners on 3M+ sites & apps"},
          {"icon": "✉️", "h": "Gmail & Discover", "p": "Image ads in feeds and inbox"}, {"icon": "📍", "h": "Maps", "p": "Local store visits & calls"}]}),
      step(2), step(4), step(6)),

    S("Ad Rank", """How does Google decide which ad shows first? It's called Ad Rank. It depends on your bid, and on your Quality Score.
      Quality Score has three parts: expected click-through rate, ad relevance, and landing page experience. A high quality ad can rank above a bigger bid, and pay less.""",
      slide({"type": "flow", "title": "Ad Rank: who gets the top spot?", "show": 0, "items": [
          {"icon": "💰", "h": "Your bid", "p": "Max you'll pay per click"},
          {"icon": "⭐", "h": "Quality Score 1–10", "p": "Expected CTR + ad relevance + landing page"},
          {"icon": "🔗", "h": "Assets", "p": "Sitelinks, callouts, images make ads stronger"},
          {"icon": "🏆", "h": "Ad Rank", "p": "Higher rank = higher position, lower CPC"}],
          "note": "You usually pay less than your max bid: just enough to beat the ad below you."}),
      step(1), step(2), step(3), step(4), step(5)),

    S("Create account", """Go to ads dot google dot com and sign in with your Google account. Enter your business name and website, and click Next.""",
      page(G, "go('gstart')"), zoom("#gs1", 40, 1.6), typ("#g-biz", "Bloom Kurtis"), typ("#g-web", "bloomkurtis.in"), unzoom(), click("#g-next1")),

    S("Skip guided setup", """Google offers to create a campaign right now with fewer options. We want full control,
      so click Skip campaign creation. We'll build it properly later.""",
      mark("#gs2 .tiles"), pause(1.5), unmark(), click("#g-skip")),

    S("Business info", """Confirm your country, time zone and currency. Choose India Standard Time and Indian Rupee.
      Like on Meta, these can't be changed later. Click Submit.""",
      zoom("#gs3", 40, 1.5), click("#g-tz"), click("#g-tz-ist"), click("#g-cur"), click("#g-cur-inr"), unzoom(), click("#g-submit")),

    S("Billing", """Now billing. Automatic payments charge you after ads run. Manual payments means prepay: you add money first, using UPI, net banking or card.
      Manual is safer for beginners. Add, for example, two thousand rupees. Again, 18 percent GST is added.""",
      zoom("#gs4", 30, 1.4), click("#g-pay-auto"), click("#g-pay-man"), click("#g-upi"), typ("#g-amt", "₹2,000"), mark("#gs4 .info"), pause(1), unmark(), unzoom(), click("#g-bill")),

    S("Conversion tracking", """Before any campaign, set up conversion tracking. Otherwise Google doesn't know which clicks became sales.
      Click Goals on the left, then Create conversion action.""",
      click("#s-gm #nav-goals"), mark("#s-gconv .gcard"), pause(1), unmark(), click("#cv-new")),

    S("Conversion · Website", """Choose Website. You could also import conversions from Google Analytics 4 if you already use it.
      Enter your domain and click Scan.""",
      mark("#cv-ga4"), pause(1), unmark(), click("#cv-web"), typ("#cv-domain", "bloomkurtis.in"), click("#cv-scan")),

    S("Conversion · Purchase", """Create the conversion action manually. Goal: Purchase. Name: Purchase website. For value,
      choose Use different values, so every order sends its real amount. That lets you measure ROAS. For count, choose Every, because every order matters.""",
      scroll("#s-gconv .gbody", "#cv-manual", 20), zoom("#cv-manual", 30, 1.4), click("#cv-cat"), click("#cat-purchase"),
      typ("#cv-name", "Purchase – website"), click("#cv-val-dyn"), click("#cv-every"), unzoom(), click("#cv-done")),

    S("Google tag", """Now install the Google tag. If your website is on Shopify, WordPress or Wix, use the platform option.
      Otherwise use Google Tag Manager, or install it yourself. Put the Google tag on every page, and the event snippet only on the order confirmation page, with the order value.""",
      zoom("#cv3", 30, 1.3), click("#tag-platform"), click("#tag-self"), mark("#tag-code")),

    S("Enhanced conversions", """Also turn on enhanced conversions. It securely sends the customer's email or phone in a hashed form, so Google can match more sales.
      Click Done. Now Purchase is the primary conversion, which means Google's bidding will optimise for it.""",
      unmark(), mark("#cv3 .info"), pause(1.5), unmark(), unzoom(), click("#cv-finish"), mark("#cv-row")),

    S("Keyword match types", """Now, keywords. Each keyword has a match type. Broad match shows your ad for related searches, the widest.
      Phrase match, in quotes, shows when the search includes your meaning. Exact match, in square brackets, shows only for the same meaning.
      And negative keywords block searches you don't want, like free or jobs.""",
      slide({"type": "table", "title": "Keyword match types", "show": 0, "head": ["Match type", "You write", "Can show for", "Won't show for"], "rows": [
          ["Broad", "kurti for women", "ethnic wear for ladies, kurta sets", "(very wide)"],
          ["Phrase", "\"kurti for women\"", "buy cotton kurti for women online", "kurti for men"],
          ["Exact", "[kurti for women]", "kurtis for women, women kurti", "cotton kurti for women"],
          ["Negative", "−free, −jobs, −stitching", "Blocks searches containing these", ""]]}),
      step(1), step(2), step(3), step(4)),

    S("New campaign", """Let's create the campaign. Click Create, then Campaign. First, choose your objective. Our goal is online sales, so choose Sales.
      Google shows the conversion goal it will use: Purchases.""",
      page(G, "go('gm');gp('ov');S.empty=true;refresh()"), click("#ov-new"), click("#go-sales"), mark("#wz-goals")),

    S("Campaign type", """Now the campaign type: Search, Performance Max, Demand Gen, Display, Shopping, Video and App. We'll see all of them in the next part.
      Choose Search. Enter your website, and name the campaign.""",
      unmark(), scroll("#wz1-scroll", "#wz-type", 20), click("#gt-search"), scroll("#wz1-scroll", "#wz-reach", 20),
      typ("#gw-url", "https://bloomkurtis.in"), typ("#gw-name", "Search – Kurtis – Generic"), click("#gw-cont")),

    S("Bidding", """Step one, bidding. What do you want to focus on? Conversions. This is the Maximise conversions strategy.
      For a new campaign, don't set a target yet. After about thirty conversions a month, you can add a target cost per action.""",
      zoom("#bid-card", 30, 1.5), click("#bid-focus"), pause(2.5), click("#bid-focus .opt-i"), mark("#bid-info"), pause(1), unmark(), unzoom(), click("#wz-next")),

    S("Networks", """Campaign settings. Networks: untick the Display Network. In a Search campaign, display clicks are cheap but rarely buy.
      Many experts also untick search partners at the start, to keep the traffic clean.""",
      zoom("#set-net", 30, 1.5), click("#net-disp"), click("#net-sp"), unzoom()),

    S("Locations", """Locations: if you deliver all over India, keep India. To target only some cities, choose Enter another location and add them.
      Open Location options and keep Presence. That means people actually in your location, not just people interested in it.""",
      scroll("#wz-main", "#set-loc2", 20), click("#loc-other"), typ("#loc-inp", "Bengaluru"),
      js("$('#loc-chips').innerHTML='<span class=chip>Bengaluru, Karnataka, India</span>';fill('#loc-inp','')"),
      click("#loc-in"), click("#loc-opt-l"), mark("#lo-presence")),

    S("Languages & audiences", """Languages: add the languages your customers use, like English and Hindi. Audience segments can be added in Observation mode,
      which only collects data and doesn't limit who sees the ad. Keep broad match off for now.""",
      unmark(), scroll("#wz-main", "#set-lang", 20), mark("#set-lang"), pause(1), unmark(), mark("#set-aud"), pause(1), unmark(), mark("#set-broad"),
      pause(1), unmark(), click("#wz-next")),

    S("Ad group & keywords", """Keywords and ads. Name the ad group by theme. One ad group should have closely related keywords, so the ad matches the search.
      You can enter your website and products to get keyword ideas from Google.""",
      typ("#ag-name", "Kurtis for women"), typ("#kw-prod", "kurtis for women, cotton kurti"), click("#kw-gen"), mark("#kw-card [data-show=kwgen]")),

    S("Keywords", """Now add keywords, one per line, with match types. Use phrase and exact for your most important searches.
      Start with ten to twenty tightly related keywords per ad group.""",
      unmark(), zoom("#kw-card", 20, 1.4),
      typ("#kw-box", '"kurtis for women"\n[buy kurtis online]\n"cotton kurti"\n"designer kurtis"\n"kurti online shopping"'),
      mark("#kw-match"), pause(1), unmark(), unzoom()),

    S("Responsive search ad", """Now the ad. This is a responsive search ad. Enter the final URL, the exact page. Add a display path, which makes the link look relevant.
      Then headlines, each up to thirty characters.""",
      scroll("#wz-main", "#ad-card", 20), typ("#ad-furl", "https://bloomkurtis.in/kurtis/festive"), typ("#ad-p1", "kurtis"), typ("#ad-p2", "festive"),
      zoom("#ad-card", 30, 1.3), typ("#h1", HL[0]), typ("#h2", HL[1]), typ("#h3", HL[2]), unzoom()),

    S("Headlines", """Google mixes your headlines and shows the best combinations. Give it at least ten to fifteen, all different: your keyword, the offer, free shipping, COD, returns, price, and trust.
      Watch the ad strength on the right improve.""",
      click("#h-more"), js(f"fillHeadlines({HL!r})"), mark("#ad-strength")),

    S("Descriptions", """Add descriptions, up to ninety characters each. Explain the offer and give a reason to click now.""",
      unmark(), scroll("#wz-main", "#d1", 120),
      typ("#d1", "Festive sale: flat 40% off on 500+ kurtis. Free shipping & cash on delivery."),
      typ("#d2", "New cotton, rayon & silk kurtis. Easy 7-day returns. Order today!"), mark("#pv-search .sad")),

    S("Assets", """Next, assets. Sitelinks add extra links under your ad, like Festive sale, Cotton kurtis and Kurta sets. Callouts add short benefits like Free shipping.
      Assets make the ad bigger and usually increase clicks. Now ad strength is Excellent.""",
      unmark(), scroll("#wz-main", "#asset-card", 20), click("#sl-add"), click("#co-add"), mark("#ad-strength", "#pv-search .sad")),

    S("Budget", """Budget. Set your average daily budget. Let's use a custom budget of one thousand rupees. Some days Google may spend up to double,
      but in a month it never charges more than thirty point four times the daily budget.""",
      unmark(), click("#wz-next"), zoom("#bud-card", 30, 1.5), click("#bud-custom"), typ("#bud-inp", "₹1,000"), mark("#bud-card .info"), pause(1), unmark(), unzoom()),

    S("Review & publish", """Review everything, then click Publish campaign. Google reviews ads, usually within one business day.""",
      click("#wz-next"), mark("#rev-card"), pause(1), unmark(), click("#g-publish"), pause(0.5), click("#gpub-ok"), mark("#gc-0")),

    S("First weeks", """Two more tips. Make a separate brand campaign for searches of your own name. It's very cheap and protects you from competitors.
      And in the first two weeks, check the search terms report every few days. We'll do that in the optimisation part.""",
      slide({"type": "list", "title": "Smart Search setup tips", "show": 0, "items": [
          ["Separate brand campaign", "Your own name: cheap clicks, high conversion"],
          ["Tight ad groups", "One theme per ad group: kurtis, kurta sets, sarees…"],
          ["10–15 headlines, 4 descriptions", "Aim for Good or Excellent ad strength"],
          ["4+ sitelinks, callouts, images", "Bigger ads, more clicks"],
          ["Check search terms twice a week", "Add negative keywords early"]]}),
      step(1), step(2), step(3), step(4), step(5)),

    S("Summary", """Your Google Ads account and first Search campaign are ready. In part six, we'll build the other campaign types:
      Performance Max, Shopping, Display, YouTube video, Demand Gen and App.""",
      slide({"type": "list", "title": "Part 5 done ✅", "icons": ["✓"] * 6, "items": [
          "Account in INR, India time, prepaid billing", "Purchase conversion + Google tag + enhanced conversions",
          "Know broad, phrase, exact & negative", "Search campaign: Maximise conversions, no Display network",
          "Responsive search ad with Excellent strength", "Sitelinks & callouts added"],
          "foot": "Next: Part 6 · PMax, Shopping, Display, YouTube, Demand Gen, App"})),
]
