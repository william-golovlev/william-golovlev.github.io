"""Post helper: fills in everything around a post except the writing.

William writes the title and the post. For any post with an empty field, this fills in:
  description, category, tags   (an AI reads the post; tags reuse the site's existing ones)
  related                       (up to 3 other posts worth reading next; shown as "Keep reading")
  image + image_alt + credit    (a real photo from Pexels, picked by an AI that looks at the candidates)
  date                          (from the file name, at noon, if empty)
It also turns a line that's just a YouTube link into the site's video embed.

Set `new_cover: true` on a post (Pages CMS: "Pick a new cover photo") to replace its photo.
Fields he filled in himself are never overwritten.

Runs in GitHub Actions (.github/workflows/post-helper.yml) after every push that touches _posts/.
Local run:  python _scripts/post_helper.py [--dry-run] [_posts/one-file.md ...]
Needs: pip install pyyaml pillow
Env: PEXELS_API_KEY (free, pexels.com/api), and an AI: GITHUB_TOKEN (GitHub Models, free inside
Actions) and/or GEMINI_API_KEY (free tier, aistudio.google.com). With no AI it still works, just dumber.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_posts"
IMG_DIR = ROOT / "assets" / "blog-images"
DRY = "--dry-run" in sys.argv
NOTES: list[str] = []  # summary lines for the Actions run page


def log(msg: str) -> None:
    print(msg, flush=True)
    NOTES.append(msg)


# ---------- front matter (dates stay strings, so nothing gets reformatted) ----------
class _Loader(yaml.SafeLoader):
    pass


_Loader.yaml_implicit_resolvers = {
    k: [r for r in v if r[0] != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.S)


def read_post(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    m = FM_RE.match(text)
    if not m:
        return {}, text
    return (yaml.load(m.group(1), Loader=_Loader) or {}), text[m.end():]


def write_post(path: Path, fm: dict, body: str) -> None:
    head = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=10**6, default_flow_style=False)
    path.write_text("---\n" + head + "---\n\n" + body.lstrip("\n"), encoding="utf-8", newline="\n")


def empty(v) -> bool:
    return v is None or (isinstance(v, (str, list, dict)) and len(v) == 0) or (isinstance(v, str) and not v.strip())


def categories() -> list[str]:  # single source of truth: the validator
    src = (ROOT / "_scripts" / "check_content.rb").read_text(encoding="utf-8")
    return re.findall(r'"([^"]+)"', re.search(r"CATEGORIES = \[(.*?)\]", src, re.S).group(1))


def slug_of(path: Path) -> str:
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)


def plain(md: str) -> str:
    """Markdown/HTML/Liquid -> readable text for the AI."""
    t = re.sub(r"```.*?```", " [code] ", md, flags=re.S)
    t = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[#*_`>]+", "", t)
    return re.sub(r"[ \t]+", " ", t).strip()


# ---------- HTTP ----------
def http(url: str, data: dict | None = None, headers: dict | None = None, raw: bool = False, timeout: int = 90):
    body = json.dumps(data).encode() if data is not None else None
    h = {"User-Agent": "site-post-helper", **({"Content-Type": "application/json"} if body else {}), **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=h, method="POST" if body else "GET")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
                return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}: {e.read()[:300]!r}") from None


# ---------- AI (any OpenAI-compatible chat endpoint) ----------
def providers():
    if os.environ.get("GITHUB_TOKEN"):
        yield ("GitHub Models", "https://models.github.ai/inference/chat/completions",
               os.environ["GITHUB_TOKEN"], os.environ.get("POST_HELPER_MODEL", "openai/gpt-4.1-mini"))
    if os.environ.get("GEMINI_API_KEY"):
        yield ("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
               os.environ["GEMINI_API_KEY"], os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))


def ask_json(system: str, user) -> dict | None:
    for name, url, key, model in providers():
        try:
            r = http(url, {"model": model, "temperature": 0.4, "response_format": {"type": "json_object"},
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
                     {"Authorization": f"Bearer {key}"})
            text = r["choices"][0]["message"]["content"]
            return json.loads(text[text.index("{"): text.rindex("}") + 1])
        except Exception as e:  # try the next provider
            log(f"  AI ({name}) failed: {e}")
    return None


# ---------- Pexels ----------
def pexels(query: str, per_page: int = 6) -> list[dict]:
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    q = urllib.parse.urlencode({"query": query, "orientation": "landscape", "size": "large", "per_page": per_page})
    try:
        return http(f"https://api.pexels.com/v1/search?{q}", headers={"Authorization": key}).get("photos", [])
    except Exception as e:
        log(f"  Pexels search '{query}' failed: {e}")
        return []


def data_uri(url: str) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(http(url, raw=True)).decode()


# ---------- the work ----------
VOICE = (ROOT / "_notes" / "voice-guide.md")
YT_LINE = re.compile(
    r"^[ \t]*(?:<p>)?[ \t]*(?:\[[^\]]*\]\()?<?https?://(?:www\.|m\.)?(?:youtube\.com/watch\?v=|youtu\.be/)"
    r"([\w-]{11})[^\s)>]*>?\)?[ \t]*(?:</p>)?[ \t]*$", re.M)
EMBED = """<div class="video-container">
  <iframe width="560" height="315" src="https://www.youtube.com/embed/{id}" title="{title}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>"""


