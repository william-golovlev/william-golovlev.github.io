# Roadmap

Ordered by value for the effort. Tick items off with a date.

## Done (2026-12-04)
- [x] Shared nav/footer/head; one branding ("William Golovlev"); footer year; pinch-zoom allowed
- [x] Real iOS radii; host-flavored, data-driven portfolio cards with hover lift, press scale, arrow nudge
- [x] Filter control on the portfolio; featured cards; tags tinted to each card's accent
- [x] Write-up links from projects to posts
- [x] SEO: seo-tag, clean URLs + redirects, crawlable blog links, GA4
- [x] Project screenshots (auto-detected) + Source links
- [x] Site-wide blog search; author box and prev/next on posts; code highlighting
- [x] No-code editing (Pages CMS) + CI safety net
- [x] HF card scenes + live status; About scroll hints; per-viewport sizing pass (360/414/768/desktop)

## Needs the owner (can't be done in code)
- [ ] **Google Search Console:** add the site and submit `/sitemap.xml`. This gets you indexed faster and shows which searches find you. Steps are in README.md (the code goes in `_config.yml` under `webmaster_verifications`).
- [ ] **Bing Webmaster Tools:** you can import the site straight from Search Console.
- [x] Update `assets/resume.pdf` (2026-12-04)
- [ ] Add `credential_url` for the certifications (Credly / AWS).
- [ ] Put the site URL in the LinkedIn "Website" field, the GitHub profile, the Hugging Face profile, and each Space's README. Each is a backlink and a way for people to find you.
- [ ] Repost each new article on LinkedIn with a link back. The site gives it a preview card automatically.
- [ ] Remaining screenshots: xai-doc-assistant, seed-oils-rag, spellcombo, plus a real app shot for rooted-remedies (see README table).

## Next ideas
- [x] Case studies = write-up posts with the project screenshot on top
- [x] Dark mode + iOS switch
- [ ] Table of contents for posts longer than about 1,000 words.
- [ ] Group the ML basics series with "Part X of 5" navigation (`series:` front matter).
- [x] Prebuilt Tailwind CSS
- [x] Radio: self-hosted audio + Media Session
- [ ] Radio: tracks for Psychill, Chillout Trance, Deep House, Velvet Lounge
- [ ] Per-post social images (1200×630) with the title on them, for nicer link previews.

## Performance (ideas, not done, 2026-12-06)
- Nav: `backdrop-blur-xl` on the fixed nav re-blurs on every scroll frame. Swap for a near-opaque solid background.
- Portfolio: always-on loops (SMS thread, Moonlick piano roll + playhead, TasteMap waves, pulsing dots that animate `box-shadow`). Option: play only while the card is on screen (IntersectionObserver), or freeze them.
- Radio iPod screen scenes still loop (rain, palm, boat, spin). Option: animate only while playing.
- Fonts: 3 Google families + the full variable Material Symbols font on every page. Trim weights; subset icons with `&icon_names=`.
- Blog images are 1200x630 PNGs (~300 KB each). Convert to WebP.
- Optional "reduce motion" toggle next to dark mode.
