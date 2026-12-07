# william-golovlev.github.io

My personal site: https://william-golovlev.github.io

**Forgot how this works? Start here.** You don't need to code, install anything, or use an AI to update the site.

## Update the site from a browser (no code)

1. Go to **https://app.pagescms.org** and sign in with GitHub.
2. Open the repo `william-golovlev/william-golovlev.github.io`. The first time, it will ask you to install the Pages CMS GitHub App. Allow it for this repo.
3. On the left you'll see:
   - **Blog posts**: write or edit articles. Click *New post*, fill in the form, then *Save*. Turn on **pinned** to put a post in the big card at the top of the blog (pin one at a time; with none pinned, the newest post goes there).
   - **Projects**: the Portfolio page. Add a project, pick a *style* (see below), then save.
   - **Profile & About page**: headline, bio, jobs, skills, certifications.
4. Saving publishes the change. The live site updates in about 1–2 minutes.

Pages CMS is free. The forms only allow valid values (categories, card styles and so on) so you can't break the layout by accident.

### Project card styles
| style | Looks like | Use for |
|---|---|---|
| `huggingface` | colorful banner; optional animated **scene** (rings, doc, chat) and a live Running/Sleeping pill from the **space** id | Hugging Face Spaces |
| `app` | App Store listing with icon + GET button | mobile apps (upload a square icon) |
| `neon` | dark card with a glowing waveform | web apps (Vercel etc.) |
| `pixel` | Minecraft pixel art | Minecraft / SpigotMC plugins |
| `sms` | green text-message thread that plays on loop | the SMS Event Planner (text-message bots) |
| `plugin` | mini audio-plugin window with a playing piano roll | Moonlick |
| `map` | sea with two islands and a phone screenshot (from `assets/projects/screenshots/`) | TasteMap (web apps with a map look) |
| `plain` | simple emoji tile | anything else (GitHub repos, etc.) |

Turn on **featured** to make a card full width. Use it for up to 3 projects, with an even number of normal cards between them.

No public demo (private code, invite-only bot)? Leave **Link** empty and fill in **writeup**. The card then opens the write-up and says "Read case study" instead of "Try it".

Not released yet? Fill in **status** (e.g. "In development") and leave Link and writeup empty. The card shows an orange pill and says "Coming soon". When it ships, add the Link and clear status.

Demo down on purpose? Fill in **offline_note** (e.g. "Demo paused · needs more CPU") and it replaces the live pill.

### Project screenshots
Drop an image into **`assets/projects/screenshots/`**, named after the project. It shows up on the card automatically, framed to match the card's style. No field to fill in.

| Project | File name | Status |
|---|---|---|
| FitXAI | `fitxai.png` | ✅ added (generated plan view) |
| XAI Doc Assistant | `xai-doc-assistant.png` | ⬜ needed (the Space was asleep) |
| Seed Oils RAG | `seed-oils-rag.png` | ⬜ needed (the Space was asleep) |
| Rooted Remedies | `rooted-remedies.png` | ✅ added (website). Replace it with a real **app** screenshot (portrait phone) |
| Mixpath | `mixpath.webp` | ✅ added (set view from the sample library) |
| SpellCombo | `spellcombo.png` | ⬜ needed (in-game shot of a spell going off) |

- `.png`, `.jpg` and `.webp` all work. **To replace a screenshot, delete the old file first** (e.g. delete `fitxai.webp` before adding `fitxai.png`), so there is only one per project.
- Desktop apps: a wide screenshot (16:10, about 1600×1000). Mobile apps: a portrait phone screenshot.
- Show the app **doing something** (a result, an answer, a chart), not an empty start screen.
- New project? The file name is its name in lowercase with dashes: "My Cool App" → `my-cool-app.png`.
- Missing screenshots show a dashed placeholder only when you preview locally. The live site just leaves them out.

### Radio (Chillout FM)
Your music lives at **/radio/**, with one station per style: Balearic, Psychill, Chillout Trance, Deep House and Velvet Lounge. Each has its own look. A station with no tracks shows "Coming soon" on the iPod.
- **Add a track:** in Pages CMS open **Radio** → pick the station → **tracks** → add one. Give it a title and upload the **mp3** in the file field (it goes to `assets/radio/`). The YouTube id is optional and only adds a "watch" link.
- Tracks play top to bottom and loop forever. The first time someone tunes in, it starts partway through a track, like real radio.
- Link straight to one station: `https://william-golovlev.github.io/radio/#deep-house` (also `#balearic`, `#psychill`, `#chillout-trance`, `#velvet-lounge`).
- Listeners can pop it out into a **mini player** that stays on top (Chrome/Edge on a computer), or **install** it as its own app (Install button in Chrome/Edge/Android; on iPhone: Share → Add to Home Screen). Lock-screen controls work on phones.
- Don't change a station's `id`; that's what picks its design. A new genre needs a new design in `radio/index.html` (ask a developer/AI).

### Looks: dark mode and styles
The site is always light unless a visitor flips the switch in the top bar (their choice is remembered). The styles are one prebuilt file (`assets/css/site.css`). A robot ("Rebuild CSS" on the Actions tab) refreshes it automatically after every change, so you never need to touch it.

### Other common jobs
- Every "Resume" button on the site jumps to the resume viewer at the bottom of About (with a Download button there).
- **Replace the resume:** on GitHub, open the `assets` folder, click *Add file → Upload files*, drop in a file named exactly `resume.pdf`, then commit.
- **Blog images:** upload them in the post form, or put them in `assets/blog-images/`. A size of about 1200×630 looks best when the link is shared. Optional **thumb**: a second picture used only on the Articles page (pick one without words, since the title sits on top of it). After adding PNGs, running `python _scripts/webp.py` makes smaller copies the site uses automatically (optional).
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
