# CLAUDE.md

William Golovlev's personal site and blog. Jekyll on GitHub Pages, deployed from `main` to https://william-golovlev.github.io.

## Before you start
- Read `_notes/maintainer-notes.md` (how it works, known issues) and `_notes/ui-roadmap.md` (what's next).
- When you change how something works, or fix or find a problem, update those notes and their changelog in the same change. Keep them short: facts and file paths, no filler.
- The owner edits content through Pages CMS (`.pages.yml`) and a plain-English `README.md`. Keep both accurate when you change any content fields.

## How the site is built
- **One layout for everything:** `_layouts/default.html`. It pulls in `_includes/head.html` (meta/SEO, fonts, Tailwind config, analytics), `nav.html` and `footer.html`.
  - `bare: true` in front matter skips the nav and footer (only the landing page uses it).
  - `body_class:` overrides the `<body>` classes.
- Posts use `_layouts/post.html` (on top of default).
- **Tailwind comes from the Play CDN** and its config is in `head.html` only. There's no build step. Page-specific CSS goes in a `<style>` block inside that page.
- Default Tailwind border radii (`rounded-full` is a real pill). iOS-style corners are written explicitly, e.g. `rounded-[28px]`.

## Content is data
| What | Source | Rendered by |
|---|---|---|
| Blog posts | `_posts/*.md` | `_layouts/post.html`, `blog/index.html` |
| Portfolio | `_data/projects.yml` | `portfolio.html` + `_includes/project-card.html` (switches on `style`) |
| About, role, headline | `_data/profile.yml` | `about.html`, `index.html`, post author box |
| SEO author mapping | `_data/authors.yml` | jekyll-seo-tag |

Don't hard-code content into HTML that belongs in these files.

## Rules that keep it from breaking
- Post URLs are `/blog/:slug/`. That rule is set under `defaults` in `_config.yml` and applies to posts only; pages keep `.html` URLs. Never rename a published post file; it changes the URL.
- `redirect_from:` in old posts keeps their old category-based URLs working. Don't remove it.
- Allowed post categories live in **two** places: `_scripts/check_content.rb` and `.pages.yml`. Change both together.
- New project styles: add a `{% when %}` branch in `project-card.html`, then add the style to `.pages.yml`, `check_content.rb` and the README table.
- Run `ruby _scripts/check_content.rb` and `bundle exec jekyll build` before you finish. CI (`.github/workflows/site-check.yml`) also runs html-proofer. It doesn't work on Windows (no libcurl), so rely on CI for that.
- Only GitHub Pages whitelisted plugins work in production (see `_config.yml`).

## Design
- iOS feel: frosted glass, soft shadows, big rounded corners, Apple system colors (#007aff, #34c759, #ff9500, #5856d6, #ff2d55), spring easing (`cubic-bezier(.2,.8,.2,1)`), press-to-shrink on buttons.
- Minimal, but alive: liveliness comes from color, icons and motion, not extra text. Respect `prefers-reduced-motion` (already global in `head.html`).

## Don't
- Commit or push unless asked.
- Add a JS framework or build pipeline without asking.
- Write claims about the owner (metrics, titles, tech used) that you can't trace to the resume, a post or the project's source.
- Touch `../old_site_backup/` (archive of the old site).
