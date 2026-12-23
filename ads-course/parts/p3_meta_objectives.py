from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "03_Meta_Ads_All_Campaign_Objectives"
M = "meta.html"
HOME = "S.empty=true;go('home');renderTable()"


def start(obj):
    return [page(M, HOME), click("#create-btn"), click(f"#obj-{obj}"), click("#create-continue")]


SCENES = [
    S("Part 3 · All objectives", """Welcome to part three. In part two we built a Sales campaign. Now we'll set up the other five objectives:
      Awareness, Traffic, Engagement, Leads and App promotion. The steps are the same, so we'll focus only on what is different.""",
      slide({"type": "title", "kicker": "Meta Ads course · Part 3", "title": "All 6 Campaign Objectives",
             "sub": "Awareness · Traffic · Engagement (WhatsApp) · Leads (Instant forms) · App promotion · Sales",
             "foot": "Practice replica of Meta's screens for learning"})),

    S("Which objective?", """First, how to choose. Ask: what is the one action I want people to take?
      Here's a simple guide. Choose the objective that matches your real business goal, not the cheapest result.""",
      slide({"type": "table", "title": "Which objective should I use?", "show": 0,
             "head": ["Objective", "Use it when you want…", "Judge it by"], "rows": [
                 ["📣 Awareness", "Many local people to see & remember you", "Reach, CPM, frequency"],
                 ["🖱 Traffic", "Visits to a website, blog or Instagram profile", "Cost per landing page view"],
                 ["💬 Engagement", "WhatsApp / Messenger chats, video views", "Cost per conversation"],
                 ["🔽 Leads", "Phone numbers & enquiries (services, B2B)", "Cost per lead, lead quality"],
                 ["📲 App promotion", "App installs or in-app actions", "Cost per install / event"],
                 ["🛍 Sales", "Online purchases (with pixel)", "Cost per purchase, ROAS"]]}),
      step(1), step(2), step(3), step(4), step(5), step(6)),

    # ---------- Awareness
    S("Awareness", """Let's start with Awareness. Click Create, choose Awareness, and Continue.
      Awareness is good for a new shop or a local business that wants many people nearby to know its name.""",
      *start("awareness")),

    S("Awareness · Goal", """Go to the ad set. The performance goal options are: maximise reach, which shows your ad to the most different people.
      Impressions, which shows it as many times as possible. Ad recall lift, people likely to remember the ad. And ThruPlay, for video views.""",
      click("#tr-adset"), zoom("#as-aware", 30, 1.6), click("#as-goal-aw"), pause(3), click("#as-goal-aw .opt-i")),

    S("Awareness · Frequency cap", """With reach, you can set a frequency cap. For example, two times every seven days.
      Frequency means how many times one person sees your ad. Too high and people get bored, and even annoyed.""",
      typ("#as-freq-n", "2"), typ("#as-freq-d", "7"), mark("#as-aware .help")),

    S("Awareness · Results", """Awareness ads are cheap per thousand people, but they don't directly bring sales.
      Use them with a small budget, and later retarget people who watched your videos.""",
      unmark(), unzoom(), mark("#r-est")),

    # ---------- Traffic
    S("Traffic", """Next, Traffic. Use it when you want visits, for example to a blog, a new website, or your Instagram profile.
      Create, choose Traffic, and Continue.""",
      *start("traffic")),

    S("Traffic · Location & goal", """At the ad set, choose where to send people: website, app, messaging, Instagram profile or calls.
      For the performance goal, choose landing page views, not link clicks. Link clicks include people who click by mistake.
      Landing page views count only people who wait for your page to load.""",
      click("#tr-adset"), zoom("#as-conv", 30, 1.5), click("#cl-igp"), click("#cl-web-t"), click("#as-goal"), pause(2), click("#goal-lpv"), unzoom()),

    S("Traffic · Warning", """One warning: Traffic brings clickers, not buyers. If you want sales, use the Sales objective, even with a small budget.""",
      slide({"type": "compare", "title": "Traffic vs Sales objective", "show": 0,
             "left": {"h": "🖱 Traffic", "items": ["Finds people who click", "Cheap clicks (₹2–₹8)", "Many leave without buying", "Good for: blog, profile visits, warming up"]},
             "right": {"h": "🛍 Sales", "items": ["Finds people who buy", "Costlier clicks (₹10–₹30)", "Much higher purchase rate", "Good for: online orders, ROAS"]}}),
      step(1), step(2)),

    # ---------- Engagement / WhatsApp
    S("Engagement · WhatsApp", """Now Engagement. For many Indian businesses this is the best one: click-to-WhatsApp ads.
      People tap the ad and a WhatsApp chat opens with your business. Create, choose Engagement, Continue.""",
      *start("engagement")),

    S("Engagement · Message destination", """At the ad set, choose Message destinations as the conversion location, and tick WhatsApp.
      Your WhatsApp Business number must be connected to your Facebook Page. Performance goal: maximise number of conversations.""",
      click("#tr-adset"), zoom("#as-conv", 30, 1.5), click("#cl-msg-e"), click("#md-wa"), mark("#as-goal"), pause(1), unmark(), unzoom()),

    S("Engagement · Other options", """Other engagement options include On your ad, for video views or post engagement, and Calls.
      Video views are cheap. Later you can show a sales ad to people who watched most of your video.""",
      mark("#cl-onad"), pause(1.5)),

    S("Engagement · Greeting", """At the ad level, set the greeting message and quick question buttons people see in WhatsApp.
      The call to action is Send WhatsApp message. Reply fast, ideally within five minutes, or the customer goes cold.""",
      unmark(), click("#tr-ad"), scroll("#ad-col", "#ad-wa", 20), zoom("#ad-wa", 30, 1.7),
      typ("#wa-greet", "Hi! 🌸 Welcome to Bloom Kurtis. Want to see our festive collection?"), unzoom(),
      scroll("#ad-col", "#ad-creative", 20), mark("#ad-cta")),

    # ---------- Leads
    S("Leads", """Next, Leads. Use this for services, like coaching, real estate, clinics, or B2B. Bloom Kurtis wants bulk orders from boutiques.
      Create, choose Leads, Continue.""",
      *start("leads")),

    S("Leads · Instant forms", """At the ad set, conversion location is Instant forms. The form opens inside Facebook or Instagram,
      already filled with the person's name, phone and email. That's why it gets many leads cheaply.""",
      click("#tr-adset"), zoom("#as-conv", 30, 1.5), click("#cl-forms"), mark("#cl-forms")),

    S("Leads · Goal", """Performance goal: maximise number of leads is the default. Once you have enough leads and you send back which ones bought,
      using a CRM, switch to conversion leads. Meta then finds people who actually become customers.""",
      unmark(), click("#as-goal"), pause(2.5), click("#goal-convlead"), unzoom()),

    S("Leads · Create form", """Go to the ad level and click Create form. Give it a name. Now an important choice: form type.
      More volume gives more leads but some low quality. Higher intent adds a review step, so fewer but more serious leads. Choose Higher intent.""",
      click("#tr-ad"), scroll("#ad-col", "#ad-form", 20), click("#lf-create"), typ("#lf-name", "Bulk order enquiry"),
      zoom("#m-form .modal", 20, 1.3), click("#ft-intent")),

    S("Leads · Questions", """Keep questions few. Name, phone and email are prefilled. Add one custom question to filter people,
      like how many pieces they need. Add your privacy policy link, which is required, and a thank-you message. Then publish the form.""",
      click("#lf-q4", js="S.lfq=true;refresh()"), typ("#lf-privacy", "https://bloomkurtis.in/privacy"), unzoom(), click("#lf-publish"),
      mark("#ad-form")),

    S("Leads · Follow up", """Leads appear in Meta's Leads Center, or you can connect them to your CRM or Google Sheets.
      The secret of lead ads is speed. Call within five to fifteen minutes. A lead called after a day often doesn't even remember filling the form.""",
      slide({"type": "list", "title": "Make lead ads work", "show": 0, "items": [
          ["Use Higher intent form", "Fewer junk leads"], ["Add 1 qualifying question", "e.g. budget, quantity, city"],
          ["Call within 15 minutes", "Speed beats everything"], ["Track lead → sale", "Judge by cost per customer, not cost per lead"]]}),
      step(1), step(2), step(3), step(4)),

    # ---------- App
    S("App promotion", """Finally, App promotion, if you have a mobile app. Create, choose App promotion, Continue.""",
      *start("app")),

    S("App · Store & app", """At the ad set, choose the app store, Google Play or Apple App Store, then search and pick your app.
      Your app must have the Meta SDK or a partner like AppsFlyer installed, so installs can be tracked.""",
      click("#tr-adset"), zoom("#as-conv", 30, 1.5), click("#as-store"), click("#store-gp"), click("#as-app"), click("#app-bloom")),

    S("App · Goal", """Performance goal: app installs gets the most installs. App events finds people who will buy or sign up inside the app.
      Start with installs, then move to app events when you have enough data.""",
      click("#as-goal"), pause(3), click("#as-goal .menu [data-show='obj=app'] .opt-i"), unzoom()),

    S("Summary", """Now you know all six objectives. Remember: choose the objective that matches the real business result you want.
      In part four we'll learn how to read the results and optimise your campaigns.""",
      slide({"type": "table", "title": "Part 3 cheat sheet ✅", "head": ["Objective", "Ad set setting", "Best performance goal"], "rows": [
          ["Awareness", "Frequency cap 2 per 7 days", "Maximise reach"],
          ["Traffic", "Website or Instagram profile", "Landing page views"],
          ["Engagement", "Message destinations → WhatsApp", "Maximise conversations"],
          ["Leads", "Instant forms (Higher intent)", "Leads → conversion leads"],
          ["App promotion", "Store + app (SDK installed)", "Installs → app events"],
          ["Sales", "Website + Purchase event", "Number / value of conversions"]],
          "foot": "Next: Part 4 · Read results & optimise"})),
]
