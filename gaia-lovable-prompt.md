Build a complete, production-quality, multi-page website for **Gaia Preschool & Childcare Center, RT Nagar, Bengaluru** — a Reggio Emilia and Montessori-inspired preschool and day care (est. 2005) for children aged 1 year 6 months to 6 years.

The audience is **parents** (professional, working families in North Bengaluru, plus expats/NRIs). The tone must feel **warm, earthy, calm and trustworthy — professional and adult-focused, NOT a loud cartoon kids' site**. The visual signature is **hand-drawn doodle line illustrations** (sketchbook / marker style) used for icons, infographics and timelines, combined with real photos of the campus.

Use ALL the copy below exactly as written (it is client-approved). Do not invent new claims, numbers, testimonials or prices. Where an image is needed, use a clearly labelled placeholder that I can replace later.

---

## 1. BRAND & DESIGN SYSTEM

**Logo:** "gaia" wordmark in lime green with "Preschool and ChildCare Center" in dark charcoal slab-serif underneath. Recreate as a text logo for now (lime green rounded lowercase "gaia" + small charcoal slab-serif subline), and make it easy to swap with an uploaded logo image (`/logo.png`).

**Colour palette (define as CSS variables / Tailwind theme tokens):**
- Primary – Gaia Lime: `#A8CC4A` (from the logo) — buttons, highlights, headline accents
- Lime Dark: `#7FA332` — button hover, links, text on light backgrounds where lime is too light
- Lime Soft: `#EEF5DA` — section tints, cards
- Charcoal (ink): `#2E2E2E` — body text and all doodle line art
- Warm Cream: `#FAF7EF` — main page background (paper feel, like a sketchbook)
- Sky Soft: `#D9EEF5` — used sparingly for alternating banners (inspired by the blue timeline reference)
- Sunshine Yellow: `#F6D96B` — doodle fill accent only (year tags, highlights behind words, small fills inside icons)
- Earth Brown: `#8A6A4F` — tiny accents (tree trunks, soil) in illustrations only

Keep contrast WCAG AA: never put white text on lime; use charcoal text on lime buttons.

**Typography (Google Fonts):**
- Headlines (all banner headlines are UPPERCASE in the content): **"Patrick Hand SC"** or **"Gochi Hand"** style hand-lettered font — chunky, marker-like, like the "LOREM IPSUM" headings in reference image 1. Use **"Kalam" (700)** if needed for better legibility.
- Script accent (for the footer poem, quotes and small flourishes like the "Charlotte & Sebastian" script in reference 3): **"Caveat"**.
- Body text: **"Nunito"** (400/600) — clean, rounded, very readable for parents.
- Small labels / numbers (times, ages, ratios): **"Roboto Slab"** — echoes the slab-serif in the logo.

**Visual style rules (from the 3 reference images):**
1. **Reference 1 – hub-and-spoke doodle infographic:** a central hand-drawn illustration (a school building with a "GAIA" sign, trees on both sides, inside a wobbly rounded outline with little "burst" lines) and hand-drawn curved arrows pointing out to surrounding headline + text blocks, each with a doodle icon (backpack, clock, open book, bus, laptop, pencils/paint palette). Black line art only, no fill or minimal fill.
2. **Reference 2 – wavy timeline:** a hand-drawn wavy black arrow line across the page, with tick marks; white organic blob/circle shapes above and below the line holding text; tilted yellow "ribbon/tag" labels with the year; small doodle dots, a lightbulb, a clock, a stack of papers and an exclamation mark as decorations; light blue paper-texture background.
3. **Reference 3 – illustrated schedule flow:** cream background, elegant title, a grid of fine-line doodle illustrations each with a time label "8:30 – Arrival" underneath, connected by curved hand-drawn arrows in a zig-zag (left→right, then down, then right→left, etc.).

Apply these globally:
- Use **inline SVG doodle illustrations** with a slightly imperfect, hand-drawn stroke (`stroke: #2E2E2E; stroke-width: 2–2.5; stroke-linecap: round; fill: none`, optional yellow/lime flat fill offset slightly from the outline like reference 2). Use simple custom SVGs or an icon set with a hand-drawn look (e.g. Phosphor "duotone"/"light" styled to look sketchy, or rough.js for wobbly borders/arrows).
- Section dividers: soft hand-drawn wavy lines or scribble underlines, not straight rules.
- Headlines get a **hand-drawn lime underline / marker highlight swash** under one key word.
- Cards and image frames: organic blob shapes or rounded rectangles with a wobbly charcoal outline (rough.js or SVG), slight 1–2° rotation on some for a playful-but-tidy feel.
- Subtle paper-grain texture on cream and blue backgrounds (very low-opacity noise).
- Small floating doodle decorations (dots, stars, leaves, little suns, squiggles, birds) in margins — sparse, never cluttered.
- Photos: rounded-corner (24px) or blob-masked, with a thin hand-drawn charcoal outline offset behind them.
- Generous white space, max content width ~1200px, every content "Banner" is a **full-width section** (the content doc is structured as full-width banners, not small cards).

**Motion (subtle, respects `prefers-reduced-motion`):**
- Doodle SVG paths "draw themselves" (stroke-dashoffset animation) when scrolled into view — especially arrows, the timeline line and infographic connectors.
- Gentle fade-up on section entry; light hover wiggle (rotate ±2°) on doodle icons and buttons.
- No auto-playing carousels with fast motion; no heavy parallax.

