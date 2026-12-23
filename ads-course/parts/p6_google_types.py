from dsl import S, page, js, click, typ, zoom, unzoom, mark, unmark, scroll, pause, slide, step, hover

FILENAME = "06_Google_Ads_All_Campaign_Types"
G = "google.html"


def start(goal, ct, name, url="https://bloomkurtis.in"):
    acts = [page(G, "go('gm');gp('ov');S.empty=true;refresh()"), click("#ov-new"), click(f"#go-{goal}"),
            scroll("#wz1-scroll", "#wz-type", 20), click(f"#gt-{ct}"), scroll("#wz1-scroll", "#wz-reach", 20)]
    if ct == "shopping":
        acts += [click("#gw-mc"), click("#mc-bloom")]
    elif ct == "app":
        acts += [typ("#gw-app", "Bloom Kurtis – Shop Ethnic Wear")]
    else:
        acts += [typ("#gw-url", url)]
    acts += [typ("#gw-name", name), click("#gw-cont")]
    return acts


SCENES = [
    S("Part 6 · Campaign types", """Welcome to part six. Google has seven campaign types. We built Search in part five.
      Now let's set up Performance Max, Shopping, Display, Video for YouTube, Demand Gen and App, and see when to use each one.""",
      slide({"type": "title", "kicker": "Google Ads course · Part 6", "title": "All Google Campaign Types",
             "sub": "Performance Max · Shopping · Display · YouTube Video · Demand Gen · App",
             "foot": "Practice replica of Google Ads screens for learning"})),

    S("Which type?", """Here's when to use each type. Search for people looking for you right now. Performance Max to sell across all of Google with one campaign.
      Shopping for product ads with photos and prices. Display for cheap reach and remarketing. Video for YouTube. Demand Gen for YouTube, Gmail and Discover feeds. And App for installs.""",
      slide({"type": "table", "title": "Which Google campaign type?", "show": 0, "head": ["Type", "Best for", "Needs"], "rows": [
          ["🔍 Search", "High-intent searches", "Keywords, text ads"],
          ["⚡ Performance Max", "Sales/leads across all Google", "Conversion tracking, images, videos, feed"],
          ["🛒 Shopping", "E-commerce product ads", "Merchant Center product feed"],
          ["🖼 Display", "Remarketing, cheap reach", "Images, audiences"],
          ["▶️ Video", "YouTube views & awareness", "A YouTube video"],
          ["✳️ Demand Gen", "Create demand in feeds", "Images/videos, lookalikes"],
          ["📲 App", "App installs & actions", "Play Store / App Store app"]]}),
      *[step(i) for i in range(1, 8)]),

    # ---------- PMax
    S("Performance Max", """Performance Max, or P Max. One campaign shows your ads on Search, Shopping, YouTube, Display, Gmail, Discover and Maps.
      Google's AI decides where. Create a campaign, choose Sales, then Performance Max.""",
      *start("sales", "pmax", "PMax – All products")),

    S("PMax · Bidding", """For bidding, P Max works best with conversion value, if you send order values. Then you can later add a target ROAS. Choose Conversion value.""",
      zoom("#bid-card", 30, 1.5), click("#bid-focus"), pause(1.5), click("#bf-value"), unzoom(), click("#wz-next")),

    S("PMax · URL expansion", """In settings, notice Final URL expansion. When it's on, Google can send people to any page of your site.
      If some pages shouldn't get ads, like a careers page, turn it off or exclude those pages.""",
      scroll("#wz-main", "#set-fue", 20), mark("#set-fue"), pause(1.5), unmark(), click("#wz-next")),

    S("PMax · Asset group", """Now the asset group. This is where you give Google all your creative material. Add the final URL and images: square, landscape and portrait.""",
      typ("#pm-url", "https://bloomkurtis.in/festive-sale"), click("#pm-addimg"), mark("#pm-media")),

    S("PMax · Videos", """Add your logo, and if possible, your own videos. If you don't add a video, Google may create one automatically from your images, and it's usually not very good.""",
      unmark(), mark("#pm-vid"), pause(2)),

    S("PMax · Text", """Then the text: short headlines, long headlines, descriptions and your business name. Fill as many as possible. Watch the ad strength on the right.""",
      unmark(), scroll("#wz-main", "#pm-text", 20), zoom("#pm-text", 30, 1.3),
      typ("#pm-h1", "Festive Kurtis – 40% Off"), typ("#pm-h2", "Free Shipping + COD"), typ("#pm-h3", "500+ New Designs"),
      typ("#pm-lh", "Shop festive kurtis & kurta sets at flat 40% off. Free shipping across India."),
      typ("#pm-d1", "New cotton, rayon & silk kurtis. Easy returns."), typ("#pm-d2", "Sizes XS to 5XL. Order today!"), typ("#pm-bn", "Bloom Kurtis"),
      unzoom(), mark("#pv-pmax")),

    S("PMax · Audience signal", """Very important: the audience signal. Tell Google who your best customers are. Add your data, like your customer list and website visitors.
      Add a custom segment of people who searched for kurtis online. And search themes. Google uses these as a starting point, and then finds more people.""",
      unmark(), scroll("#wz-main", "#pm-signal", 20), zoom("#pm-signal", 30, 1.5), click("#pm-yd-add"), click("#pm-cs-add"), click("#pm-st-add"), unzoom()),

    S("PMax · Tips", """P Max needs good conversion tracking and time. Give it at least two to three weeks, and a budget of at least three times your target cost per sale per day.
      Keep your brand Search campaign running separately, and add brand exclusions to P Max.""",
      slide({"type": "list", "title": "Performance Max tips", "show": 0, "items": [
          ["Only with conversion tracking working", "P Max learns from your conversions"],
          ["Give it 2–3 weeks to learn", "Don't change it every day"],
          ["Daily budget ≥ 3 × target CPA", "₹300 target → ₹900+/day"],
          ["Upload your own videos", "Avoid auto-generated ones"],
          ["Separate asset groups per category", "Kurtis, Kurta sets, Sarees…"]]}),
      *[step(i) for i in range(1, 6)]),

    # ---------- Shopping
    S("Shopping", """Shopping ads show your product photo, price and shop name right on Google. First you need Google Merchant Center, with a product feed.
      Shopify and WooCommerce can sync products automatically. Create a campaign, choose Sales, then Shopping, and select your Merchant Center account.""",
      *start("sales", "shopping", "Shopping – All products")),

    S("Shopping · Products", """Choose a bidding focus, then in Products, decide which products to advertise. You can exclude low-margin items, like dupattas here,
      and split groups to bid differently. Today, Google recommends Performance Max for most shops, with Standard Shopping for more control.""",
      click("#wz-next"), click("#wz-next"), mark("#sh-excl"), pause(1.5), unmark(), mark("#sh-card .info")),

    # ---------- Display
    S("Display", """Display ads are image banners on more than three million websites and apps. They are cheap, but people are not searching, so use them mainly for remarketing.
      Create a campaign, choose Sales, then Display.""",
      *start("sales", "display", "Display – Remarketing")),

    S("Display · Targeting", """At targeting, add your data: all website visitors, and people who added to cart but didn't buy. You can add in-market segments,
      people actively shopping for women's apparel. Optimised targeting lets Google find similar people too.""",
      click("#wz-next"), click("#wz-next"), mark("#tg-opt"), pause(1), unmark(), zoom("#tg-aud", 30, 1.5), click("#tg-yd-add"), click("#tg-im-add"), unzoom()),

    S("Display · Ad", """Now create a responsive display ad. Add images, a short headline, a long headline and a description. Google resizes it to fit every website.""",
      click("#wz-next"), typ("#rda-url", "https://bloomkurtis.in/festive-sale"), click("#rda-addimg"),
      typ("#rda-h", "Still thinking? 40% Off"), typ("#rda-lh", "Your favourite kurtis are still in stock. Flat 40% off ends soon!"),
      typ("#rda-d", "Free shipping & COD. Easy returns."), mark("#pv-display")),

    # ---------- Video
    S("Video · YouTube", """Video campaigns run on YouTube. Create a campaign, choose Awareness and consideration, then Video.""",
      *start("aware", "video", "YouTube – Festive video")),

    S("Video · Bidding", """For views, use maximum C P V, which means cost per view. For reach, target C P M. For sales from YouTube, choose Sales as the objective, and use Maximise conversions.""",
      zoom("#bid-card", 30, 1.5), click("#bid-video"), pause(3), click("#bid-video .opt-i"), unzoom(), click("#wz-next"), click("#wz-next")),

    S("Video · Targeting", """Targeting works like Display: your data, in-market segments, demographics, and content, like specific YouTube channels your customers watch.""",
      click("#tg-yd-add"), mark("#tg-demo"), pause(1), unmark(), mark("#tg-content"), pause(1), unmark(), click("#wz-next")),

    S("Video · Ad", """Paste your YouTube video link. Your video must be uploaded on YouTube first, it can be unlisted. Then choose the format.""",
      typ("#yt-url", "youtube.com/watch?v=bk-festive-26"), js("S.ytok=true;refresh()"), mark("#yt-card")),

    S("Video · Formats", """Skippable in-stream plays before other videos and can be skipped after five seconds. In-feed shows in search results. Shorts ads are vertical.
      And bumpers are six seconds and can't be skipped. Show your brand and offer in the first five seconds, before people skip.""",
      unmark(), zoom("#yt-fmt", 30, 1.5), click("#vf-feed"), click("#vf-shorts"), click("#vf-bump"), click("#vf-skip"), unzoom()),

    S("Video · CTA", """Add the final URL, a call to action like Shop now, and a headline. The preview shows how the ad looks on YouTube.""",
      typ("#yt-furl", "https://bloomkurtis.in/festive-sale"), typ("#yt-cta", "Shop now"), typ("#yt-hl", "Festive Kurtis · Flat 40% Off"), mark("#pv-video")),

    # ---------- Demand Gen
    S("Demand Gen", """Demand Gen shows image and video ads in YouTube, including Shorts, Gmail and the Discover feed. It's the most similar to Meta ads.
      Create a campaign, choose Sales, then Demand Gen.""",
      *start("sales", "dg", "Demand Gen – Lookalike buyers")),

    S("Demand Gen · Lookalikes", """The special feature here is lookalike segments. Upload your customer list, and Google finds people similar to your buyers.
      Then add attractive images or short videos, just like on Instagram.""",
      click("#wz-next"), click("#wz-next"), zoom("#tg-aud", 30, 1.5), click("#tg-lal-add"), mark("#tg-lal"), pause(1), unmark(), unzoom()),

    # ---------- App
    S("App campaigns", """Finally, App campaigns, if you have an app. Choose App promotion, then App, and search for your app on Google Play or the App Store.""",
      *start("app", "app", "App – Installs India")),

    S("App · Subtype", """Choose App installs to get new users, or App engagement to bring old users back. You only give text, images and videos.
      Google builds the ads automatically for Search, Play, YouTube and Discover.""",
      zoom("#app-card", 30, 1.4), mark("#app-card .info"), pause(2), unmark(), unzoom()),

    S("Summary", """That's every Google campaign type. A simple plan for a small online shop: start with a Search campaign and a brand campaign.
      When you have thirty or more conversions a month, add Performance Max. Use Display or Demand Gen for remarketing. In part seven, we'll optimise Google campaigns.""",
      slide({"type": "flow", "title": "A simple Google Ads plan for a small shop", "show": 0, "items": [
          {"icon": "🔍", "h": "Month 1", "p": "Search (generic) + Brand campaign"},
          {"icon": "⚡", "h": "30+ conv./month", "p": "Add Performance Max (or Shopping)"},
          {"icon": "🔁", "h": "Remarketing", "p": "Display / Demand Gen to visitors"},
          {"icon": "▶️", "h": "Scale", "p": "YouTube video for new demand"}],
          "note": "Next: Part 7 · Optimise Google Ads"}),
      *[step(i) for i in range(1, 6)]),
]
