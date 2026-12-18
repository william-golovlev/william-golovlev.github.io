# CLAUDE.md

William Golovlev's personal site and blog. Jekyll on GitHub Pages, deployed from `main` to https://william-golovlev.github.io.

## Before you start
- Read `_notes/maintainer-notes.md` (how it works, known issues) and `_notes/ui-roadmap.md` (what's next).
- When you change how something works, or fix or find a problem, update those notes and their changelog in the same change. Keep them short: facts and file paths, no filler.
- The owner edits content through Pages CMS (`.pages.yml`) and a plain-English `README.md`. Keep both accurate when you change any content fields.

## How the site is built
- **One layout for everything:** `_layouts/default.html`. It pulls in `_includes/head.html` (meta/SEO, fonts, stylesheet, dark-mode boot script, analytics), `nav.html` and `footer.html`.
  - `bare: true` in front matter skips the nav and footer (only the landing page uses it).
  - `body_class:` overrides the `<body>` classes.
- Posts use `_layouts/post.html` (on top of default). Blog hero (`blog/index.html`, page 1) = the post with `pinned: true` (else the newest); it is skipped in the grid.
- **Tailwind is prebuilt** into `assets/css/site.css` from `_tailwind/input.css` + `tailwind.config.js`. After adding new classes, run `npm install` (once) and `npm run css`. CI (`.github/workflows/css.yml`) also rebuilds and commits it on push, so a missed rebuild only delays styling. Never hand-edit `site.css`. Page-specific CSS goes in a `<style>` block inside that page.
- **Dark mode:** `html.dark` (set before paint in `head.html` only if the visitor turned it on with the nav switch; light is the default, the device setting is ignored on purpose). Colors are CSS variables, and zinc flips in dark, so `text-zinc-900` etc. just work. White surfaces, hairlines and dark buttons are remapped in `_tailwind/input.css`, scoped to `body.site` (not the landing page or radio). Add `keep-light` to a wrapper whose `bg-white` must stay white. Page-specific dark styles: `html.dark .thing { }` in that page's `<style>`.
- **Radio** (`/radio/`, `radio/index.html`, stations/playlists `_data/radio.yml`, audio `assets/radio/*.mp3`): standalone page, no site nav. Station looks are keyed by `id` (page scene `.st-<id>`, iPod screen scene `.sc-<id>`, chip swatch `.sw-<id>`, all in the page; allowed ids also in `check_content.rb`). Audio-only `<audio>` (no YouTube embed). Desktop: iPod left, station directory `.dir` right (same height, lists scroll inside); phones stack (`.dir` is `display: contents`). Footer easter egg toggles `body.textmode`. Mini player (Document PiP) and installable (`radio/manifest.webmanifest`). Linked from the nav pill, mobile menu and About (#music), not from the landing page.
- Project cards: one main link, "Try it" (or "Read case study" when `url` is empty and only `writeup` is set); `writeup` shows as "Case study" (eye icon). The write-up post shows the project's screenshot (`_layouts/post.html`).
- Default Tailwind border radii (`rounded-full` is a real pill). iOS-style corners are written explicitly, e.g. `rounded-[28px]`.

- Posts: article parts and plain-text auto-format shortcuts are in `README.md` (Article parts); don't re-document them here.

## Content is data
| What | Source | Rendered by |
|---|---|---|
| Blog posts | `_posts/*.md` | `_layouts/post.html`, `blog/index.html` |
| Portfolio | `_data/projects.yml` | `portfolio.html` + `_includes/project-card.html` (switches on `style`) |
| About, role, headline | `_data/profile.yml` | `about.html`, `index.html`, post author box |
| SEO author mapping | `_data/authors.yml` | jekyll-seo-tag |
| Post metadata + covers | filled by `_scripts/post_helper.py` (Action `post-helper.yml`); covers only from `_data/covers.yml` | `post.html` (`image_alt`, `image_credit*`, `image_site*`, `related`) |
| Radio songs | Pages CMS "Radio" (upload in the track list) → `_scripts/radio_intake.py` converts | `_data/radio.yml`, `radio/index.html` |

Don't hard-code content into HTML that belongs in these files.

## Rules that keep it from breaking
- Post URLs are `/blog/:slug/`. That rule is set under `defaults` in `_config.yml` and applies to posts only; pages keep `.html` URLs. Never rename a published post file; it changes the URL.
- `redirect_from:` in old posts keeps their old category-based URLs working. Don't remove it.
- Allowed post categories live in **two** places: `_scripts/check_content.rb` and `.pages.yml`. Change both together.
- `sms` style (SMS Event Planner) draws its thread from `_includes/sms-thread.html`; `plugin` style (Moonlick) from `_includes/moonlick-scene.html`; `map` style (TasteMap) is the sea/islands panel with the phone screenshot (`.tm-*` CSS). `status` with no url/writeup = unreleased card ("Coming soon", not clickable).
- New project styles: add a `{% when %}` branch in `project-card.html`, then add the style to `.pages.yml`, `check_content.rb` and the README table.
- New Hugging Face scenes: add `_includes/scenes/<name>.html` (+ its CSS in `portfolio.html`), then add the name to the `scene` options in `.pages.yml`. The validator checks the file exists.
- Check layouts at 360, 414, 768 and desktop. Phone-only clutter gets `hidden sm:…`.
- Run `ruby _scripts/check_content.rb` and `bundle exec jekyll build` before you finish. CI (`.github/workflows/site-check.yml`) also runs html-proofer; on Windows run it with `bundle exec ruby _scripts/proof_local.rb _site` (stubs out libcurl).
- Only GitHub Pages whitelisted plugins work in production (see `_config.yml`).

## Design
- iOS feel: frosted glass, soft shadows, big rounded corners, Apple system colors (#007aff, #34c759, #ff9500, #5856d6, #ff2d55), spring easing (`cubic-bezier(.2,.8,.2,1)`), press-to-shrink on buttons.
- Minimal, but alive: liveliness comes from color, icons and motion, not extra text. Respect `prefers-reduced-motion` (already global in `head.html`).

## Don't
- Commit or push unless asked.
- Add a JS framework or build pipeline without asking.
- Write claims about the owner (metrics, titles, tech used) that you can't trace to the resume, a post or the project's source.
- Touch `../old_site_backup/` (archive of the old site).
