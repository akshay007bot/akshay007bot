Build a cinematic, immersive, multi-page website for **LUKRIX**, the Progressive Psytrance music project of creator and entrepreneur **Chiranjivi Lucky**.

**The name:** LUKRIX is a fusion of **"Lucky"** and **"Matrix"**. It stands for the power to create your own reality through sound, energy and consciousness. The tagline is **BEND REALITY. BREAK LIMITS.**

**The big idea:** this is NOT a conventional DJ brochure site. It is one cinematic, scroll-led homepage that feels like **entering the LUKRIX universe**: darkness, a pulse, a portal of light, sacred geometry, cosmic horizons and a festival crowd under violet lasers. Supporting pages (Story, Music, Experiences, Connect) carry the same world.

Use ALL the copy below **exactly as written** (it is client-approved). Do not invent releases, events, numbers, press quotes, testimonials or streaming links. Where content isn't available yet, use the tasteful "coming soon" states described below. Never say music will heal, cure, treat or guarantee any mental state. Keep the language experiential.

---

## 1. VISUAL IDENTITY & DESIGN SYSTEM

### Reference artwork (the official LUKRIX poster). Recreate its mood:
A vertical poster. Top: a goddess-like face with closed eyes, glowing third-eye light on the forehead, skin covered in fine tribal/fractal patterns, flowing dreadlocks that turn into electric violet and orange light filaments. Behind her, a large sacred-geometry circle with a **full moon at the top and lunar phases (crescents) arcing around it**. Centre: a glowing violet **triangle (portal) containing a white trident symbol**, and the huge **chrome, angular, crystalline "LUKRIX" wordmark** with sharp blade-like extensions on the L and X. Under it: "BEND REALITY. BREAK LIMITS." in wide-tracked white caps, a thin line with a **small audio waveform** in the middle, and "PROGRESSIVE PSYTRANCE" in small wide-tracked caps between two hairlines. Bottom: a DJ seen **from behind, arms spread wide**, headphones on, a **violet trident on the back of his tank top**, standing at decks facing a huge festival crowd, a sacred-geometry stage and blue/violet laser beams fanning out.

Place the uploaded poster at `/public/images/lukrix-poster.jpg` and use it as the hero background on mobile and as the key art in the Invitation scene. Also crop it into: `hero-goddess.jpg` (top half), `dj-crowd.jpg` (bottom half). Use clearly labelled placeholders for anything not supplied.

### Colour palette (define as CSS variables + Tailwind theme tokens)
Brand colours from the brand document:
- **Midnight** `#100D1B`: primary background
- **Electric Violet** `#7652C8`: primary brand colour, buttons, glows, geometry lines
- **Ultraviolet Light** `#B69AFF`: highlights, hover states, links, light trails

Supporting colours (from the poster, use with restraint as neon accents):
- Deep Black `#06040C`: deepest sections, overlays
- Deep Blue `#1E2A78` / Laser Blue `#3FA9FF`: laser beams, cool gradients
- Chrome Silver `#D9DCE6` → `#8C90A3` gradient: the LUKRIX wordmark and premium headings
- Solar Amber `#FF9F45` → Gold `#FFC873`: tiny accents only (moon phases, third-eye glow, fractal sparks)
- Text: `#F3F0FF` body, `#A9A3C2` muted

Rule: mostly deep black + violet. Neon is an accent, never a wash. Keep WCAG AA contrast for all body text.

### Typography (Google Fonts)
- **Wordmark / display:** angular, futuristic display lettering. Use **"Orbitron" (800/900)** or **"Michroma"** for headlines; render the LUKRIX wordmark as an **SVG with a chrome gradient fill, a subtle violet outer glow and a faint crystalline facet texture**. Make it easy to replace with the final logo file at `/public/logo/lukrix-wordmark.svg`.
- **Wide caps for taglines and labels:** "Michroma" or "Orbitron" 500, letter-spacing 0.25–0.4em (like "PROGRESSIVE PSYTRANCE" on the poster).
- **Body:** **"Inter"** or **"Manrope"** (400/500), clean and highly readable, 17–18px, line-height 1.7.
- **Founder story quote/signature:** "Cormorant Garamond" italic, for the "— Chiranjivi Lucky" signature and pull quotes only.

