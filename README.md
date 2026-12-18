# william-golovlev.github.io

My personal site: https://william-golovlev.github.io

**Forgot how this works? Start here.** You don't need to code, install anything, or use an AI to update the site.

## Update the site from a browser (no code)

1. Go to **https://app.pagescms.org** and sign in with GitHub.
2. Open the repo `william-golovlev/william-golovlev.github.io`. The first time, it will ask you to install the Pages CMS GitHub App. Allow it for this repo.
3. On the left, four groups (open one to see its items):
   - **Articles**: **Blog posts** (click *New post*, write the **title** and the **post**, then *Save*; see "Writing a post"; turn on **pinned** for the big card at the top of the blog, one at a time) and **Cover photo library** (header photos). Picture uploads for posts: the media tab, "Articles: pictures".
   - **Music / Radio**: **Radio stations and songs**. See the Radio section below.
   - **Site pages**: **Projects** (the Portfolio page: add a project, pick a *style*) and **Profile & About page** (headline, bio, jobs, skills, certifications).
   Nothing was moved on disk: the groups only organize the CMS sidebar (posts still live in `_posts`, data in `_data`), so every URL is unchanged.
4. Saving publishes the change. The live site updates in about 1–2 minutes.

Pages CMS is free. The forms only allow valid values (categories, card styles and so on) so you can't break the layout by accident.

### Writing a post
You write; a robot does the rest. About a minute after you save, the **Post helper** (Actions tab) fills in whatever you left empty:
- **description**, **category** and **tags**: an AI reads the post. Tags reuse the ones your other posts already have. The description follows `_notes/voice-guide.md`.
- **cover photo**: the best fit from your **Cover library** (40 hand-picked photos to start: library shelves for RAG, a tape measure for evals, pine rows for random forests, a synth for music...). The AI matches by meaning and spreads them around; nothing outside the library is ever used. The photographer is credited under the header. Don't like it? Turn on **Pick a new cover photo** and save for the next-best one. Prefer your own? Upload it in **image** and the robot leaves it alone.
- **Grow the library:** Pages CMS → **Cover library** → add a landscape photo of objects or places (no people as the subject, no text), say what it shows and what kind of post it suits. It's cropped to 16:9 for you.
- **Keep reading**: up to 3 related posts shown at the end of the post.
- **date**: the day you created the post.
- A YouTube link on its own line becomes a video player.

Anything you fill in yourself is never overwritten. Turn off **Published** to keep a post as a draft: it still gets filled in, but stays off the site until you turn it back on.

No setup needed: the AI is GitHub Models, which needs no key. Optional backup AI: GitHub repo → Settings → Secrets and variables → Actions → add `GEMINI_API_KEY` (free from aistudio.google.com/apikey). If something goes wrong, the run on the Actions tab shows a yellow warning saying what.

### Article parts (code, callouts, charts)
**Auto-format (plain-text shortcuts).** New posts have **Auto-format** on (the switch in the editor; old posts are off). Then just type:

| Type this | You get |
|---|---|
| A paragraph starting `Note:`, `Tip:` or `Warning:` | Blue, green or orange callout |
| A picture, then a paragraph that is only *italic* text | Picture with that caption |
| A paragraph that is just `Chart:`, then lines or bullets like `Python: 62` | Bar chart |
| A paragraph starting `More:` (first line = button text), then paragraphs | Click-to-open, ends at the next heading or a `---` line |
| A paragraph starting `SELECT ... FROM`, `WITH x AS (`, `INSERT INTO`, `CREATE TABLE`, or Python lines starting `def` / `import` / `print(` | Code block with Copy button (no color) |
| Toolbar code-block button + language name | Code block with colors and Copy button (use this for anything else) |
| A YouTube link alone on a line | Video player |

It is conservative on purpose: if a paragraph doesn't match exactly, it stays plain text. The same cheat sheet is at the top of the blog post screen in Pages CMS. Test post: `_posts/2026-12-18-auto-format-test.md`.
In the post editor: **code** = code-block button, then type the language (`sql`, `python`) as the block's language: it gets colors, a language label and a Copy button. **Pictures** = image button. **Tables** = the table button or Markdown. For the rest, paste one of these lines on its own line (blank line before and after), then edit the words:

| Part | Paste |
|---|---|
| Callout (type: note, tip, warning) | `{% include article/callout.html type="tip" title="Heads up" text="Your words." %}` |
| Picture with caption | `{% include article/figure.html src="/assets/blog-images/FILE.png" alt="What it shows" caption="Caption" %}` |
| Bar chart | `{% include article/chart.html title="Title" data="Name:420, Name:310" unit=" ms" %}` |
| Click to open | `{% include article/details.html summary="Show the answer" text="Hidden text." %}` |

Use single quotes inside the text if you need double quotes. A full example is the unpublished draft `_posts/2026-12-18-article-components-demo.md` (preview with `bundle exec jekyll serve --unpublished --future`). Optional helper: `python _scripts/enrich_post.py _posts/FILE.md` asks Gemini (free key in `GEMINI_API_KEY`, never committed) for a list of formatting suggestions. It changes nothing and writes no text.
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
Everything is in one place: Pages CMS → **Radio** → open a station → its **tracks** are the playlist.
- **Add a song:** in the station's tracks, press **+**, type the title, upload the song (WAV, MP3, FLAC or M4A; under about 25 MB, so MP3 is safest for long tracks), optionally paste its YouTube link, and save. Within about a minute the **Radio intake** robot converts it to mp3 at the same loudness as the other tracks. A station that said "Coming soon" switches to "Always on." with its first song.
- **Reorder:** drag tracks (or whole stations). **Remove:** delete the track.
- If a new song doesn't play after a few minutes, the Actions tab ("Radio intake") shows a yellow warning saying what was wrong.
- Tracks play top to bottom and loop forever. The first time someone tunes in, it starts partway through a track, like real radio.
- Link straight to one station: `https://william-golovlev.github.io/radio/#deep-house` (also `#balearic`, `#psychill`, `#chillout-trance`, `#velvet-lounge`).
- Listeners can pop it out into a **mini player** that stays on top (Chrome/Edge on a computer), or **install** it as its own app (Install button in Chrome/Edge/Android; on iPhone: Share → Add to Home Screen). Lock-screen controls work on phones.
- Don't change a station's `id`; that's what picks its design. A new genre needs a new design in `radio/index.html` (ask a developer/AI).

### Looks: dark mode and styles
The site is always light unless a visitor flips the switch in the top bar (their choice is remembered). The styles are one prebuilt file (`assets/css/site.css`). A robot ("Rebuild CSS" on the Actions tab) refreshes it automatically after every change, so you never need to touch it.

### Other common jobs
- Every "Resume" button on the site jumps to the resume viewer at the bottom of About (with a Download button there).
- **Replace the resume:** on GitHub, open the `assets` folder, click *Add file → Upload files*, drop in a file named exactly `resume.pdf`, then commit.
- **Blog images:** covers are picked for you (see "Writing a post"). For your own, upload them in the post form, or put them in `assets/blog-images/`. A size of about 1200×630 looks best when the link is shared. Optional **thumb**: a second picture used only on the Articles page (pick one without words, since the title sits on top of it). After adding PNGs, running `python _scripts/webp.py` makes smaller copies the site uses automatically (optional).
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
