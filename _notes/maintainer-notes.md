# Maintainer notes

Short reference for anyone working on the site (people or AI). Update it whenever you change something it describes.
Last updated: 2026-12-18

## Where to look for X
- Rules and how it's built: `CLAUDE.md` (read first). Typing conventions for posts: `README.md` > Auto-format / Article parts.
- CMS forms, sidebar groups, cheat sheet: `.pages.yml`. Validator: `_scripts/check_content.rb`.
- Post page, code Copy button, auto_format script: `_layouts/post.html`. Article parts: `_includes/article/`.
- Blog list/search: `blog/index.html`. Portfolio: `portfolio.html`, `_data/projects.yml`, `_includes/project-card.html`.
- About/headline: `_data/profile.yml`. Radio: `radio/index.html`, `_data/radio.yml`, `_scripts/radio_intake.py`.
- Post metadata/covers robot: `_scripts/post_helper.py`, `_data/covers.yml`. Styles: `_tailwind/input.css` (never edit `assets/css/site.css`). Voice: `_notes/voice-guide.md`.
- Ignore: `_site/`, `node_modules/`, binaries in `assets/`. The Map table below has the rest.
## Map
| Path | What |
|---|---|
| `index.html` | Landing page with a dark glass card and pill nav (`bare: true`). The "Latest" link comes from `site.posts.first`. |
| `blog/index.html` | Article grid, 6 per page. Search covers ALL posts using inline JSON (`#all-posts`). |
| `portfolio.html` | Filter control, plus a loop over `_data/projects.yml` → `_includes/project-card.html`. |
| `about.html` | Built entirely from `_data/profile.yml`. |
| `contact.html`, `404.html` | Static pages on the default layout. |
| `_layouts/default.html` | The only real layout. `post.html` sits on top of it. |
| `_includes/head.html` | `{% seo %}`, feed meta, fonts, `assets/css/site.css`, dark-mode boot script, GA4 (production only). |
| `_tailwind/input.css`, `tailwind.config.js` | Source of `assets/css/site.css`: color tokens, dark-mode remaps, iOS switch. `npm run css`; CI rebuilds on push (`css.yml`). |
| `radio/index.html`, `_data/radio.yml`, `assets/radio/` | Chillout FM: 5 themed stations, iPod UI, mp3 playback. |
| `_includes/project-card.html` | One card per `style`: huggingface, app, neon, pixel, sms, plugin, map, plain. |
| `_includes/pixel-potion.svg` | Pixel art used by the `pixel` style. |
| `assets/css/syntax.css` | Code highlighting (`rougify style monokai.sublime`). |
| `assets/projects/` | Project icons (Rooted Remedies icon taken from the app's Play Store icon). |
| `assets/projects/screenshots/` | Auto-detected by `project-card.html` via `site.static_files` + `p.name \| slugify`. No YAML field. |
| `.pages.yml` | Pages CMS forms (no-code editing). Posts: owner writes title + body only; the rest is "Automatic". |
| `_scripts/post_helper.py`, `.github/workflows/post-helper.yml` | Post helper: fills empty description/category/tags/related/date, picks a cover from the cover library `_data/covers.yml` + `assets/covers/` (AI matches by meaning in the same call as the metadata; no AI = topic-word overlap minus usage), prepares new library photos (16:9, max 1600px, .webp twin), YouTube link line → embed. No live photo search (removed 2026-12-09 after it put a posed-people stock photo on a test post). `GEMINI_API_KEY` = optional backup AI. Main AI = GitHub Models via `GITHUB_TOKEN` (`models: read`). |
| `_scripts/radio_intake.py`, `.github/workflows/radio-intake.yml` | On push to `_data/radio.yml` / `assets/radio/`: any track file not yet "ready" (an mp3 with comment tag `chillout-fm-ready`) → ffmpeg mp3 (192k, loudnorm -14 LUFS) named after the title, original deleted; file stored as `/assets/radio/x.mp3` (a bare name showed red in Pages CMS); YouTube link → id; accent Coming soon. ↔ Always on. ruamel keeps comments. Idempotent. |
| `_includes/article/*`, `enrich_post.py` | Article parts: `callout`, `figure`, `chart` (CSS bars), `details` includes + `styles.css` (included in `post.html`); code Copy button/language label is JS at the end of `post.html`. Pasted from README > Article parts (`preserve` in `.pages.yml` keeps `{% %}`). Keep include output unindented (kramdown turns 4 spaces into code). `_scripts/enrich_post.py` = optional local Gemini formatting suggestions (read-only). Front matter `auto_format: true` (CMS switch, default on for new posts, NOT set on old posts) enables a one-shot script in `post.html` that converts Note:/Tip:/Warning:, image+italic caption, Chart:, More:, and strict SQL/Python paragraphs into the same parts (rules = README > Auto-format; cheat sheet also in the posts collection description in `.pages.yml`; keep all three in sync). Tests: unpublished `2026-12-18-auto-format-test.md`. Demo: unpublished `2026-12-18-article-components-demo.md`. |
| `_layouts/post.html` auto-format guard | Script only renders when `auto_format: true` AND post date >= 2026-12-18, so older posts stay untouched even if the CMS saves the switch on. |
| `_scripts/check_content.rb` | Content validator, run by CI. |
| `.github/workflows/site-check.yml` | CI: validator, build, html-proofer (monthly run also checks external links). |
| `_notes/` | These notes, `ui-roadmap.md`, `writing-checklist.md` (AI-pattern review of posts), `post-template.md`. |

`_site/` is build output. It's git-ignored and no longer committed.

## How it works
- **SEO:** jekyll-seo-tag gives title, description, canonical URL, Open Graph, Twitter cards and JSON-LD.
  - The site title is "William Golovlev" and the tagline is "AI Engineer".
  - Pages without an `image:` fall back to `/assets/will.png`. `post.html` hides the hero when the image is that default.
  - Sitemap and robots.txt come from jekyll-sitemap; RSS from jekyll-feed.
- **URLs:** posts live at `/blog/:title/`, set via `defaults` (posts only). The old `/:category/:yyyy/:mm/:dd/:slug.html` URLs redirect through `redirect_from` (jekyll-redirect-from).
- **Dates:** `timezone: America/Los_Angeles` is set. Use noon times so a date never shifts a day.
- **Analytics:** GA4 `G-ZX2FEFY8V7`, production builds only. Before 2026-12-04 it was configured but never loaded, so there's no history before then.
- **Mobile menu:** in `nav.html`. Escape closes it, and focus moves to the close button.

## Known issues / watch-outs
1. `assets/css/site.css` is generated. If a new class doesn't style, it wasn't rebuilt yet: run `npm run css`, or wait for the "Rebuild CSS" Action. Content globs are in `tailwind.config.js`; classes built from Liquid strings must appear literally somewhere in those files.
2. **html-proofer can't run on Windows** (ethon/libcurl). Use CI, or WSL.
3. **Resume PDF is behind the site.** It still says "Software Developer (Machine Learning), April 2024 – Present". Update it to the AI Development Specialist role.
4. The About page highlights come from the resume (2026-12-04). The old site had made-up generic bullets (e.g. "30% query speedup", "payment processing") and listed the Nuubi title as "Backend Developer Intern" instead of "AI Engineer Intern". Don't bring those back.
5. Certifications have no `credential_url` yet. Add Credly/AWS links so the "Verify" button shows.
6. Hugging Face Spaces go to sleep. The monthly CI check only flags 4xx errors, so a sleeping Space won't show as failing.
7. The ML basics series (tensors → loss → radio-knobs → gradients → NN from scratch) overlaps: radio-knobs already covers the gradient step and the full loop. A content decision for the owner.

8. **Screenshots in this folder by Claude (2026-12-04):** fitxai and rooted-remedies (the website, not the app). FitXAI was captured by clicking "Generate Workout Plan" with the app's "store my data anonymously" box ticked, so FitXAI's data store probably has one test entry.
9. **Hugging Face demos.**
   - Seed Oils RAG: the owner says it works. Headless tests (2026-12-04) got "outside the technical scope" even for in-library questions. `seedoils-RAG/app.py` (~lines 59–75) returns that same message for *any* exception and for empty results, so real errors are hidden. Log the exception there before trusting the refusal. Note: the resume says it deliberately declines anything the indexed studies don't support (similarity gating), so strict refusals may be by design.
   - XAI Doc Assistant: needs more CPU than the free tier. The card shows `offline_note` instead of a live pill.
   - SynthZam was replaced by **Mixpath** (2026-12-04), rebuilt in `../trance_auditor/mixpath/` (own repo, not public yet, so no `source`). Live at mixpath.vercel.app. Screenshot `mixpath.webp` is the repo's `docs/screenshot.png`, cropped to 16:10. Card facts (14 → 0 key clashes, in-browser WASM, annealing) come from its README.
10. **SMS Event Planner** has no public demo or code (owner's choice): `url` left empty, card opens the write-up. Its thread (`_includes/sms-thread.html`) and post copy use the bot's real reply strings from the private repo `agent.py`; if the bot's wording changes, update both. Article image `assets/blog-images/23.png` has its headline ("Plan the event in the group text."); used for social/link previews only. The Articles page uses the wordless `thumb:` `23-thumb.png` (the card title is written over it). Source: abstract phone + blank bubbles, rendered from HTML with headless Chrome at 1200x630 (not kept). Inside the post, `_layouts/post.html` shows the portfolio card's thread art instead (for projects with card style `sms`); CSS shared via `_includes/sms-styles.css`, included by `portfolio.html` and `post.html`.
11. **Moonlick: released 2026-12-04.** Repo github.com/william-golovlev/Moonlick (AGPL-3.0, source public). Release "Moonlick v0.1.0" has tag `Update` (odd name, works; `releases/latest` resolves). Card `url` = releases/latest, `source` = repo, `writeup` /blog/moonlick/. Bugs go to GitHub Issues (post links there; no download/mailto buttons, the card's "Try it" is the download). Unverified by us: drag-to-DAW, offline preview sounds (see `../Moonlick/release/RELEASE_STEPS.md`). Its UI is `../Moonlick/design/mockup.html` running in WebView2, so captures of the real app match the mockup. v0.2.0 (2026-12-05) colors the UI per genre; the hero is a real capture of the standalone (`build/Moonlick_artefacts/Release/Standalone/Moonlick.exe`, Psychill selected) with its Windows title bar.
12. **TasteMap** (added 2026-12-05): movie/TV/anime recommender, `../Movie Recommendations/`. Live at movietastes.williamgolovlev.workers.dev; repo william-golovlev/MovieTastes is private (no `source`). `map` card style (`.tm-*` in `portfolio.html`), icon `assets/projects/tastemap.svg` = the app's `app/icons/icon.svg`. Screenshot `tastemap.webp` = real phone capture (390x844 @2x) after picking 10 favorites on first run. Card facts come from `docs/ARTICLE-NOTES.md`. No write-up yet: the owner wants any post dated a different week from the others so the blog doesn't look mass-produced.
13. **Performance (slow-CPU owner PC, 2026-12-06).** Rules: no hover lift/zoom on cards (hover = title underline only), no `backdrop-filter` on things that scroll or sit over animation, radio page scene is a still (`.scene * { animation: none }`), radio visualizer does no work while paused and reads `--viz` once per station. Also (round 2, same day): nav has no blur (solid `bg-white/90`); looping card art (`.pcard`, `.sms-banner`, `.post-tile`) pauses off screen (`.offscreen`, script in `_layouts/default.html`); iPod screen scenes pause unless playing; footer "Less motion" switch (`html.calm`, localStorage `motion`); icon font is a subset (`icon_list` in `head.html`, profile.yml link icons auto-added; `check_content.rb` errors on an icon missing from the list); blog images have `.webp` twins (`_scripts/webp.py`, used via `_includes/webp.html` on the Articles page and post headers; link previews keep the PNG; a new PNG without a twin still works, just bigger).

14. **Post helper / radio intake (2026-12-09), unverified on GitHub until the first real run:**
    - GitHub Models on the Actions token (`permissions: models: read`, model `openai/gpt-4.1-mini`, override with env `POST_HELPER_MODEL`). If it's unavailable the script tries `GEMINI_API_KEY`, then falls back to no AI (description = first paragraph, cover = top search result, no category/tags).
    - Pages CMS may write empty strings for fields left blank. An empty `date:` makes Jekyll fail that one build; the helper's commit a minute later fixes it (the live site keeps the previous build meanwhile).
    - Commits made with `GITHUB_TOKEN` don't trigger other workflows; GitHub Pages still rebuilds (as with the CSS robot's commits).
    - Helper only touches posts with an empty required field, `new_cover: true`, or a bare YouTube line. `related: []` means "asked, none fit" (not asked again). Covers are copied from the library entry: `image`, `image_alt`, `image_credit(_url)`, `image_site(_url)`, optional `image_license(_url)`, and `cover_source: library:<id>` (used to count reuse). Library seeded with 40 CC0 StockSnap photos, chosen by hand from contact sheets (rules: objects/places, no people as subject, no text, nothing dated).
    - AI failures print `::warning` annotations (readable on the public run page without signing in).
    - Validator: missing date/description/image/category on a post is now a warning (the helper fills them), not an error.

## Changelog
- 2026-12-09 (32)
  - Radio in Pages CMS is one entry ("Radio"): add songs by uploading in a station's track list. Removed the separate "add a song" form, `_radio_inbox/` and `assets/radio-inbox/`. Existing `seaside-chillin.mp3` tagged ready (stream copy, no re-encode).
  - Landing "Latest" link restyled grayscale (was a green pill).
- 2026-12-09 (31)
  - Covers come only from the hand-reviewed cover library (`_data/covers.yml`, `assets/covers/`, Pages CMS "Cover library"). Live stock search (Pexels/Openverse/Unsplash) removed: it picked an off-topic, dated photo when the AI step failed. Caption shows credit with or without a source site.
- 2026-12-09 (30)
  - Pages CMS reworked: posts are title + body; other fields marked Automatic; `published` (draft switch) and `new_cover` added. New "Radio: add a song" collection; radio settings form says drag to reorder.
  - Post helper and Radio intake Actions + scripts (see Map, issue 14). `css.yml` push now rebases and retries (three robots can commit at once).
  - `post.html`: cover `image_alt`, photo credit caption (`image_credit`, `image_credit_url`), "Keep reading" cards from `related:` (compact rows on phones). `webp.html` also swaps `.jpg`/`.jpeg` covers for their `.webp` twins. `assets/radio-inbox` excluded from the build.
- 2026-12-07 (29)
  - Posts rewritten in William's voice. `2025-08-18-ai-danger.md` is his own text (the reference); `_notes/voice-guide.md` lists his habits and the rules (no invented anecdotes, no em dashes). `writing-checklist.md` defers to it.
- 2026-12-06 (28)
  - Radio visualizer: bars ease toward the audio level (fast up ~45ms, slow down ~160ms, frame-rate independent) and peak caps hold ~280ms then fall with gravity (`cur/peak/hold/fall` arrays in `draw()`). Tunables are those numbers.
- 2026-12-06 (27)
  - Radio: no float-up animation on load (`.rise`, `.dir`); everything appears in place.
- 2026-12-06 (26)
  - Nav fully solid (`bg-white`; /90 read as too see-through).
  - Card art never loops: SMS thread plays once (6.5s) and keeps the full thread; Moonlick playhead sweeps once; pulses/typing dots/waves run 2-3 times then rest. Owner rule: an animation ends on its final frame, not the first.
- 2026-12-06 (25) (owner OK'd; revert this commit if disliked, round 24 is separate)
  - Nav blur removed; off-screen card animations pause; iPod screen still when not playing; footer "Less motion" switch; HF ring shows filled when animations are off.
  - Icon font subset via `icon_names` (~1 MB → ~10 KB); validator checks icon names.
  - WebP twins for blog images (`_scripts/webp.py`, `_includes/webp.html`); all blog images ~7.2 MB as PNG → ~1.7 MB as WebP.
- 2026-12-06 (24)
  - New optional post field `thumb:` (Articles page picture; `image:` stays the link-preview/header image). Added to `blog/index.html`, `.pages.yml`, `check_content.rb`, README. SMS Event Planner uses wordless `23-thumb.png`.
  - Perf: portfolio + article cards no longer lift/zoom/animate on hover (title underlines instead); `.pcard` backdrop blur removed (it was over a plain background); GET pill hover scale removed.
  - Radio: full-page scene frozen (iPod screen still animated); visualizer loop idles when paused and no longer calls `getComputedStyle` every frame.
- 2026-12-05 (23)
  - SMS Event Planner post page: the top image is now its portfolio tile (Event Bot thread); the worded `23.png` stays as the preview on the blog page and in link previews.
  - `23.png` restored to the worded version (the wordless one lost its text); `_notes/sms-banner.html` (wordless source) removed.
  - `.sms-*` CSS moved out of `portfolio.html` into `_includes/sms-styles.css` so the hero can share it.
- 2026-12-05 (22)
  - Moonlick hero `24.png` rebuilt from a real capture of v0.2.0 (real Windows title bar; the old one had a made-up Mac title bar).
  - SMS Event Planner thumbnail `23.png` re-rendered with no words (its headline clashed with the hero/post title). Source `_notes/sms-banner.html`.
  - Blog hero pill: "Pinned" only (no category); unpinned fallback still shows "New · category".
  - New project TasteMap: new `map` card style, featured. Order: Rooted Remedies (F), SMS, Moonlick, TasteMap (F), Mixpath, Seed Oils RAG, SpellCombo (F), FitXAI, XAI Doc Assistant (2 half cards between featured ones). Validator now warns above 3 featured (was 2). `map` added to `check_content.rb`, `.pages.yml`, README.
- 2026-12-04 (21)
  - Moonlick hero `assets/blog-images/24.png` rebuilt at 1600x900 (= the post's 16:9 frame): full UI from `../Moonlick/docs/screenshot.png` inside a window frame on a gradient, so crops/rounded corners only hit the frame.
  - "WilliamTrillion" removed (owner: temporary YouTube handle, not his name). Radio artist is now William Golovlev (`_data/radio.yml`, page title/description, manifest); `artist_url` still points at the YouTube channel.
  - Posts: no author name in the byline or "Written by" in the end card (owner: the nav already shows his name). SEO author unchanged.
  - SEO: `_includes/person-schema.html` (ProfilePage + Person JSON-LD: role, company, photo, sameAs profiles, skills) on `/` and `/about.html`, all from `_config.yml` + `_data/profile.yml`. Portfolio meta description updated. Fixed `profile.yml` skill "Vector search (ChromaDB, Pinecone)" being split at its comma (needs quotes in a [ ] list).
  - Moonlick hero enlarged (window ~85% of the frame).
- 2026-12-04 (20)
  - Blog hero is now a pinned post: front matter `pinned: true` (CMS toggle), push_pin icon + "Pinned"; falls back to newest ("New"). Hero post is skipped in the grid. Validator warns if more than one is pinned. Pinned now: SMS Event Planner.
  - Moonlick post expanded (dataset choice, Markov model as a tiny language model, generate-and-verify, MIR chord/key finding). Source: `../Moonlick/TECH.md` (owner's notes for write-ups). Build credit: owner led; AI coding agents used for implementation (owner asked: factual, professional, no bold tool name).
  - SMS Event Planner post date set to 2026-11-29 in front matter (file name kept, URL unchanged).
  - Card order: Moonlick and Mixpath swapped. "Case study" link: only the text underlines on hover, not the eye icon.
- 2026-12-04 (19)
  - Radio desktop (>=1024px): iPod left, station directory right (`.dir` in `radio/index.html`, SomaFM-style list: 58px swatch, name, subtitle + headline, "ON AIR"). Panel height = iPod height (JS `fit()`); stations scroll inside it, tracklist takes the rest (min 150px) and scrolls; playing station scrolled into view (`showOn()`). No page scroll down to 1280x720 (short screens hide `#hint`, shrink the wheel). Below 1024px `.dir` is `display: contents` and CSS `order` keeps the old stack.
  - Easter egg: footer "view as plain text" (desktop only) toggles `body.textmode`, an old-web netlabel look for the panel; saved in localStorage `radio-textmode`.
  - Header: more space between Back and the title (smaller title on phones so 360px does not truncate).
  - Moonlick live: links point at the real repo, `source` link added, post says the source is open (AGPL-3.0).
- 2026-12-04 (18)
  - Moonlick release prep: card switched from `status` to `url` (GitHub releases) + `writeup`; post `_posts/2026-12-04-moonlick.md` with Download and "Report a bug" (mailto williamgolovlev@gmail.com, pre-filled ticket) buttons; hero `24.png` (the plugin UI). No `moonlick.webp` screenshot on purpose: it would repeat the hero in the post's project box.
- 2026-12-04 (17)
  - Moonlick (audio plugin, not compiled yet) added as a foundation: `plugin` card style, art in `_includes/moonlick-scene.html` (genre names/colors and Fraunces font from `../Moonlick/design/mockup.html`), CSS `.ml-*` + Fraunces `<link>` in `portfolio.html`.
  - New optional `status` field: pill on the card; with no url/writeup the card says "Coming soon" and isn't a link. Added to validator, `.pages.yml`, README.
  - Card text is one system: titles, chips, tags and the Try it / Case study row use the same font and size on every card (neon lost its mono/uppercase, Moonlick its serif title). Style comes from color and art, not fonts.
  - Order: Rooted Remedies, SMS Event Planner, Mixpath, SpellCombo, Moonlick, Seed Oils RAG, FitXAI, XAI Doc Assistant (6 half cards, even).
- 2026-12-04 (16)
  - SynthZam → Mixpath (same `neon` card, accent `#46d9b0` from Mixpath's own CSS, new copy/tags/screenshot; `synthzam.webp` deleted). Category now `apps` only (no ML model in it).
  - Portfolio order for variety: Rooted Remedies, SMS Event Planner, Mixpath, SpellCombo, Seed Oils RAG, FitXAI, XAI Doc Assistant.
- 2026-12-04 (15)
  - New project SMS Event Planner: `sms` card style (green text thread on loop, CSS `.sms-*` in `portfolio.html`, markup `_includes/sms-thread.html`), case study `_posts/2026-12-04-sms-event-planner.md`, hero `assets/blog-images/23.png`.
  - Cards without `url` open `writeup` and say "Read case study" (`project-card.html`); validator needs `url` or `writeup`; `.pages.yml` Link no longer required; `post.html` hides the project box when there's no screenshot and no url.
  - `sms` added to `check_content.rb`, `.pages.yml`, README table. SynthZam moved after SpellCombo.
- 2026-12-04 (14)
  - Articles header icon (`will.png`, right of the title) removed from `blog/index.html`.
  - Radio volume: wheel ring replaced by a classic iPod on-screen bar (`.vol-hud` inside `#screen`, silver panel + glossy aqua fill, width from `--volw` set in `paintVol()`), slides up while spinning. Volume UI off on all touch devices (`noVol` = iOS or `pointer: coarse`, body class `novol`).
- 2026-12-04 (13)
  - Radio volume UI: slider row under the wheel and top HUD removed. A glowing segmented ring around the click wheel (`.wheel-ring`, fill from `--vol` set in `paintVol()`) lights up while you spin, dim on hover. Status-bar `80%` is a button: tap to mute/unmute. Ring and % hidden on iPhone (page volume is read-only).
- 2026-12-04 (12)
  - Radio: iPod status bar shows a live volume readout (speaker icon + `80%`, "Mute" in red at 0, painted in `paintVol()`; bars looked like a signal meter). Battery icon removed (the % read as battery level) instead of the play/pause icon, which was inverted (showed play while playing).
- 2026-12-04 (11)
  - Footer cut to one line: copyright, RSS, Eneko Iriso icon credit. Rule: nothing the nav or Contact already has.
  - Articles header icon: Eneko icon (`will.png`, same as landing), not the headshot; no longer a duplicate About link.
  - About: Email chip removed (it's on Contact). Portfolio CTA: Resume button removed (About has it).
- 2026-12-04 (10)
  - Radio volume: always-visible slider + mute button under the wheel; "Muted" badge on the iPod screen, dimmed visualizer, status/island say muted. Play while muted restores the last volume. Wheel drag is left-button/touch only (right-drag used to change volume). iPhone hides the slider (page volume is read-only there).
  - About: music card moved above the resume, so Resume stays last (every Resume button jumps to `#resume`).
- 2026-12-04 (9)
  - Resume buttons (About, footer, portfolio) go to `/about.html#resume` (in-page viewer + download) instead of opening the PDF in a new tab. Profile link url `#resume` is used as-is.
  - Blog index: "Read" pills are real links (`relative z-10`); hero card is `isolate` with `-z-10` image/overlay so its title link covers the whole card. Before, the pill sat above the stretched link and swallowed clicks.
  - Radio: iPod screen has its own scenes (`{% capture screens %}`, `.sc-<id>`), not a copy of the page background. Mini player via Document Picture-in-Picture (moves `#screen` into the PiP window; `$()`/`all()` look in both documents; one rAF loop via `restartLoop`). Installable: `radio/manifest.webmanifest`, icons in `assets/icons/`, head.html reads `manifest`, `app_title`, `app_icon`, `theme_color` front matter.
  - Posts: last AI-tell cleanup (ai-danger title, three "isn't just"/"deep dives" lines).
- 2026-12-04 (8)
  - Radio: visible station chips above the iPod (the MENU list was the only way in, so nobody found the other stations). Chip swatches: `.sw-<id>` in `radio/index.html`; add one for a new station.
  - Psychill scene redone as ambient deep space (nebula, drifting stars, planet rim), Solar Fields / Koan direction.
- 2026-12-04 (7)
  - Radio crashed for anyone who had used the first version: it saved volume as 0-100 (`radio-vol`), and `audio.volume = 80` throws. Volume now lives in `radio-volume` (0-1, validated). First station is server-rendered so the page is never blank; Back is a real link.
  - Radio shows the track name (iPod screen, browser tab) instead of the artist.
  - Dark mode is opt-in only (nav switch); the device setting is ignored.
- 2026-12-04 (6)
  - Radio → **Chillout FM** with 5 stations (Balearic live; Psychill, Chillout Trance, Deep House, Velvet Lounge "coming soon"), each with its own animated scene, shown full-screen and on the iPod screen.
  - Audio-only: `assets/radio/seaside-chillin.mp3` (converted from the owner's own YouTube upload) instead of a YouTube embed. Real spectrum visualizer via Web Audio (fake bars on iOS, where Web Audio would stop lock-screen playback). Media Session = lock-screen controls.
  - Click wheel: center play/pause (select in menu), MENU = station menu, |<< >>| skip tracks, drag/scroll the wheel = volume. Aqua "Back" button.
  - Cards: dropped case-study dropdown (Liquid `for` can't take filters, so it rendered empty) and Preview sheet; one "Try it" label; write-up = "Case study" with eye icon; screenshot moved into the write-up post.
  - HF status pill re-checks every 60s.
  - Contact restored to the business-card version; About jump chips removed, scroll cue floats at the bottom until the timeline is reached.
  - Dark mode lightened to iOS elevated grays; `.keep-light` resets zinc/secondary tokens for physical-looking cards.
  - Posts: editing pass for filler/AI tone (facts, code, front matter kept).
- 2026-12-04 (5)
  - Prebuilt Tailwind (`site.css`) replaces the Play CDN; `css.yml` Action rebuilds and commits it.
  - Dark mode with an iOS switch in the nav (saved per visitor, defaults to the device setting).
  - Radio at `/radio/` (Trillion FM): 2000s chillout look, click-wheel controls, clock-synced "live" playback via YouTube embeds. Validated in `check_content.rb`, editable in Pages CMS.
  - Articles page restyled like the App Store "Today" tab; Contact page rewritten as an iOS contact card.
  - `case_study` field (problem/approach/result) on project cards; filled for Rooted Remedies and FitXAI.
  - New resume (`assets/resume.pdf`) and About timeline synced to it.
  - Preview-sheet `<img>` gets `data-proofer-ignore` (no src until clicked); `_scripts/proof_local.rb` runs html-proofer on Windows.
- 2026-12-04 (4)
  - Hugging Face cards: animated scenes (`scene:` → `_includes/scenes/*.html`), live status pill from the HF runtime API (`space:`), `offline_note`, Preview sheet when a screenshot exists.
  - Rooted Remedies is the featured app; landing back to one "Enter Archive" button; About gets jump chips, scroll cue, animated timeline.
  - Per-viewport sizing: landing (Latest link hidden below `sm`, tighter pill nav), About (small photo first below `lg`), blog/contact/post headers.
  - `scene`/`space`/`offline_note` added to `.pages.yml` and `check_content.rb`.
- 2026-12-04 (3)
  - Project screenshots, auto-detected and framed per style (browser frame, phone mockup, neon, pixel); dashed placeholders in local builds only.
  - `source` field; SpellCombo copy updated with real Spigot facts.
  - Search Console verification slot in `_config.yml`.
- 2026-12-04 (2)
  - Shared head/nav/footer; mobile menu now works on every page; fixed the radius override.
  - Data-driven portfolio and About; host-flavored project cards; SpellCombo link fixed.
  - SEO plugin, clean post URLs + redirects, GA4 actually loading, 404 page, author box, prev/next links.
  - Blog cards are real links (they were `onclick`, which crawlers can't follow); site-wide search.
  - Fixed typos, code bugs and factual errors in posts.
  - Added Pages CMS, content validator, CI, README.
  - Removed dead files (`_sass/`, old scripts, post generator plugin) and stopped tracking `_site/`.
- 2026-12-04 (1): Created `CLAUDE.md` and `_notes/`.
