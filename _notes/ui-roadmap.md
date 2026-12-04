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

## Needs the owner (can't be done in code)
- [ ] **Google Search Console:** add the site and submit `/sitemap.xml`. This gets you indexed faster and shows which searches find you. Steps are in README.md (the code goes in `_config.yml` under `webmaster_verifications`).
- [ ] **Bing Webmaster Tools:** you can import the site straight from Search Console.
- [ ] Update `assets/resume.pdf` with the AI Development Specialist role.
- [ ] Add `credential_url` for the certifications (Credly / AWS).
- [ ] Put the site URL in the LinkedIn "Website" field, the GitHub profile, the Hugging Face profile, and each Space's README. Each is a backlink and a way for people to find you.
- [ ] Repost each new article on LinkedIn with a link back. The site gives it a preview card automatically.
- [ ] Remaining screenshots: xai-doc-assistant, seed-oils-rag, spellcombo, plus a real app shot for rooted-remedies (see README table).

## Next ideas
- [ ] Short "case study" fields per project (problem → approach → result) for the 2–3 strongest projects. Hiring managers skim for impact.
- [ ] Dark mode that follows `prefers-color-scheme`. The markup has some `dark:` classes, but they aren't consistent.
- [ ] Table of contents for posts longer than about 1,000 words.
- [ ] Group the ML basics series with "Part X of 5" navigation (`series:` front matter).
- [ ] Replace the Play CDN with a prebuilt Tailwind CSS file (Tailwind CLI in CI) for faster first paint.
- [ ] Per-post social images (1200×630) with the title on them, for nicer link previews.