def site_index(skip: Path):
    posts, tags = [], {}
    for p in sorted(POSTS.glob("*.md")):
        fm, _ = read_post(p)
        for t in fm.get("tags") or []:
            tags[str(t)] = tags.get(str(t), 0) + 1
        if p != skip and fm.get("published", True) is not False:
            posts.append({"slug": slug_of(p), "title": fm.get("title", ""), "about": fm.get("description", "")})
    return posts, sorted(tags, key=lambda t: -tags[t])


def used_photo_ids() -> set[str]:
    ids = set()
    for p in POSTS.glob("*.md"):
        src = str(read_post(p)[0].get("cover_source") or "")
        if src.startswith("pexels:"):
            ids.add(src[7:])
    return ids


def metadata(fm: dict, body: str, path: Path) -> dict:
    cats = categories()
    others, tags = site_index(path)
    voice = VOICE.read_text(encoding="utf-8") if VOICE.exists() else ""
    system = f"""You prepare the metadata around a blog post on William Golovlev's site (an AI engineer's blog).
You never edit the post itself. Reply with one JSON object with exactly these keys:

"description": 1-2 sentences, at most 155 characters, for the blog card, Google results and link previews.
  Say what the post actually covers, specifically. Write it in William's voice (guide below): plain,
  first person where natural, a dash glued to the word ("this- that") instead of an em dash.
  Never use em dashes, hype ("game-changer", "unlock", "dive in", "crucial"), or claims the post doesn't make.
"category": exactly one of {json.dumps(cats)}.
"tags": 3-6 short topic tags a reader would search for. Reuse these existing tags verbatim when they fit:
  {json.dumps(tags[:80])}. Be specific ("Hierarchical RAG", "PyTorch"), never generic ("AI", "Technology").
"related": up to 3 slugs from the list of other posts below that a reader of this post would genuinely
  want next (same series, same topic, or the project it mentions). [] if none fit. Only slugs from the list.
"image_brief": one sentence describing the ideal cover: a REAL photograph of something physical that fits
  the post's subject or its central metaphor (e.g. a post on retrieval -> library stacks or a card catalogue;
  on a music plugin -> a synth or a studio desk at night). No screens full of text, robots, glowing brains,
  circuit-board faces, handshakes, or anything that would look AI-generated or like cheesy stock.
"image_queries": 4 short stock-photo search queries (2-4 words each) for that scene, most literal first.

William's voice guide:
{voice[:3000]}

Other posts (slug | title | about):
""" + "\n".join(f"{o['slug']} | {o['title']} | {o['about']}" for o in others)
    user = f"Title: {fm.get('title', '')}\n\nPost:\n{plain(body)[:9000]}"
    return ask_json(system, user) or {}


