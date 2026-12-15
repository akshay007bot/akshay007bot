from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "01_Meta_Ads_Setup_and_Basics"
M = "meta.html"

SCENES = [
    S("Part 1 · Meta Ads", """Welcome! This is part one of the Meta Ads and Google Ads course.
      In this part, we will set up everything you need before your first ad: a business portfolio,
      an ad account, a payment method and the Meta Pixel. We will use a sample clothing shop called Bloom Kurtis.""",
      slide({"type": "title", "kicker": "Meta Ads course · Part 1", "title": "Meta Ads: Setup & Basics",
             "sub": "Business portfolio · Ad account · Payment · Pixel & Conversions API · How campaigns are built",
             "badge": "Practice account: Bloom Kurtis (sample shop)",
             "foot": "Practice replica of Meta's screens for learning. Real screens may look slightly different."})),

    S("What are Meta ads?", """First, what are Meta ads? They are paid ads that show on Facebook, Instagram, Messenger,
      WhatsApp, Threads and thousands of partner apps called the Audience Network.
      You pay Meta, and Meta shows your ad to the people who are most likely to take the action you want.""",
      slide({"type": "cards", "title": "Where Meta ads appear", "cols": 3, "show": 0, "items": [
          {"icon": "📘", "h": "Facebook", "p": "Feed, Reels, Stories, Marketplace, Search, Video"},
          {"icon": "📸", "h": "Instagram", "p": "Feed, Reels, Stories, Explore, Profile feed"},
          {"icon": "💬", "h": "Messenger & WhatsApp", "p": "Ads that open a chat with your business"},
          {"icon": "🧵", "h": "Threads", "p": "Ads in the Threads feed"},
          {"icon": "📱", "h": "Audience Network", "p": "Partner apps and websites outside Meta"},
          {"icon": "🎯", "h": "One ads account", "p": "You manage all of these from Ads Manager", "hl": True}]}),
      step(2), step(4), step(6)),

    S("How the auction works", """How does it work? Every time someone scrolls, Meta runs an auction in a split second.
      Your ad competes with other ads. The winner is not only the highest bid. Meta also checks how relevant
      and good your ad is for that person. So a better ad can win with less money.""",
      slide({"type": "flow", "title": "What happens behind every ad", "show": 0, "items": [
          {"icon": "🎯", "h": "You set a goal", "p": "e.g. get purchases, ₹1,000 a day"},
          {"icon": "🤖", "h": "Meta's AI picks people", "p": "who are likely to do that action"},
          {"icon": "⚖️", "h": "Auction", "p": "Bid × estimated action rate × ad quality"},
          {"icon": "📲", "h": "Ad is shown", "p": "Feed, Reels, Stories…"},
          {"icon": "📈", "h": "Pixel reports back", "p": "AI learns who buys, and improves"}],
          "note": "Good ad + good tracking = cheaper results. That's why setup matters."}),
      step(1), step(2), step(3), step(4), step(5), step(6)),

    S("What you need", """Before running ads, you need six things. A Facebook Page. An Instagram account connected to it.
      A business portfolio, which was earlier called Business Manager. An ad account. A payment method.
      And, if you have a website, the Meta Pixel. Let's set them up one by one.""",
      slide({"type": "list", "title": "Your setup checklist", "show": 0, "items": [
          ["Facebook Page", "Your business page. Ads run from a Page."],
          ["Instagram professional account", "Connect it to the Page."],
          ["Business portfolio", "Earlier called Business Manager. Holds everything."],
          ["Ad account", "Where campaigns, billing and reports live."],
          ["Payment method", "Card, UPI or net banking."],
          ["Meta Pixel + Conversions API", "Tracks what people do on your website."]]}),
      step(1), step(2), step(3), step(4), step(5), step(6)),

    S("Step 1 · Business portfolio", """Step one. Go to business dot facebook dot com and log in with your Facebook account.
      Click, Create a business portfolio.""",
      page(M, "go('bizcreate')"), click("#biz-start"), zoom("#m-biz .modal", 40)),

    S("Step 1 · Business portfolio", """Type your business name, exactly like your public brand name.
      Then your name and a business email. Meta sends a confirmation link to this email, so use one you can open.""",
      typ("#biz-name", "Bloom Kurtis"), typ("#biz-first", "Akshay"), typ("#biz-last", "Kumar"),
      typ("#biz-email", "hello@bloomkurtis.in"), unzoom(), click("#biz-submit")),

    S("Step 2 · Ad account", """Now you are in Business settings. On the left side you can see Pages, Ad accounts,
      Instagram accounts, data sets and payment methods. Click Ad accounts, then click the blue Add button,
      and choose Create a new ad account.""",
      mark(".biznav"), pause(1.2), unmark(), click("#bn-adacc"), click("#biz-add"), click("#add-new-acc")),

    S("Step 2 · Ad account", """Give the ad account a name. Now, very important: choose your time zone and currency.
      For India, select Asia Kolkata and Indian Rupee. You cannot change these later.""",
      zoom("#m-adacc .modal", 40), typ("#aa-name", "Bloom Kurtis Ads"),
      click("#aa-tz"), click("#tz-ist"), click("#aa-cur"), click("#cur-inr"), mark("#m-adacc .help")),

    S("Step 2 · Ad account", """Choose, My business portfolio, and click Create. Next, give yourself Full control,
      so you can manage campaigns and payments. Click Assign. Your ad account is ready.""",
      unmark(), click("#aa-create"), click("#pp-full"), click("#pp-assign"), unzoom(), mark("#acc-row")),

    S("Step 3 · Payment", """Step three, payment. Open Payment methods and click Add payment method.
      In India you can pay by card, UPI, or net banking. Let's choose UPI and enter the UPI ID.""",
      unmark(), click("#bn-pay"), click("#pay-add"), zoom("#m-pay .modal", 40), click("#pm-upi"),
      typ("#pay-upi", "akshay@okbank"), click("#pay-save"), unzoom()),

    S("Step 3 · Payment", """With UPI, you add money first, like a prepaid wallet. Click Add funds,
      type the amount, for example ₹2,000, and pay from your UPI app. Remember, 18 percent GST is added on ad spend in India.""",
      click("#pay-funds"), typ("#fund-amt", "2,000"), mark("#m-funds .muted"), pause(1), unmark(), click("#fund-pay"), mark("#bal")),

    S("Step 4 · Meta Pixel", """Step four is the most important: tracking. Open Events Manager.
      The pixel tells Meta when someone views a product, adds to cart or buys on your website.
      Without it, Meta cannot learn who your buyers are. Click Connect data.""",
      page(M, "go('ev')"), mark("#ev-main .card"), pause(1.5), unmark(), click("#ev-connect")),

    S("Step 4 · Meta Pixel", """Choose Web, because we want to track our website, and click Next.
      Give your dataset a name, add your website address, and click Create.""",
      zoom("#m-ev1 .modal", 40), click("#src-web"), click("#ev1-next"), unzoom(),
      typ("#ev-name", "Bloom Kurtis Pixel"), typ("#ev-url", "https://bloomkurtis.in"), click("#ev2-create")),

    S("Step 4 · Pixel + Conversions API", """Now choose how to send events. Pick Conversions API and Meta Pixel.
      The pixel works in the browser. The Conversions API sends the same events from your server,
      so you don't lose data because of ad blockers or iPhone privacy settings.""",
      zoom("#m-ev3 .modal", 30, 1.6), click("#how-capi"), mark("#how-capi")),

    S("Step 4 · Install", """Next, the setup method. If your website is on Shopify, WooCommerce, WordPress or Wix,
      choose Partner integration. It connects in a few clicks with no code.
      If you have a custom website, choose manual install and paste this code in the head section of every page.
      The Purchase event goes on the thank-you page, with the order value.""",
      unmark(), click("#setup-partner"), mark("#p-shopify"), pause(1.5), unmark(), click("#setup-manual"),
      mark("#ev-code")),

    S("Step 4 · Check events", """Click Continue. After a few hours, the overview shows the events arriving.
      Page view, view content, add to cart, initiate checkout and purchase. Each one should have a green dot.
      Also check Event match quality. Six or more is good. Higher means Meta can match more buyers to their accounts.""",
      unmark(), click("#ev3-next"), unzoom(), mark("#ev-overview .card:last-child"), pause(2), unmark(), mark("#emq")),

    S("Standard events", """Here are the main standard events and what they mean. For an online shop, Purchase is the most important.
      For a service business, it's usually Lead. Later, we will tell Meta to find people who do these actions.""",
      slide({"type": "table", "title": "Standard events you should track", "show": 0, "head": ["Event", "When it fires", "Used for"], "rows": [
          ["PageView", "Any page loads", "Retargeting website visitors"],
          ["ViewContent", "Product page viewed", "Retarget product viewers"],
          ["AddToCart", "Item added to cart", "Retarget cart abandoners"],
          ["InitiateCheckout", "Checkout started", "Mid-funnel optimisation"],
          ["Purchase (with value)", "Order completed", "Sales campaigns, ROAS"],
          ["Lead / CompleteRegistration", "Form submitted", "Lead campaigns"]]}),
      step(1), step(2), step(3), step(4), step(5), step(6)),

    S("Campaign structure", """Now let's understand how every Meta campaign is built. It has three levels.
      Level one, the Campaign. Here you choose the objective, like Sales or Leads, and optionally the budget.""",
      slide({"type": "tree", "title": "3 levels of every Meta campaign", "show": 1, "notes": [
          "<b>Campaign</b>: WHY. Your objective (and budget if Advantage+ campaign budget is on).",
          "<b>Ad set</b>: WHO, WHERE, WHEN. Audience, placements, budget, schedule, optimisation.",
          "<b>Ad</b>: WHAT people see. Image or video, text, headline, button, link."]})),

    S("Campaign structure", """Level two, the Ad set. Here you choose who sees the ad, where it shows,
      the schedule, and what result Meta should optimise for. One campaign can have many ad sets.
      Level three, the Ad. This is what people actually see. The image or video, the text, and the button.""",
      step(2), pause(1.5), step(3)),

    S("Ads Manager tour", """This is Ads Manager, where you will spend most of your time. At the top are three tabs:
      Campaigns, Ad sets and Ads, the same three levels. The green Create button makes a new campaign.""",
      page(M, "go('home')"), mark("#tab-camp", "#tab-adset", "#tab-ad"), pause(2), unmark(), mark("#create-btn")),

    S("Ads Manager tour", """Each row is a campaign. You can turn it on or off with this switch.
      The columns show delivery, budget, results, reach, cost per result and amount spent.
      You can change the columns here, and break the data down by age, placement and more. We'll use these in the optimisation part.""",
      unmark(), mark("#sw-camp-0"), pause(1.2), unmark(), zoom("#am-head", 20, 1.5), pause(1.5), unzoom(),
      mark("#cols-dd", "#bd-dd")),

    S("Summary", """Great work! Your setup is done. Business portfolio, ad account, payment, pixel and conversions API.
      In part two, we will create a complete Sales campaign, step by step, from start to publish.""",
      slide({"type": "list", "title": "Part 1 done ✅", "icons": ["✓"] * 6, "items": [
          "Business portfolio created", "Ad account in INR, Asia/Kolkata", "UPI payment + prepaid funds",
          "Pixel + Conversions API connected", "Know the 6 standard events",
          "Understand Campaign → Ad set → Ad"], "foot": "Next: Part 2 · Create a Sales campaign step by step"})),
]