### Logo system
- Primary: angular chrome **LUKRIX** wordmark.
- Symbol: the **trident inside a triangle** (portal mark). Use it for the favicon, the loader, the nav "home" mark, social avatars and the scroll-progress indicator.
- One-colour version: flat Ultraviolet `#B69AFF` or white for small applications and the footer.
- Keep the tagline separate from the core logo.

### Visual motifs (build as SVG/CSS/WebGL, reuse everywhere)
Portals (glowing triangle), sacred geometry (Flower of Life, Metatron's cube, concentric circles and line grids), fractals, light trails, cosmic horizons and starfields, lunar-phase arcs, and rhythmic **audio waveforms**. Section dividers are a thin hairline with a small animated waveform in the centre (like on the poster).

### Photography direction
Authentic artist portraits, creative-studio details (hands on a mixer, synth knobs, notebooks), atmospheric landscapes (mountains at dawn, desert night skies, ocean horizons), and live music moments. **Balance high-energy festival visuals with quiet, spacious, contemplative imagery.** Apply a subtle violet colour grade to all photos.

### Components
- **Primary button:** Electric Violet fill, white wide-tracked caps text, sharp/slightly chamfered corners (angular, matching the wordmark), violet outer glow; on hover the glow expands and a light sweep passes across.
- **Secondary button:** transparent with a 1px Ultraviolet border and chamfered corners; hover fills at 15% violet.
- **Cards:** glassmorphism (`backdrop-blur`, `bg-white/5`, 1px `#B69AFF33` border), thin sacred-geometry corner ornaments.
- **Header:** transparent over the hero, turning into a blurred dark bar on scroll. Left: trident-triangle symbol + LUKRIX wordmark. Nav: **LUKRIX | THE STORY | THE SOUND | EXPERIENCES | CONNECT**. Right: **LISTEN NOW** button. Mobile: full-screen menu with a slowly rotating sacred-geometry background and large stacked links.
- **Scroll progress:** a thin vertical waveform/line on the right edge with 7 dots marking the 7 homepage scenes (clickable, labelled on hover: Awakening, Philosophy, Story, Sound, Intention, Experience, Invitation).
- **Sound toggle:** a small waveform icon (bottom-left) for an optional ambient loop. **OFF by default. Never autoplay sound.**
- **Reduced-motion toggle:** in the footer and respects `prefers-reduced-motion`.

---

## 2. MOTION & EXPERIENCE (how it must feel)

- **Opening:** start in total darkness. A subtle pulse (a single breathing violet point of light, like a heartbeat) → light expands into the triangle portal → the trident appears → the chrome LUKRIX wordmark reveals slowly (facets catching light, a light sweep across the chrome) → tagline fades in letter by letter → button appears. Total ≤ 3.5s, skippable, shown once per session.
- **Hero environment:** a lightweight **Three.js / react-three-fiber** scene: a slowly rotating wireframe sacred-geometry sphere/portal, a drifting starfield, and soft volumetric violet light, with subtle parallax on mouse move / device tilt. Fall back to the static poster image on low-power devices, mobile data-saver or reduced motion.
- **Scroll:** **GSAP + ScrollTrigger + Lenis** smooth scroll. Smooth, restrained transitions; evolving geometric patterns morph between scenes (circle → triangle → Flower of Life → waveform) to connect each chapter.
- **Founder story:** slow the pace. Pin the section, reveal paragraphs one at a time, authentic photography, readable text, generous negative space, minimal effects.
- **Sound section:** waveform-inspired motion (animated SVG bars that respond to scroll, and to the audio when a preview is playing). Optional audio previews only on click.
- **Experience section:** high-impact performance imagery (DJ/crowd/lasers), laser-beam light sweeps, clear release and event links.
- **Closing:** everything resolves into a **luminous portal** (the triangle opens into light) with a simple invitation to listen or follow.
- **Micro-interactions:** custom cursor (small ring that becomes a glowing triangle over links), magnetic buttons, subtle hover glows. No cheap effects, no flashing (keep within photosensitivity safety limits).
- **Performance:** all essential content must be accessible and readable **without animation**. Lazy-load the 3D scene and heavy media, use AVIF/WebP, target Lighthouse Performance 85+ on mobile, Accessibility 95+, SEO 100.

---

## 3. PAGES & ROUTES

`/` Home (the 7-scene journey) · `/story` The Story · `/music` The Sound (releases & mixes) · `/experiences` Live performances & events · `/contact` Connect (bookings & collaborations)

Nav label → route: LUKRIX → `/`, THE STORY → `/story`, THE SOUND → `/music`, EXPERIENCES → `/experiences`, CONNECT → `/contact`.

Primary calls to action used site-wide: **LISTEN NOW** (→ `/music`) and **JOIN THE JOURNEY** (→ newsletter/follow modal, see Connect).

---

## 4. HOMEPAGE: THE 7 SCENES (copy verbatim)

SEO title: **LUKRIX | Progressive Psytrance by Chiranjivi Lucky**
Meta description: **Enter the world of LUKRIX — Progressive Psytrance with intention, energy and purpose. Discover the music and creative journey of Chiranjivi Lucky.**

### Scene 01: The Awakening (full-screen hero, 3D portal environment, goddess artwork faintly behind)
LUKRIX *(chrome wordmark, with the trident-in-triangle above it)*
**BEND REALITY. BREAK LIMITS.**
*(thin line with small waveform)* PROGRESSIVE PSYTRANCE
Music is more than sound. It is energy, emotion and movement — a gateway to a deeper experience of the moment.
Button: **ENTER THE EXPERIENCE** (smooth-scrolls to Scene 02)
Small line under the button: *Lucky + Matrix. Create your own reality through sound, energy and consciousness.*
Scroll cue: an animated thin line with "SCROLL" in wide caps.

### Scene 02: The Philosophy (dark, spacious; a slowly drawing Flower of Life behind; lines reveal one by one)
**WHAT IF MUSIC COULD CHANGE THE WAY YOU FEEL?**
What if a rhythm could take you somewhere words couldn't? What if a sound could help you let go, find your flow and reconnect with the moment?
We believe music can be more than entertainment. It can be an experience of release, discovery, connection and renewed energy.
LUKRIX is built around this belief. Every journey begins with intention. Every beat creates movement. Every experience leaves room for you to feel something of your own.

Then a **"Five Pillars"** module: five glowing points arranged on a pentagon / sacred-geometry figure, each expanding on hover/tap (horizontal scroll cards on mobile), each with a minimal line icon:
- **INTENTION**: Every composition begins with a purpose. *(icon: arrow into a point / target)*
- **FLOW**: Create space to be present and immersed in the moment. *(icon: wave)*
- **POSITIVITY**: Celebrate optimism, resilience and the energy to keep going. *(icon: rising sun)*
- **CONNECTION**: Bring people together through a shared experience of sound. *(icon: interlinked circles)*
- **EVOLUTION**: Keep exploring, creating and growing. *(icon: spiral)*

### Scene 03: The Human Behind the Sound (slow pace, pinned; artist portrait placeholder `artist-portrait.jpg` on one side, text on the other; minimal effects; a counter animation for "20" and "200+")
**20 YEARS OF CREATING. A LIFETIME OF EXPERIENCING.**
Two stat callouts: **20+** years of creativity · **200+** brands built across the globe

For over two decades, I have lived in the world of creativity. I've built brands, shaped identities, created stories and worked with businesses across the globe. More than 200 brands later, creativity has become more than my profession. It has become the way I understand the world.

I've been an entrepreneur for most of my life. And entrepreneurship teaches you things no classroom can. You experience the highs, face uncertainty, celebrate the wins, navigate setbacks and sometimes find yourself rebuilding when life doesn't go according to plan.

Through all these experiences, one thing has remained constant: my relationship with creativity.

And somewhere along that journey, music became something much more personal.

There were moments when I didn't have the answers. Moments when support was missing. Moments when I needed something to help me find balance, regain perspective and keep moving forward.

**Music was there.** *(isolate this line, large, centred, a beat of silence/space before and after)*

It helped me process emotions, face fears, find stability and reconnect with myself.

I've always had a passion for music, but life kept moving, businesses kept growing and the right moment never seemed to arrive.

**Until now.** *(isolate, large; the light brightens)*

LUKRIX is my next creative chapter — a journey into sound, rhythm, energy and human connection. I want to create music with intention: music that moves people, inspires them, brings them into the present moment and gives them space to experience their own version of freedom.

Because music isn't just something we listen to. Sometimes, it's something that brings us back to ourselves.

*— Chiranjivi Lucky* (signature style)
Link: **READ THE FULL STORY →** `/story`

### Scene 04: Enter the Flow State (the sound; full-width animated waveform, laser-blue + violet)
**ENTER THE FLOW STATE.**
Animate these five phrases one after another as the waveform builds (each tied to a rising part of the wave, ending on the "drop"):
Deep rolling basslines. · Hypnotic psychedelic atmospheres. · Progressive builds. · Powerful melodic moments. · Euphoric drops.
LUKRIX explores Progressive Psytrance through soundscapes that build anticipation, create movement and invite listeners to surrender to the rhythm.
**Not just tracks. Journeys with a beginning, a transformation and a feeling that stays with you.**
Visual: a 3-stage "journey" graphic along the waveform labelled **BEGINNING → TRANSFORMATION → THE FEELING THAT STAYS**.
Optional: a "Preview" play button (click to play a short teaser from `/public/audio/teaser.mp3` if present; hide the button if the file is missing). Never autoplay.
Button: **LISTEN NOW** → `/music`

### Scene 05: The Intention (calmer; cosmic horizon at dawn; amber/gold accents subtly enter)
**RAISE YOUR ENERGY. EXPAND YOUR EXPERIENCE.**
We want to create music that encourages people to move, feel, connect and explore.
Music that brings a smile to someone's face. Music that makes someone pause their worries for a moment. Music that inspires someone to get back up, keep trying and experience life with renewed energy.
We don't claim to have all the answers. We simply believe that intentional creativity and music can make a meaningful difference in how we experience the world.
**Feel the music. Find your frequency.**
A slow marquee (ticker) of the approved phrases, separated by small trident/triangle glyphs:
Music with intention. Energy with purpose. ✦ Find your frequency. ✦ Enter the flow. ✦ Feel more. Fear less. ✦ Sound that moves something within. ✦ Create energy. Share energy. ✦ Not just a sound. A state of being.

### Scene 06: The Experience (high-impact DJ/crowd/lasers imagery from the poster's bottom half)
**LIVE. RELEASES. JOURNEYS.**
From intimate listening moments to immersive festival environments, LUKRIX is about creating a connection between sound, space and people.
Every set is an opportunity to explore energy, movement and emotion. Every release is another chapter in the journey.
Five modules as a tabbed / bento-grid layout, each linking to the relevant page:
- **Latest Releases** → `/music#releases`
- **DJ Sets & Mixes** → `/music#mixes`
- **Live Performances** → `/experiences#live`
- **Upcoming Events** → `/experiences#events`
- **Collaborations** → `/contact#collaborations`
Each module shows the latest item from the data source (see Section 6). If empty, show the elegant empty state: a pulsing portal icon + **"The first chapter is loading. Join the journey to hear it first."** + a **JOIN THE JOURNEY** button.

### Scene 07: The Invitation (everything resolves into a luminous portal; the poster's goddess and moon-phase arc glow behind)
**YOUR ENERGY. YOUR JOURNEY. YOUR FREQUENCY.**
The world is constantly moving. Take a moment. Feel the rhythm. Find your flow.
**Welcome to LUKRIX.**
**BEND REALITY. BREAK LIMITS.**
Buttons: **LISTEN NOW** | **JOIN THE JOURNEY**
Social icon row (links from the settings file; hide any that are empty): Spotify, SoundCloud, Apple Music, Beatport, YouTube, Instagram.

---

## 5. SUPPORTING PAGES

### `/story`: THE STORY
SEO title: The Story | LUKRIX by Chiranjivi Lucky
Meta description: The story behind LUKRIX — how two decades of creativity and a deeply personal relationship with music became a new chapter in Progressive Psytrance.
- **Hero:** artist portrait (placeholder), headline **THE STORY BEHIND LUKRIX**, subline *Music with intention. Energy with purpose.*
- **The name:** headline **LUCKY + MATRIX = LUKRIX**. Text: *LUKRIX is a fusion of Lucky and Matrix, representing the power to create your own reality through sound, energy and consciousness.* Visual: the two words animate and merge into the chrome wordmark.
- **The brand in one sentence:** *LUKRIX is the Progressive Psytrance project of creator and entrepreneur Chiranjivi Lucky — a musical expression of resilience, creativity and the belief that intentional sound can create powerful human experiences.*
- **The central idea:** LUKRIX is not simply a DJ identity. It is a creative project built around the transformative role music has played in Lucky's life, and his desire to create music that helps people feel more alive, present, connected and open to possibility.
- **The full founder story:** the complete Scene 03 text, laid out as a long-form, beautifully typeset editorial piece with pull quotes ("Music was there." / "Until now." / "Sometimes, it's something that brings us back to ourselves.") and space for 2–3 studio/landscape photos.
- **Artist bio** (also offered as a "Copy bio" button and a downloadable press-kit placeholder):
LUKRIX is the Progressive Psytrance project of Chiranjivi Lucky, a creator and entrepreneur with more than 20 years of experience in branding, design and creative marketing. Having built over 200 brands around the world, Lucky now brings that creative instinct into music.
After experiencing how music helped him navigate uncertainty, overcome fears and find balance through life's changing seasons, he is beginning a new chapter: creating intentional musical journeys that inspire movement, connection, positivity and flow.
LUKRIX brings together powerful progressive energy, hypnotic atmospheres and a human purpose — to make music that is not only heard, but deeply felt.
- **Brand promise:** *Create immersive musical journeys that invite people to move, release, reconnect and discover their own state of flow.*
- **The five pillars** (same as Scene 02).
- CTA: **LISTEN NOW** | **JOIN THE JOURNEY**

### `/music`: THE SOUND
SEO title: Music | LUKRIX Progressive Psytrance Releases & DJ Mixes
Meta description: Listen to LUKRIX — Progressive Psytrance releases, DJ sets and mixes. Deep rolling basslines, hypnotic atmospheres and euphoric journeys.
- **Hero:** **ENTER THE FLOW STATE.** + the Scene 04 copy + animated waveform.
- **#releases: Latest Releases:** grid of release cards (cover art, title, release date, type: Single/EP/Remix, BPM and key optional) with streaming links and an embedded player (Spotify / SoundCloud embed URL field). Clicking a card opens a detail drawer.
- **#mixes: DJ Sets & Mixes:** list of mixes with SoundCloud/Mixcloud/YouTube embeds, duration and a short description.
- **Custom mini audio player** (sticky at the bottom once started) with a live waveform visualiser for any self-hosted preview MP3s. Never autoplays.
- Empty state (when there is no content yet): **"Not just tracks. Journeys. The first release is on its way."** + JOIN THE JOURNEY.
- Streaming profile buttons (hidden when no link).

### `/experiences`: EXPERIENCES
SEO title: Experiences | LUKRIX Live Performances & Events
Meta description: LUKRIX live — immersive Progressive Psytrance sets, from intimate listening moments to festival environments. See upcoming events and past performances.
- **Hero:** **LIVE. RELEASES. JOURNEYS.** + Scene 06 copy, festival laser imagery.
- **#events: Upcoming Events:** list with date (big numerals), event name, venue, city, country, ticket link button, "Add to calendar" (.ics). Past events move automatically to an archive section.
- **#live: Live Performances:** media gallery (photos + video embeds) with a lightbox.
- Empty state: **"Every set is an opportunity to explore energy, movement and emotion. The first dates will be announced soon."** + JOIN THE JOURNEY.
- CTA strip: **Bring LUKRIX to your stage.** → **BOOK LUKRIX** (→ `/contact#bookings`)

### `/contact`: CONNECT
SEO title: Connect | LUKRIX Bookings & Collaborations
Meta description: Bookings, collaborations and press for LUKRIX, the Progressive Psytrance project of Chiranjivi Lucky.
- **Hero:** **CREATE ENERGY. SHARE ENERGY.** Subline: *For bookings, collaborations and press, reach out below.*
- **#bookings / #collaborations: Contact form** (react-hook-form + zod): Name, Email, Phone (optional), Enquiry type (Booking / Collaboration / Press / Other), Event or project name, Date (optional), City / Country, Message. Honeypot spam protection. Save to a Lovable Cloud/Supabase table `enquiries` and show a success state: **"Your message has entered the flow. We'll be in touch soon."**
- **JOIN THE JOURNEY:** newsletter signup (Name, Email, City) saving to table `journey_members`, with the line **"Find your frequency. Be the first to hear new releases, mixes and events."** Success: **"Welcome to LUKRIX."** The same signup opens as a modal from every JOIN THE JOURNEY button site-wide.
- Booking email and social links (from settings; hidden when empty).

---

## 6. CONTENT MANAGEMENT (so the client can add content later)

- Put all copy in `src/content/site.ts`.
- Create a `settings` source with: booking email, Instagram, Spotify, SoundCloud, Apple Music, Beatport, YouTube, Mixcloud URLs. Any empty value hides its button/icon automatically.
- Create Supabase tables `releases`, `mixes`, `events`, `performances` (media) with sensible fields, plus a simple password-protected `/admin` page (Supabase Auth, single admin) to add, edit and delete releases, mixes, events and gallery items and to view enquiries and journey members. Upload cover art and photos to Supabase Storage.
- Seed NO fake data. Every module must show its designed empty state until real content is added.

---

## 7. FOOTER (all pages)

Deep black with a faint sacred-geometry pattern and a thin waveform line at the top.
- Trident-in-triangle symbol + one-colour LUKRIX wordmark
- **BEND REALITY. BREAK LIMITS.** and *Music with intention. Energy with purpose.*
- Nav links: LUKRIX · THE STORY · THE SOUND · EXPERIENCES · CONNECT
- Social icons (hidden when empty) and the booking email
- Mini JOIN THE JOURNEY email field
- Reduced-motion toggle and sound toggle
- © 2026 LUKRIX. A musical universe by Chiranjivi Lucky.

---

## 8. BRAND VOICE RULES (apply to any microcopy you write: buttons, empty states, errors, 404, alt text)

- Confident, not arrogant. Positive, not preachy. Philosophical, but grounded. Energetic, but never chaotic. Human, honest and emotionally resonant.
- Reuse the approved phrases: Music with intention. Energy with purpose. / Find your frequency. / Enter the flow. / Feel more. Fear less. / Sound that moves something within. / Create energy. Share energy. / Not just a sound. A state of being.
- **Never** claim the music heals, cures, treats or guarantees a mental state. Use experiential words: support, inspire, encourage, help process emotions, create moments of connection.
- **404 page:** a drifting portal in the void. **"Lost between frequencies."** Button: **RETURN TO THE FLOW** → `/`.

---

## 9. TECHNICAL REQUIREMENTS

- React + TypeScript + Tailwind + shadcn/ui, React Router, Framer Motion for UI micro-animations, **GSAP + ScrollTrigger** for scroll choreography, **Lenis** for smooth scroll, **three / @react-three/fiber / @react-three/drei** used selectively for the hero portal and the closing portal only.
- Fully responsive and mobile-first (most visitors come from Instagram on phones). Optimise all scenes for 390px width. On mobile, simplify the 3D to the static poster with CSS glow/particle effects.
- Accessible: semantic landmarks, visible focus states, alt text, keyboard-navigable pillars/tabs, all text readable without animation, a reduced-motion mode, no flashing above 3 Hz.
- SEO: per-page titles and meta descriptions as above (react-helmet-async), Open Graph/Twitter cards using the poster artwork, `MusicGroup` / `Person` JSON-LD (name LUKRIX, member Chiranjivi Lucky, genre "Progressive Psytrance"), sitemap.xml, robots.txt.
- Favicon and app icon: trident inside a violet triangle on Midnight `#100D1B`.
- Performance: compress media, lazy-load below-the-fold content, code-split the 3D scene, preload the display font.

Start with the design system, the opening loader, the header/footer and the complete 7-scene homepage. Then build Story, Music, Experiences, Connect, the admin and the content tables.