def choose_cover(fm: dict, meta: dict, path: Path, exclude: set[str]) -> dict | None:
    if not os.environ.get("PEXELS_API_KEY"):
        log("  No PEXELS_API_KEY: skipped the cover photo.")
        return None
    queries = [q for q in (meta.get("image_queries") or []) if isinstance(q, str) and q.strip()]
    if not queries:  # no AI: search on the tags, then the title
        queries = [" ".join(map(str, (fm.get("tags") or [])[:2])), re.sub(r"[^\w\s]", " ", str(fm.get("title", "")))]
    seen, cands = set(exclude), []
    for q in queries[:4]:
        for ph in pexels(q.strip()):
            pid = str(ph["id"])
            if pid not in seen:
                seen.add(pid)
                cands.append(ph)
        if len(cands) >= 16:
            break
    cands = cands[:16]
    if not cands:
        log("  Pexels found nothing for: " + "; ".join(queries))
        return None

    pick, alt = 1, ""
    content = [{"type": "text", "text":
                f"Post title: {fm.get('title', '')}\nAbout: {fm.get('description', '')}\n"
                f"Ideal cover: {meta.get('image_brief', 'a real photo that fits the topic')}\n\n"
                f"Below are {len(cands)} candidate photos, numbered in order. Pick the best cover. It must be a real photo "
                "that fits the post, with no visible text, logos or watermarks, no cheesy stock poses, nothing that looks "
                "AI-rendered. Prefer a calm, strong composition that still reads with a white title written over it and when "
                "cropped to 16:9. Reply as JSON: {\"pick\": <number>, \"alt\": \"<alt text, under 120 characters, describing "
                "what is in the photo>\", \"why\": \"<short reason>\"}."}]
    try:
        for i, ph in enumerate(cands, 1):
            content += [{"type": "text", "text": f"Candidate {i}:"},
                        {"type": "image_url", "image_url": {"url": data_uri(ph["src"]["tiny"]), "detail": "low"}}]
        ans = ask_json("You are a photo editor choosing cover photos for a personal tech blog.", content) or {}
        if isinstance(ans.get("pick"), int) and 1 <= ans["pick"] <= len(cands):
            pick, alt = ans["pick"], str(ans.get("alt") or "")
            log(f"  Cover: candidate {pick} of {len(cands)}. {ans.get('why', '')}")
        else:
            log(f"  Cover: AI gave no usable pick, used the top search result of {len(cands)}.")
    except Exception as e:
        log(f"  Cover: couldn't show candidates to the AI ({e}); used the top search result.")
    ph = cands[pick - 1]
    return {"photo": ph, "alt": alt or ph.get("alt") or str(fm.get("title", ""))}


def save_cover(photo: dict, slug: str) -> str:
    raw = http(photo["src"]["landscape"], raw=True)  # 1200x627: the link-preview size
    name, n = slug, 2
    while (IMG_DIR / f"{name}.jpg").exists():
        name, n = f"{slug}-{n}", n + 1
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    if not DRY:
        img.save(IMG_DIR / f"{name}.jpg", "JPEG", quality=86, optimize=True, progressive=True)
        img.save(IMG_DIR / f"{name}.webp", "WEBP", quality=82, method=6)
    return f"/assets/blog-images/{name}.jpg"


def remove_old_auto_cover(fm: dict) -> None:
    """Only deletes a photo this script added (it has cover_source) and no other post uses."""
    img = str(fm.get("image") or "")
    if not str(fm.get("cover_source") or "").startswith("pexels:") or not img.startswith("/assets/blog-images/"):
        return
    users = sum(1 for p in POSTS.glob("*.md") if str(read_post(p)[0].get("image") or "") == img)
    if users <= 1 and not DRY:
        for ext in (".jpg", ".webp"):
            f = ROOT / (img[1:].rsplit(".", 1)[0] + ext)
            if f.exists():
                f.unlink()


