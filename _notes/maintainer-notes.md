# Maintainer notes

Short reference for anyone working on the site (people or AI). Update it whenever you change something it describes.
Last updated: 2026-12-04

## Map
| Path | What |
|---|---|
| `index.html` | Landing page with a dark glass card and pill nav (`bare: true`). The "Latest" link comes from `site.posts.first`. |
| `blog/index.html` | Article grid, 6 per page. Search covers ALL posts using inline JSON (`#all-posts`). |
| `portfolio.html` | Filter control, plus a loop over `_data/projects.yml` → `_includes/project-card.html`. |
| `about.html` | Built entirely from `_data/profile.yml`. |
| `contact.html`, `404.html` | Static pages on the default layout. |
| `_layouts/default.html` | The only real layout. `post.html` sits on top of it. |
| `_includes/head.html` | `{% seo %}`, feed meta, fonts, the single Tailwind config, GA4 (production only). |
| `_includes/project-card.html` | One card per `style`: huggingface, app, neon, pixel, plain. |
| `_includes/pixel-potion.svg` | Pixel art used by the `pixel` style. |
| `assets/css/syntax.css` | Code highlighting (`rougify style monokai.sublime`). |
| `assets/projects/` | Project icons (Rooted Remedies icon taken from the app's Play Store icon). |
| `assets/projects/screenshots/` | Auto-detected by `project-card.html` via `site.static_files` + `p.name \| slugify`. No YAML field. |
| `.pages.yml` | Pages CMS forms (no-code editing). |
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
1. The Tailwind Play CDN prints a console warning and compiles CSS in the browser. It works fine. See the roadmap if speed ever matters.
2. **html-proofer can't run on Windows** (ethon/libcurl). Use CI, or WSL.
3. **Resume PDF is behind the site.** It still says "Software Developer (Machine Learning), April 2024 – Present". Update it to the AI Development Specialist role.
4. The About page highlights come from the resume (2026-12-04). The old site had made-up generic bullets (e.g. "30% query speedup", "payment processing") and listed the Nuubi title as "Backend Developer Intern" instead of "AI Engineer Intern". Don't bring those back.
5. Certifications have no `credential_url` yet. Add Credly/AWS links so the "Verify" button shows.
6. Hugging Face Spaces go to sleep. The monthly CI check only flags 4xx errors, so a sleeping Space won't show as failing.
7. The ML basics series (tensors → loss → radio-knobs → gradients → NN from scratch) overlaps: radio-knobs already covers the gradient step and the full loop. A content decision for the owner.

8. **Screenshots in this folder by Claude (2026-12-04):** fitxai, synthzam, and rooted-remedies (the website, not the app). FitXAI was captured by clicking "Generate Workout Plan" with the app's "store my data anonymously" box ticked, so FitXAI's data store probably has one test entry.
9. **Seed Oils RAG demo refuses every question (seen 2026-12-04).** Even in-library questions (e.g. the Sydney Diet Heart re-evaluation) return "This inquiry falls outside the technical scope of the current library." The retriever is probably returning nothing (Pinecone index empty or expired, or a key problem), so the similarity gate rejects everything. Fix it in the seedoils-RAG project, then add `assets/projects/screenshots/seed-oils-rag.png`.

## Changelog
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