**Components:**
- Primary button: lime `#A8CC4A` fill, charcoal text, 2px charcoal hand-drawn outline, pill shape, small offset "shadow" outline (like a sketch). On hover keep the charcoal text, darken the fill to `#97BC3B` and nudge the button up 2px.
- Secondary button: transparent with charcoal hand-drawn outline.
- **Sticky header:** logo left; nav: Home, About Us, Learning, Our Space, Events, Admissions, Careers, Contact Us; right side a prominent "Book a Guided School Tour" button (links to /admissions#register). Mobile: hamburger opening a full-screen cream menu with doodle decorations.
- **Floating WhatsApp button** (bottom-right, all pages) → `https://wa.me/917338448349`.
- Click-to-call links (`tel:`) and `mailto:` everywhere a phone/email appears.

**Pages and routes (in this order in the nav):**
`/` Home · `/about` About Us · `/learning` Learning · `/our-space` Our Space · `/events` Events · `/admissions` Admissions · `/careers` Careers · `/contact` Contact Us

Fully responsive (mobile-first — most parents will browse on phones), accessible (semantic HTML, alt text, focus states, labelled form fields), fast (lazy-load images).

**SEO:** Set each page's `<title>`, meta description and keywords exactly as given below (these are NOT shown on the page). Also add Open Graph tags and LocalBusiness / Preschool (`schema.org/Preschool`) JSON-LD on the Home and Contact pages with the address, phones, email, and social links below.

---

## 2. PAGE CONTENT (use verbatim)

### PAGE 1 — HOME (`/`)

SEO title: Gaia Preschool & Childcare Center | Reggio Emilia Preschool in RT Nagar, Bengaluru
Meta description: A Reggio Emilia and Montessori-inspired preschool and day care in RT Nagar, North Bengaluru, for children aged 1.5 to 6 years. Book a guided school tour.
Keywords: preschool RT Nagar, Reggio Emilia preschool Bangalore, Montessori preschool North Bangalore, day care RT Nagar, playschool Bangalore

**Banner 1 – Hero** (full-height hero; large campus/children-in-garden photo placeholder in a big blob frame on one side, headline on the other, scattered small doodles: sun, leaves, birds, paint brush, building blocks)
Headline: **ONE HUNDRED THINGS TO DO**
Text: A Reggio Emilia and Montessori-inspired preschool and childcare center in RT Nagar, Bengaluru, for children aged 1 year 6 months, all the way up to 6 years.
Button: **Book a Guided School Tour** → /admissions#register

**Banner 2 – Welcome** (two columns: text + photo; small doodle of the Earth/globe with leaves next to "Mother Earth")
Headline: **WELCOME TO GAIA**
Text:
Gaia, Mother Earth in Greek, is a place where children constantly express their yearning to come to school and reluctance to go back home - simply because there are one hundred things to do here!
Since 2005, we have offered a thoughtful blend of the Reggio Emilia and Montessori pedagogies; providing children the freedom to explore, discover and learn at their own pace, in a thoughtfully designed space that is safe, warm and one with nature.
Button: **About Gaia** → /about

**Banner 3 – Why Gaia?** — **Design this exactly in the style of Reference 1 (hub-and-spoke doodle infographic).** Centre: hand-drawn school building inside a wobbly rounded outline with burst lines, sign reading "GAIA". Six curved hand-drawn arrows radiate out to six blocks (3 left, 3 right on desktop; stacked list with icons on mobile), each with a hand-lettered headline, the text, and a doodle icon:
Headline: **WHY GAIA?**
Intro: For over two decades, families in North Bengaluru have trusted Gaia with their children's earliest years of learning. This is what sets us apart:
- **Experience** (doodle: alarm clock / "20+" badge): More than 20 years of invaluable experience and expertise in early education.
- **Methodology** (doodle: open book): One of the earliest Reggio Emilia-inspired schools in North Bengaluru, applying Reggio principles in everyday learning, alongside the Montessori approach.
- **Environment** (doodle: tree / leaf): A campus appreciated for its open space and earthy feel, providing the much-aspired and authentic Reggio experience.
- **Flexibility** (doodle: clock with sun & moon / school bag): Programme + Day Care option, available on long or short-term basis, designed around the needs of working families.
- **Relationships** (doodle: holding hands / heart): A close partnership with our parent community, built on mutual respect, cooperation and a shared commitment to every child's wellbeing.
- **Reputation** (doodle: star / ribbon): A well-recognised name in early education, known for its quality of education, best-in-class methodology and superior infrastructure.

**Banner 4 – Programmes** (4 doodle-outlined cards in a row, each with an illustration: baby blocks, pencils & paint palette, sleeping moon/clock, sun & sandcastle)
Headline: **OUR PROGRAMMES**
- **Playgroup & Toddlers:** 1 year 6 months to 3 years
- **Kindergarten 1, 2 & 3:** 3 to 6 years
- **Day Care:** Available for all classes, until 4:30 PM
- **Holiday Hoopla:** Optional, theme-based camps during vacations
Button: **Explore Our Programmes** → /learning

**Banner 5 – Closing** (lime-soft background, big hand-lettered quote, doodle of children/kites)
Headline: **WHAT WE LEARN WITH JOY WE NEVER FORGET**
Text: We invite you to visit Gaia, meet our team and see our children at work and play.
Button: **Book a Guided School Tour** → /admissions#register

---

### PAGE 2 — ABOUT US (`/about`)

SEO title: About Gaia Preschool | Reggio Emilia and Montessori Preschool in Bengaluru since 2005
Meta description: Founded in 2005, Gaia Preschool & Childcare Center in RT Nagar blends the Reggio Emilia and Montessori approaches in a nurturing, nature-rich environment.
Keywords: about Gaia Preschool, Reggio Emilia school Bangalore, preschool since 2005, preschool North Bangalore

**Banner 1 – Who Are We?** (text + photo of the campus)
Headline: **WHO ARE WE?**
One of the first-of-its-kind early learning centers in Bangalore to offer a blended pedagogy curated to meet the needs of the 21st century child, Gaia Preschool & Childcare Center provides preschool education for children aged 1 year 6 months, all the way up to 6 years.
We are a Reggio Emilia and Montessori-inspired preschool, providing a perfect blend of time-tested and best-in-class pedagogies.
Set in the quiet, residential neighbourhood of RT Nagar in North Bangalore, our space has been thoughtfully designed to integrate indoor and outdoor spaces to promote a holistic learning environment.

**Banner 2 – Philosophy & Vision** (headline as a large hand-lettered quote; then two side-by-side doodle-outlined cards "Our Vision" (doodle: sapling) and "Our Goal" (doodle: smiling sun / heart-house))
Headline: **WHAT WE LEARN WITH JOY WE NEVER FORGET**
At Gaia we believe that the environment makes all the difference when it comes to educating little minds. The environment stimulates curiosity. Real learning happens outside the classroom from observing the little aspects of daily life.
Furthermore, children never learn when their social and emotional wellbeing is threatened. They are like tender saplings that need constant care, nurturing and guidance and a safe and responsive environment to help them grow and thrive in.
**Our Vision:** To create an open, free, earthy space that is also safe, warm and friendly; providing children the freedom to develop at their own pace and realise their milestones organically.
**Our Goal:** To surround our children with warmth and love and make them feel like school is an extension of their home. We wish that every child walking into Gaia, learns something new every day and that the learning happens with a smile!

**Banner 3 – Our History** — **Design exactly in the style of Reference 2 (wavy timeline):** light sky-blue paper-texture background, a hand-drawn wavy black arrow running left→right (vertical on mobile), three tick marks, three white organic blob shapes holding the text (alternating above/below the line), tilted yellow ribbon tags showing the years, doodle decorations (lightbulb, clock, paper stack, exclamation mark, dots). The line draws itself on scroll.
Headline: **OUR HISTORY**
- **2005: Foundation** — Gaia was founded by **Nina Kanjirath**, early year's teacher, trainer and curriculum developer, with over 30 years of experience. Her mission – to revamp the prevailing approach/methodology of preschool education and implement best-in-class, global pedagogies.
- **2015: Growth** — After a successful decade, Nina handed over the leadership of Gaia to **Rekha & Ivan D'Souza**, who went on to own and manage the school. Under their guidance, Gaia achieved tremendous success, and the values they stand for are reflected in the school's culture and ethos.
- **2026: Expansion** — Gaia expanded its Board of Trustees towards ensuring long-term growth, expansion and stability of the institution. The new board includes **three new partners** who work closely with the school leadership team to uphold the vision, values and quality of education the school is known for.

**Banner 4 – Our Team**
Headline: **THE CLOSEST THING TO BEING CARED FOR IS TO CARE FOR SOMEONE ELSE**
Our teachers and support staff are our greatest strength. They bring years of experience in early childhood education, and many have been part of Gaia for over a decade. Coming from diverse cultures and backgrounds, they also bring a valuable breadth of perspective to the curriculum.
Regardless of the role they play, every member of our team is committed to providing the utmost love and care to our children. All team members are lovingly called "Didi" by our children, with no differentiation in their role, designation or seniority.

Sub-heading: **Leadership Team** — 4 profile cards (2×2 grid desktop, 1 column mobile). Each: circular/blob photo placeholder with hand-drawn outline, name, role in lime-dark, short bio with a "Read more" expand (accordion) for long bios.
1. **Rekha D'Souza** — Director & Trustee
Born and raised in Bengaluru, Rekha holds a postgraduate degree from Mount Carmel College. She built a long career in media and publishing with organisations including the Indian Express, Khaleej Times and the BBC. While launching a magazine on parenting and early childhood, she developed a strong interest in education, which ultimately led her to Gaia. As Director and Trustee, she oversees day-to-day operations, parent relations, staff management and admissions.
2. **Kamal Krishnamurthy** — Director & Trustee
A Chemical Engineer with an MBA in IT Management, Kamal spent over 15 years in the IT sector, leading business development and marketing. A former Gaia parent, she first supported the school during the COVID-19 pandemic, helping it transition from offline to online learning, and has remained closely involved since, developing content and strengthening processes across school management. As Director and Trustee, she oversees communications, marketing, and finance and accounts.
3. **Rhoda Rodrigues** — Programme Director & Head of Curriculum
Rhoda began her career at 18, after graduating in Arts from Mount Carmel College, working with children with hearing impairments in Bengaluru. She went on to work at Mathru Mandir in Chennai, a centre run by the Down Syndrome Federation of India, before earning a degree in Special Education from the National Institute for the Empowerment of Persons with Intellectual Disabilities (NIEPID), Secunderabad. She subsequently worked in special needs schools in the UK and completed a Diploma in Special Education from Oxford University.
On returning to India, she led the Special Education programme at Mallya Aditi International School for several decades. She joined Gaia in 2020, designing and delivering the school's online programme during the pandemic, and has been an integral part of the school since. Several of our current parents were once her students. As Programme Director and Head of Curriculum, she leads the development and delivery of the curriculum, oversees the daily learning schedule and mentors our teachers.
4. **Soumya Ravi Keerthi** — Head of Administration
Soumya joined Gaia as a K2 teacher before moving into her current role. She brings over 11 years of experience in administration and human resources across the corporate and travel sectors. As Head of Administration, she manages day-to-day operations, facilities and materials, hygiene, budgets, and coordination with staff, parents and vendors. Soumya is the first point of contact for all day-to-day queries and support.

**Banner 5 – Our Community**
Headline: **IT TAKES A VILLAGE TO RAISE A CHILD**
Family, friends, teachers and the wider community, all play a vital role in raising a child. School is where knowledge is imparted, but it succeeds only when built upon the foundation of strong familial and social ties.
In keeping with this belief, we practise and promote **inclusive learning**, where children are supported by their parents, siblings, grandparents, friends and teachers as they listen, observe and learn.
Two columns:
- **Gaia Parents** (doodle: family): Our parents come from diverse professions, cultures and backgrounds, bringing in rich diversity to our school community. Many contribute their time, energy and skills to school initiatives. We maintain a strong connection and open communication with parents at all times, with transparent systems in place for sharing feedback and suggestions.
- **Gaia Alumni** (doodle: graduation cap): Our curriculum offers a balance of conventional and alternative approaches to education, helping children become flexible and open-minded learners. Gaia alumni have gone on to do well in Indian and international academic programmes across reputed schools in Bengaluru, including:
Show these 13 schools as hand-drawn outlined "pill" tags in a wrapping cloud (text only, no school logos): Buddhi School · Canadian International School · Chaman Bhartiya School · Delhi Public School · Harrow International School · HDFC School · Inventure Academy · Mallya Aditi International School · National Public School · Trio World Academy · Valley School · Vidya Niketan School · Vidyashilp Academy

---

### PAGE 3 — LEARNING (`/learning`)

SEO title: Learning at Gaia | Reggio Emilia and Montessori Curriculum, Playgroup to K3
Meta description: Gaia's blended Reggio Emilia and Montessori curriculum for Playgroup, Toddlers, K1, K2 and K3, with flexible programme and day care options in RT Nagar, Bengaluru.
Keywords: Reggio Emilia curriculum, Montessori kindergarten Bangalore, playgroup RT Nagar, K1 K2 K3 Bangalore, day care North Bangalore

Add a sticky in-page sub-nav (pill chips) for: Pedagogy · Approach · Classes · Programme Options · Day Care · A Typical Day · Holiday Hoopla.

**Banner 1 – Blended Pedagogy** (intro, then two side-by-side panels joined by a doodle "+" sign: Reggio Emilia (doodle: paint palette & leaf) and Montessori (doodle: wooden blocks / pink tower))
Headline: **RAISING CHILDREN FOR THE 21ST CENTURY**
Gaia combines two of the world's most respected approaches to early education, Reggio Emilia and Montessori, to meet the needs of children of today's generation.
**Reggio Emilia**
Developed after the Second World War by educator Loris Malaguzzi together with parents in the villages around Reggio Emilia, Italy, this early education philosophy is centred on self-directed, experiential learning within relationship-driven environments. It is founded on the principles of respect, responsibility and community, and encourages learning through exploration, discovery and play. It is regarded as one of the finest approaches to early education in the world, today.
At Gaia, indoor and outdoor spaces are seamlessly connected, in keeping with the Reggio concept of the environment being the "third teacher". Our classrooms, located on the ground and first floors, are interconnected and open onto a central courtyard, allowing for interaction throughout the day. We follow a research and documentation-based approach involving both children and facilitators.
**Montessori**
Developed by Italian physician Dr Maria Montessori, this method emphasises independence and views children as naturally eager to learn and capable of initiating their own learning within a supportive, well-structured environment. It helps children develop creativity, problem-solving, and social and time-management skills, towards contributing to society and the environment, and becoming fulfilled persons.
At Gaia, Montessori principles are practised in the classroom, where each child's individual choice of work is respected and encouraged, rather than relying solely on teacher-led group lessons.

**Banner 2 – Learning Approach**
Headline: **CHILDREN MUST BE TAUGHT HOW TO THINK, NOT WHAT TO THINK**
Young children learn most effectively when they are given the right material and information at the right time. Building on their natural desire to explore, construct and accomplish, and informed by years of research, our curriculum provides a strong foundation in literacy, numeracy and science, alongside the arts.
We combine Indian and international programmes to develop well-rounded skills in mathematics, reading and writing. The curriculum is designed to build children's confidence and sense of achievement.
Three doodle cards:
- **Logical Thinking** (doodle: dice & cards / puzzle): Children progress from simple to more complex card and board games that develop strategic and logical thinking.
- **Physical Development** (doodle: running child / ball): Children participate in physical and team sports that encourage healthy competition, and build an understanding of strengths and potential, while developing agility, balance, speed and coordination.
- **Connection** (doodle: lightbulb / globe): Children strengthen their individual talents and relate classroom learning to the world around them. As children reflect on what they have learnt, they develop a lasting love for learning.

**Banner 3 – Our Classes** (render as a clean, hand-drawn-bordered table on desktop; as stacked cards on mobile; each class row gets a small doodle growing in size — seed → sprout → sapling → small tree → tree — to show age progression)
Headline: **OUR CLASSES**
All classes are led by well-trained, gentle and caring teachers and support staff who assist and oversee children with class curriculum, activities, meal-time, toilet-time, diaper-change and any other needs, as required. Gaia follows the internationally recommended child-to-adult ratios for each age group.
| Class | Age Group | Child-to-Adult Ratio |
|---|---|---|
| Playgroup | 1 year 6 months to 2 years 2 months | 3 : 1 |
| Toddlers | 2 years 2 months to 3 years | 5 : 1 |
| Kindergarten 1 (K1) | 3 to 4 years | 7 : 1 |
| Kindergarten 2 (K2) | 4 to 5 years | 8 : 1 |
| Kindergarten 3 (K3) | 5 to 6 years | 13 : 1 |

**Banner 4 – Programme Options**
Headline: **FLEXIBLE PROGRAMME OPTIONS**
Gaia is well suited for families who require longer preschool hours for their child. We offer two options:
| Option | Playgroup & Toddlers | K1, K2 & K3 |
|---|---|---|
| Programme | 8:30 AM to 12:00 Noon | 8:30 AM to 3:00 PM |
| Programme + Day Care | 8:30 AM to 4:30 PM | 8:30 AM to 4:30 PM |
Both options are available on a long-term or short-term basis:
- **Long-Term Plan (Annual):** For families residing in Bengaluru and seeking a one-year term.
- **Short-Term Plan (Daily, Monthly or Quarterly):** For visiting families, including expatriates on short-term assignments and NRIs on extended stay. Please contact our Administrator for details. (link "contact our Administrator" → /contact)

**Banner 5 – Day Care** (text + photo of children eating in the courtyard; doodles of fruit tree, squirrel, bird, sleeping moon for "Quiet Time")
Headline: **DAY CARE**
Beyond the regular Programme we offer Day Care options for all classes. This provides a perfect setting for active and energetic children who have outgrown the home environment and are looking for a stimulating and authentic childhood.
This programme is carefully planned and structured to meet the needs of the different age groups, yet autonomous. The programme balances several levels of learning within an interactive setting as children of all age groups mix freely. Children of all ages eat together in the open-air courtyard surrounded by fruit trees, squirrels, and birds. It also includes 'Quiet Time' for the toddlers and anyone else who needs to catch-up on that all-important afternoon nap.
Parents tell us that children who avail the Day Care programme are relaxed and stress-free, develop a powerful and invaluable bond with the outdoors and natural world, have excellent social skills and rarely opt to use visual/digital media even when given a choice!

**Banner 6 – A Typical Day** — **THE KEY INFOGRAPHIC. Design exactly in the style of Reference 3 (illustrated schedule flow):** cream background, a grid of fine-line doodle illustrations (3 per row on desktop), each with the time in Roboto Slab and activity name underneath ("8:30 – Arrival & drop-off"), connected by curved hand-drawn arrows in a zig-zag/snake path (row 1 left→right, curve down, row 2 right→left, curve down, etc.). On mobile, a single vertical column with arrows pointing down. Arrows draw themselves on scroll. Colour-code each item with a small coloured dot/fill by Activity Group (legend below). Insert the three "milestone" notes as hand-lettered ribbon banners across the flow at the right points.
Headline: **A TYPICAL DAY AT GAIA**
Intro: From morning Circle Time to afternoon free-play in the garden, a balanced rhythm of learning, movement, creativity and rest.
Sub-text: The schedule below reflects a typical day at Gaia for a child enrolled in the Programme + Day Care option.
**Morning**
- 8:30 AM – 8:45 AM: Arrival & drop-off (doodle: school gate / waving hand) — Arrival
- 8:45 AM – 9:00 AM: Circle Time, settling in for the day (doodle: children sitting in a circle) — Arrival
- 9:00 AM – 10:00 AM: Curriculum (doodle: open book & pencil) — Curriculum
- 10:00 AM – 10:30 AM: Tea-time snack & free-play (doodle: cup & apple) — Meals & Free-play
- 10:30 AM – 11:00 AM: Music, dance, PE, gym or yoga (doodle: music notes / yoga mat) — Movement & Creativity
- 11:00 AM – 12:00 PM: Curriculum (doodle: abacus / numbers) — Curriculum
Ribbon: *12:00 Noon: Playgroup & Toddlers programme concludes.*
**Afternoon**
- 12:00 PM – 12:30 PM: Library & story-time, art & craft (doodle: stack of books & paint brush) — Movement & Creativity
- 12:30 PM – 1:30 PM: Lunch & free-play (doodle: tiffin box / plate with spoon) — Meals & Free-play
- 1:30 PM – 2:00 PM: Toy lab & LEGO (doodle: building bricks) — Movement & Creativity
- 2:00 PM – 3:00 PM: Curriculum (doodle: magnifying glass & leaf) — Curriculum
Ribbon: *3:00 PM: K1, K2 and K3 programme concludes. Day Care begins.*
- 3:00 PM – 3:30 PM: Outdoor play, sandpit & gardening (doodle: bucket & spade, watering can) — Outdoor & nature
- 3:30 PM – 4:30 PM: Post-lunch snack & free-play (doodle: cookie & ball) — Meals & Free-play
Ribbon: *4:30 PM: Day Care concludes; pick-up.* (doodle: parent and child holding hands walking home)
**Activity Groups (legend / infographic key)** — show as coloured chips:
- **Arrival:** Drop-off and Circle Time (Sky Soft)
- **Curriculum:** Three curriculum sessions through the day (Lime)
- **Movement & Creativity:** Music & movement, library, art, toy lab & LEGO (Sunshine Yellow)
- **Meals & Free-play:** Tea-time snack, lunch and post-lunch snack (soft peach `#F7C9A8`)
- **Outdoor & nature:** Outdoor play, sandpit & gardening (leaf green `#7FB77E`)

**Banner 7 – Holiday Programmes** (sky-soft background; three ribbon-tag cards for the three camps; doodles of clay, chef hat, plant, pot, music notes, tie-dye swirl, LEGO brick, water splash)
Headline: **HOLIDAY HOOPLA**
Gaia's academic programme breaks for Dussehra, Christmas and Summer holidays, during which school is closed for over 10 weeks during the academic year. To support working parents, we conduct six weeks of optional, non-academic, theme-based camps known as **Holiday Hoopla**:
- **Dussehra Holiday Hoopla:** 1 week (September/October)
- **Christmas Holiday Hoopla:** 1 week (December)
- **Summer Holiday Hoopla:** 4 weeks (April)
Activities include clay modelling, cooking without fire, gardening, pottery, music and movement, tie and dye, LEGO and water play.
Holiday Hoopla is open to Gaia students and alumni aged 2 to 7 years. Children from other schools may also participate, subject to availability. Registration opens two weeks before each programme, and details are shared via WhatsApp and email.

---

### PAGE 4 — OUR SPACE (`/our-space`)

SEO title: Our Campus | Nature-Rich Preschool with Garden, Library and Courtyard in RT Nagar
Meta description: Explore Gaia's open, green campus in RT Nagar, Bengaluru: art courtyard, discovery garden, library of over 15,000 books, sandpit, tree house, jungle gym and more.
Keywords: preschool with garden Bangalore, outdoor preschool RT Nagar, Reggio Emilia environment, preschool library Bangalore

**Banner 1 – Our Environment** (intro banner; large photo placeholder of the green campus; hand-drawn "3rd" ribbon)
Headline: **THE THIRD TEACHER**
The Reggio Emilia philosophy regards the environment as the "third teacher", alongside parents and educators, promoting curiosity, collaboration and learning. Indoor and outdoor spaces should flow into one another, with natural light, fresh air and greenery as the primary sources of inspiration.
Most preschools in Bangalore are concrete structures where an existing house has been converted into a make-shift school with little or no outdoor spaces or exposure to nature/greenery. At Gaia, we take great pride in our thoughtfully designed space where the environment is the key agent of learning. Our school comprises majority of open outdoor area, surrounded by trees and plants and exposure to natural elements. Our classrooms are bright and cheerful with natural light and fresh air.
Our teachers are trained to make full use of both indoor and outdoor spaces, delivering a balanced programme for children who enjoy both focused work and active play.

Below it, add a **hand-drawn "campus map" doodle strip** of icons linking (anchor scroll) to each space below: Art Courtyard · Discovery Garden · Library · Sandpit · Tree House · Jungle Gym · LEGO Room · Wet Play Area · Kitchen.

Then **Banners 2–10 as full-width alternating sections** (photo left/text right, then swap; alternate cream / lime-soft backgrounds). Each has a photo placeholder (blob-framed, ideally a small 2–3 photo gallery with lightbox), a doodle icon next to the headline, and the text:

**Banner 2 – ART COURTYARD** (doodle: easel & paint palette)
Our airy and spacious art courtyard not only provides our children with a space to express themselves freely via diverse materials but also doubles up as a common area where they come together to socialise, interact and build relationships with one another. Be it art, puzzles, blocks, romp and roll gym, pottery, carpentry, cook-and-serve, or just a space to move, dance, or enjoy a snack together, our courtyard is always abuzz with chatter, laughter and smiles!

**Banner 3 – DISCOVERY GARDEN** (doodle: bare footprints, butterfly, rabbit)
Children explore our discovery garden barefoot, in direct contact with the earth. More than a dozen species of animals, birds and insects visit the garden regularly, and we also maintain a small aviary and a rabbit shelter. The garden has a calming effect on young minds, reduces overstimulation and encourages curiosity and learning. We use no pesticides or chemical fertilisers. We also work with CUPA in support of animal rehabilitation, allowing children to witness and understand this process first-hand.

**Banner 4 – LIBRARY** (doodle: open book with stars; add a hand-lettered stat badge "15,000+ books")
To inculcate the habit of reading early on by making books accessible at all times, we follow a daily D.E.A.R. (Drop Everything and Read) approach, inspired by the Reggio philosophy. We have an extensive borrowing library of close to 15,000+ age-appropriate books, curated and collected meticulously over the past 20+ years. Our little readers absolutely enjoy this space as they immerse themselves in the magical and wondrous world of books!

**Banner 5 – SANDPIT** (doodle: bucket, spade, sandcastle)
Large, spacious and open on all sides, our sandpit provides the perfect blank slate to spark creativity and imagination. The tactile, grounding feel of moving and shaping sand not only helps children express themselves, but noticeably calms down our toddlers and helps during their initial settling period. The scooping, pouring, digging, and patting of sand helps build balance, gross and fine motor skills and hand-eye coordination, while also presenting scenarios to develop soft skills such as turn-taking, sharing, team work and social communication.

**Banner 6 – TREE HOUSE** (doodle: tree house with ladder & bird)
Perched above our main entrance, and tucked-away in our garden tree-cover, our treehouse turns nature into an active space for play and discovery. It works as a perfect reading nook, observation spot, and even as an outdoor classroom. Our children enjoy climbing up to this spot to observe the weather, birds, insects, and the exciting buzz of daily street life.

**Banner 7 – JUNGLE GYM** (doodle: ladder, rope & tyre swing)
The centrepiece of our play area, the jungle gym includes ladders to climb, tunnels to crawl through, a bridge to cross, beams to balance on, ropes to hang on, tyres to swing on and a trampoline to jump on. Our children spend most of their free time exploring this space, putting their fine and gross motor skills to test, while building strength, resilience, and coordination.

**Banner 8 – LEGO ROOM** (doodle: stacked bricks / small bridge)
Our cozy, dedicated LEGO room is the perfect getaway when children need a break from classroom routine. Children plan structures, test stability, and rebuild when a tower or bridge falls. This hands-on space promotes spatial awareness, teamwork, and learning through trial and error.

**Banner 9 – WET PLAY AREA** (doodle: water splash & little hands)
Water play helps children regulate emotions and manage stress, while supporting physical, cognitive, social and emotional development through hands-on exploration. Our wet-play area offers the perfect space for pouring, scooping, splashing and just enjoying the sensory feel of H2O as it trickles down little hands and feet!

**Banner 10 – KITCHEN** (doodle: chef hat, banana & apple cake)
A nutritious snack, freshly prepared in our school kitchen, is served to children every day. We use fresh, organic ingredients from reputed, locally produced brands. All fruits and vegetables are washed and soaked in saline water to remove any traces of pesticides. Our banana and apple birthday cakes are a long-standing favourite with children, parents and staff.

End the page with a CTA strip: "Come see it for yourself" + **Book a Guided School Tour** button.

---

### PAGE 5 — EVENTS (`/events`)

SEO title: Events at Gaia Preschool | Grandparents Day, Sports Day, Science Day, Annual Day
Meta description: From Grandparents Day and Science Day to field trips and Annual Day, discover the annual events that bring the Gaia community together.
Keywords: preschool events Bangalore, annual day preschool, grandparents day school, science day preschool

**Banner 1 – Introduction** (hero with bunting/flag doodles and confetti dots)
Headline: **CELEBRATING TOGETHER**
Throughout the year, Gaia brings children, families and teachers together through a calendar of events and celebrations.

Then show the events as a **vertical hand-drawn timeline / "year calendar"** (wavy line down the centre, alternating left/right event cards, each with a photo placeholder, doodle icon and a small yellow ribbon tag with the month where known). Order:

**HOLIDAY HOOPLA** (tag: "Dussehra · Christmas · Summer"; doodle: kite / sun)
Keeping young minds engaged during school vacations can be a challenge for families. Three times a year, during the school holidays, we conduct non-academic, theme-based workshops that keep children engaged and learning through activities such as clay modelling, cooking without fire, gardening, pottery, music and movement, tie and dye, LEGO and water play. Further details are available on the Learning page. (link "Learning page" → /learning#holiday-hoopla)

**GRANDPARENTS DAY** (tag: "September"; doodle: grandparent & child holding hands, spectacles)
Celebrated every September, Grandparents Day honours the bond between grandparents and grandchildren. Grandparents play an important role in shaping a child's personality, beliefs and values. On this day, children and grandparents come together for a talent show, music, dance, personalised cards and a shared meal. It is also an opportunity for grandparents to see their grandchildren in their school environment and feel part of their learning journey.

**SPORTS DAY** (doodle: running shoes / trophy / finish-line flag)
Outdoor activity is central to learning at Gaia. And one important aspect of the outdoors is of course physical activity and sports. Our annual Sports Day event celebrates sportsmanship and healthy competition, with children, parents and staff all taking part in races, hurdles and other physical activities.

**SCIENCE DAY** (tag: "National Science Day"; doodle: test tube, magnifying glass, prism with light rays)
National Science Day marks Sir C V Raman's discovery of the Raman effect in 1928. At Gaia, we celebrate the day to introduce children to the possibilities of science and its role in everyday life. Each year, around a chosen theme, children set up stalls presenting simple experiments and demonstrations of scientific principles. The event also gives them an opportunity to share their learning with parents and build confidence in public speaking.

**FIELD TRIPS** (doodle: school bus like reference 1, fire truck, barn)
Every year our children go on a field trip that is not only great fun but also educational and informative. Such trips provide them with an opportunity to experience first-hand the concepts that they have learnt in school as well as savour life experiences. Be it a trip to the farm, fire station, animal shelter, bakery, or planetarium, there's always lots of fun and learning too!

**ANNUAL DAY & GRADUATION** (tag: "End of academic year"; doodle: stage curtain, graduation cap, stars)
Held towards the close of each academic year, Annual Day is a showcase of the year that was and brings all our families together - children, parents, siblings, grandparents and staff! Our children showcase their talent and put up short skits, and song and dance performances. It is also that time of the year when we bid farewell to our graduating class of K3 children and end the evening with their graduation ceremony.

---

### PAGE 6 — ADMISSIONS (`/admissions`)

SEO title: Admissions | Book a Guided School Tour at Gaia Preschool, RT Nagar
Meta description: Register for a guided school tour at Gaia Preschool & Childcare Center, RT Nagar, Bengaluru, and learn about our programmes and enrolment process.
Keywords: preschool admission Bangalore, preschool admission RT Nagar, school tour Bangalore, day care admission North Bangalore

**Banner 1 – Register for a Tour** (id `register`; form in a doodle-outlined card, with a doodle of a school gate/house beside it)
Headline: **INTERESTED IN GAIA?**
Text: Please register below and we will call you to arrange a guided school tour.
Form fields (all required, with validation using zod + react-hook-form):
- Child's Full Name (text)
- Child's Gender (select: Girl / Boy / Prefer not to say)
- Child's Date of Birth (date picker; below it, auto-show the suggested class computed from the child's age **as on 1 June** of the upcoming academic year using the age bands: Playgroup 1y6m–2y2m, Toddlers 2y2m–3y, K1 3–4y, K2 4–5y, K3 5–6y — label it "Suggested class (based on age as on 1 June)")
- Parent/Guardian's Full Name (text)
- Mobile Number (Indian mobile, +91, 10 digits)
- Email ID (email)
Button: **Register for a Tour**
On submit: save to a Lovable Cloud / Supabase table `tour_registrations` (child_name, child_gender, child_dob, parent_name, mobile, email, suggested_class, created_at) and show a friendly thank-you state with a doodle (smiling sun): "Thank you! We will call you shortly to arrange your guided school tour." Also show a secondary "Prefer WhatsApp?" link to wa.me/917338448349. Add basic spam protection (honeypot field).

**Banner 2 – The School Tour** (checklist with hand-drawn tick marks; doodle of a magnifying glass / footprints path)
Headline: **WHAT TO EXPECT DURING YOUR GUIDED TOUR**
- A detailed tour of the school premises
- An introduction to our history, philosophy and approach
- An opportunity to meet our staff and observe our children in class
- An overview of the programme options available for your child
- Information on our fee structure and payment schedule
- An explanation of our guidelines and policies
- Time to ask questions and discuss any concerns
- An admission form to take back home with you

**Banner 3 – Enrolment Process** (5-step hand-drawn stepping-stones path with curved arrows between numbered circles)
Headline: **ENROLMENT PROCESS**
- **Step 1:** Inform our Administrator by phone or email a day before you plan to visit school.
- **Step 2:** Submit the completed application form along with the registration fee.
- **Step 3:** Collect your ID card.
- **Step 4:** On your child's first day, hand over the school pack and lunch, as required.
- **Step 5:** Plan to spend a few days in school until your child is comfortable and settled.

**Banner 4 – FAQs** (accordion with hand-drawn "+" icons; add FAQPage JSON-LD schema)
Headline: **FREQUENTLY ASKED QUESTIONS**
- **What age groups does Gaia accept?** We accept children aged 1 year 6 months, all the way up to 6 years, across Playgroup (1.5 to 2.2 years), Toddlers (2.2 to 3 years), K1 (3 to 4 years), K2 (4 to 5 years) and K3 (5 to 6 years). Age group is determined based on the child's age as on 1 June of the academic year.
- **What are the school timings?** Playgroup & Toddlers: 8:30 AM to 12:00 Noon. K1, K2 & K3: 8:30 AM to 3:00 PM. Day Care option is available for all classes until 4:30 PM.
- **Is Day Care available?** Yes, Day Care is available for all classes until 4:30 PM.
- **We are in Bengaluru for a short period. Can our child attend Gaia?** Yes, our short-term plan (daily, monthly or quarterly) is designed for visiting families, expatriates and NRIs. Please contact our Administrator for details.
- **What is the child-to-adult ratio followed at Gaia?** We follow the recommended child to adult International Ratio for various age groups - 3:1 for Playgroup, 5:1 for Toddlers, 7:1 for K1, 8:1 for K2 and 13:1 for K3.
- **Is food provided during school hours?** We provide a nutritious tea-time and post-lunch (for Day Care) snack, freshly prepared in our school kitchen. We use organic and fresh ingredients, from well-known brands, produced locally. Lunch is to be sent from home in microwave-safe tiffin boxes.
- **What happens during school holidays?** During the Dussehra, Christmas and Summer breaks, we conduct Holiday Hoopla, an optional programme of theme-based camps for children. This programme is open to all Gaia children and Gaia alumni, between the ages of 2 and 7 years. Children who are not a part of Gaia may also participate, subject to seat availability.
- **How can I find out about fees?** Our fee structure and payment schedule are explained in detail during the guided school tour.

**Banner 5 – Contact** (lime-soft strip with phone & envelope doodles)
Headline: **PREFER TO SPEAK WITH US DIRECTLY?**
Call us on **+91 99008 19963** or **+91 73384 48349**, or email us on **info.gaiapreschool@gmail.com**. (all clickable)

---

### PAGE 7 — CAREERS (`/careers`)

SEO title: Careers at Gaia Preschool | Early Childhood Teaching Roles in RT Nagar, Bengaluru
Meta description: Join Team Gaia. We welcome motivated individuals with a passion for early childhood education. Send us your CV.
Keywords: preschool teacher jobs Bangalore, early childhood jobs RT Nagar, Montessori teacher jobs, day care jobs Bangalore

**Banner 1 – Join Team Gaia** (doodle: big heart holding a small sprouting plant / hands)
Headline: **IT TAKES A BIG HEART TO HELP SHAPE LITTLE MINDS**
Gaia offers a rewarding work environment with ample opportunities for learning and professional growth.
If you are motivated, committed to early childhood education and passionate about working with children, we would be delighted to have you join Team Gaia!

**Banner 2 – How to Apply**
Headline: **HOW TO APPLY**
Please email your CV along with a letter of interest to **info.gaiapreschool@gmail.com**, or call us on **+91 99008 19963** or **+91 73384 48349**.
Button: **Send Your CV** → `mailto:info.gaiapreschool@gmail.com?subject=Application%20-%20Team%20Gaia`

---

### PAGE 8 — CONTACT US (`/contact`)

SEO title: Contact Gaia Preschool & Childcare Center | RT Nagar, Bengaluru
Meta description: Contact Gaia Preschool & Childcare Center at #384, 4th Main, 2nd Block, RT Nagar, Bengaluru 560032. Call, WhatsApp or email us.
Keywords: Gaia Preschool contact, preschool RT Nagar, preschool Bangalore 560032

**Banner 1 – Get in Touch** (contact cards with doodle icons: phone, WhatsApp bubble, envelope, Instagram camera, Facebook)
Headline: **GET IN TOUCH**
Our Administrator is your first point of contact with the school.
- **Phone:** +91 73384 48349 (Administrator) or +91 99008 19963 (Director)
- **WhatsApp:** +91 73384 48349 → https://wa.me/917338448349
- **Email:** info.gaiapreschool@gmail.com
- **Instagram:** @gaiapreschool → https://instagram.com/gaiapreschool
- **Facebook:** @Gaiapreschool → https://facebook.com/Gaiapreschool

**Banner 2 – Visit Us** (address card + embedded Google Map, framed with a hand-drawn border and a doodle map pin)
Headline: **VISIT US**
Gaia Preschool & Childcare Center
#384, 4th Main, RT Nagar, 2nd Block
Bengaluru 560032
Embed Google Map: `https://www.google.com/maps?q=Gaia+Preschool+%23384+4th+Main+2nd+Block+RT+Nagar+Bengaluru+560032&output=embed` plus a "Get Directions" link.
Button: **Book a Guided School Tour** → /admissions#register

---

## 3. FOOTER (all pages)

Warm charcoal `#2E2E2E` or deep lime-dark background with cream text, a hand-drawn wavy top edge, and small doodle stars/hearts/hands scattered.

Left/centre: the poem in the **Caveat** script font, laid out as four little couplets (perhaps each with a tiny doodle: book, hands, music note, heart):
*One hundred stories to narrate...*
*One hundred hands to create*

*One hundred ways to move...*
*One hundred songs to groove*

*One hundred joys to share...*
*One hundred hearts that care*

*One hundred reasons to smile...*
*One hundred stars that shine*

Right: logo + contact block:
**Gaia Preschool & Childcare Center**
#384, 4th Main, 2nd Block, RT Nagar, Bengaluru 560032
+91 99008 19963 | +91 73384 48349
info.gaiapreschool@gmail.com | www.gaiapreschool.in

Plus quick links to all 8 pages, Instagram and Facebook icons, a "Book a Guided School Tour" button, and a bottom line: "© 2026 Gaia Preschool & Childcare Center. All rights reserved."

---

## 4. TECHNICAL REQUIREMENTS

- React + TypeScript + Tailwind + shadcn/ui, React Router with the routes above; scroll to top on route change; smooth scroll for in-page anchors.
- Build reusable components: `DoodleIcon` (SVG set), `HandDrawnArrow`, `WavyTimeline`, `HubSpokeInfographic`, `ScheduleFlow`, `BlobImage`, `RibbonTag`, `SectionBanner`, `CTAButton`.
- Store all page copy in a single `content.ts` file so text can be edited easily later.
- All images as placeholders in `/public/images/` with descriptive names (e.g. `hero-garden.jpg`, `art-courtyard-1.jpg`, `team-rekha.jpg`) and meaningful alt text; use soft lime/cream placeholder blocks with a doodle camera icon until real photos are uploaded.
- Per-page SEO via react-helmet-async; sitemap.xml and robots.txt for www.gaiapreschool.in.
- Lighthouse targets: Performance 90+, Accessibility 95+, SEO 100.
- Use British/Indian English spelling exactly as in the copy (programme, centre, neighbourhood, colour).

Start by building the design system, header, footer and the full Home page with the "Why Gaia?" hub-and-spoke infographic, then build all remaining pages with the complete copy above.
