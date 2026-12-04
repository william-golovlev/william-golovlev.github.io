# william-golovlev.github.io

My personal site: https://william-golovlev.github.io

**Forgot how this works? Start here.** You don't need to code, install anything, or use an AI to update the site.

## Update the site from a browser (no code)

1. Go to **https://app.pagescms.org** and sign in with GitHub.
2. Open the repo `william-golovlev/william-golovlev.github.io`. The first time, it will ask you to install the Pages CMS GitHub App. Allow it for this repo.
3. On the left you'll see:
   - **Blog posts**: write or edit articles. Click *New post*, fill in the form, then *Save*.
   - **Projects**: the Portfolio page. Add a project, pick a *style* (see below), then save.
   - **Profile & About page**: headline, bio, jobs, skills, certifications.
4. Saving publishes the change. The live site updates in about 1–2 minutes.

Pages CMS is free. The forms only allow valid values (categories, card styles and so on) so you can't break the layout by accident.

### Project card styles
| style | Looks like | Use for |
|---|---|---|
| `huggingface` | emoji on a colorful gradient banner | Hugging Face Spaces |
| `app` | App Store listing with icon + GET button | mobile apps (upload a square icon) |
| `neon` | dark card with a glowing waveform | web apps (Vercel etc.) |
| `pixel` | Minecraft pixel art | Minecraft / SpigotMC plugins |
| `plain` | simple emoji tile | anything else (GitHub repos, etc.) |

Turn on **featured** to make a card full width. Use it for 1–2 projects.

### Project screenshots
Drop an image into **`assets/projects/screenshots/`**, named after the project. It shows up on the card automatically, framed to match the card's style. No field to fill in.

| Project | File name | Status |
|---|---|---|
| FitXAI | `fitxai.png` | ✅ added (generated plan view) |
| XAI Doc Assistant | `xai-doc-assistant.png` | ⬜ needed (the Space was asleep) |
| Seed Oils RAG | `seed-oils-rag.png` | ⬜ needed (the Space was asleep) |
| Rooted Remedies | `rooted-remedies.png` | ✅ added (website). Replace it with a real **app** screenshot (portrait phone) |
| SynthZam | `synthzam.png` | ✅ added. Better: a result screen after scanning a track |
| SpellCombo | `spellcombo.png` | ⬜ needed (in-game shot of a spell going off) |

- `.png`, `.jpg` and `.webp` all work. **To replace a screenshot, delete the old file first** (e.g. delete `fitxai.webp` before adding `fitxai.png`), so there is only one per project.
- Desktop apps: a wide screenshot (16:10, about 1600×1000). Mobile apps: a portrait phone screenshot.
- Show the app **doing something** (a result, an answer, a chart), not an empty start screen.
- New project? The file name is its name in lowercase with dashes: "My Cool App" → `my-cool-app.png`.
- Missing screenshots show a dashed placeholder only when you preview locally. The live site just leaves them out.

### Other common jobs
- **Replace the resume:** on GitHub, open the `assets` folder, click *Add file → Upload files*, drop in a file named exactly `resume.pdf`, then commit.
- **Blog images:** upload them in the post form, or put them in `assets/blog-images/`. A size of about 1200×630 looks best when the link is shared.
- **Change the job title shown everywhere:** use *Profile → current_role*. The home page, About page and the author box under every post all update.

## Google Search Console (one-time)
1. Make sure the latest changes are pushed (the sitemap has the new URLs).
2. In Search Console, add a **URL prefix** property: `https://william-golovlev.github.io/`.
3. Choose the **HTML tag** method and copy the code inside `content="..."`.
4. Already done: the code is in `_config.yml` under `webmaster_verifications`. Leave it there.
5. Go to **Sitemaps** and submit `sitemap.xml`.

## Things that update themselves
- The home page "Latest" link always points to the newest post.
- The footer year and the article count.
- Google sitemap, RSS feed, link previews (Open Graph / Twitter cards) and search-engine data, all generated from each post.
- Old article URLs redirect to the new `/blog/post-name/` URLs.

## The safety net: the "Site check" robot
A GitHub Action (`.github/workflows/site-check.yml`) runs on every change and on the 1st of every month. It checks:
- every post has a title, date, description, image and a valid category, and the image exists
- no two posts share a URL, and the project data is valid
- the site builds, and no internal link or image is broken
- **monthly:** external links still work (e.g. a project demo that went offline)

If something is wrong, GitHub emails you that "Site check" failed. To see why, open the repo's **Actions** tab, click the red run, and read the `ERROR:` lines. They say what to fix in plain English.

The check doesn't block publishing (GitHub Pages builds the site separately). It tells you when something needs attention.

## If you do want to edit code
- Read `CLAUDE.md` first (it's short), then `_notes/maintainer-notes.md`.
- Run locally: `bundle install` once, then `bundle exec jekyll serve` and open http://localhost:4000.
- Check content locally: `ruby _scripts/check_content.rb`.
- No Pages CMS? You can edit any file directly on github.com (pencil icon). Posts are Markdown in `_posts/`; copy `_notes/post-template.md` to start a new one.