def needs_work(fm: dict, body: str) -> bool:
    return (any(empty(fm.get(k)) for k in ("title", "date", "description", "category", "tags", "image"))
            or bool(fm.get("new_cover")) or bool(YT_LINE.search(body)))


def process(path: Path) -> bool:
    fm, body = read_post(path)
    if empty(fm.get("title")) or not plain(body):
        return False  # nothing written yet
    if not needs_work(fm, body):
        return False
    log(f"\n{path.name}")
    changed = False
    slug = slug_of(path)

    if empty(fm.get("date")):
        m = re.match(r"(\d{4}-\d{2}-\d{2})", path.name)
        fm["date"] = f"{m.group(1)} 12:00:00 -0800"
        changed = True
        log(f"  date: {fm['date']}")

    new_body = YT_LINE.sub(lambda m: EMBED.format(id=m.group(1), title=str(fm.get("title", "")).replace('"', "&quot;")), body)
    if new_body != body:
        body, changed = new_body, True
        log("  YouTube link turned into a video embed.")

    want_meta = any(empty(fm.get(k)) for k in ("description", "category", "tags", "related")) or empty(fm.get("image")) or fm.get("new_cover")
    meta = metadata(fm, body, path) if want_meta else {}

    if empty(fm.get("description")):
        d = str(meta.get("description") or "").replace("—", "- ").replace("–", "-").strip()
        if not d:  # fallback: the first real paragraph, cut at a word
            para = next((p for p in plain(body).split("\n") if len(p) > 60), plain(body))
            d = para if len(para) <= 155 else para[:152].rsplit(" ", 1)[0] + "..."
        fm["description"], changed = d, True
        log(f"  description: {d}")
    if empty(fm.get("category")) and meta.get("category") in categories():
        fm["category"], changed = meta["category"], True
        log(f"  category: {fm['category']}")
    if empty(fm.get("tags")) and isinstance(meta.get("tags"), list) and meta["tags"]:
        fm["tags"], changed = [str(t) for t in meta["tags"][:6]], True
        log(f"  tags: {', '.join(fm['tags'])}")
    if "related" not in fm and isinstance(meta.get("related"), list):
        valid = {slug_of(p) for p in POSTS.glob("*.md")} - {slug}
        rel = [s for s in meta["related"] if s in valid][:3]
        fm["related"], changed = rel, True  # [] is a decision too: don't ask again
        if rel:
            log(f"  related: {', '.join(rel)}")

    if empty(fm.get("image")) or fm.get("new_cover"):
        exclude = used_photo_ids()
        cover = choose_cover(fm, meta, path, exclude)
        if cover:
            if fm.get("new_cover"):
                remove_old_auto_cover(fm)
            ph = cover["photo"]
            fm["image"] = save_cover(ph, slug)
            fm["image_alt"] = cover["alt"]
            fm["image_credit"] = ph.get("photographer", "")
            fm["image_credit_url"] = ph.get("photographer_url") or ph.get("url", "")
            fm["cover_source"] = f"pexels:{ph['id']}"
            changed = True
            log(f"  image: {fm['image']} (photo by {fm['image_credit']} on Pexels)")
    if "new_cover" in fm:
        del fm["new_cover"]
        changed = True

    if changed and not DRY:
        write_post(path, fm, body)
    return changed


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = [Path(a).resolve() for a in args] if args else sorted(POSTS.glob("*.md"))
    if not any(True for _ in providers()):
        log("No AI configured (GITHUB_TOKEN / GEMINI_API_KEY): using simple fallbacks.")
    done = 0
    for f in files:
        try:
            done += process(f)
        except Exception as e:  # one bad post never blocks the others
            log(f"  {f.name}: FAILED: {e}")
    log(f"\nPosts updated: {done}" + (" (dry run, nothing written)" if DRY else ""))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write("## Post helper\n\n```\n" + "\n".join(NOTES) + "\n```\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
