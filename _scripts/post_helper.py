"""Post helper: fills in everything around a post except the writing.

William writes the title and the post. For any post with an empty field, this fills in:
  description, category, tags   (an AI reads the post; tags reuse the site's existing ones)
  related                       (up to 3 other posts worth reading next; shown as "Keep reading")
  image + alt + credit          (the best fit from the cover library, _data/covers.yml: photos that were
                                 reviewed by hand. Nothing outside that library is ever used.)
  date                          (from the file name, at noon, if empty)
It also turns a line that's just a YouTube link into the site's video embed, and prepares new
cover-library photos (crops to 16:9 at most 1600px wide, makes a .webp twin).

Set `new_cover: true` on a post (Pages CMS: "Pick a new cover photo") to get the next-best cover.
Fields he filled in himself are never overwritten.

Runs in GitHub Actions (.github/workflows/post-helper.yml) after every push that touches posts or covers.
Local run:  python _scripts/post_helper.py [--dry-run] [_posts/one-file.md ...]
Needs: pip install pyyaml pillow
AI (optional, it still works without): GITHUB_TOKEN (GitHub Models, free inside Actions) and/or
GEMINI_API_KEY (free tier, aistudio.google.com).
"""
from __future__ import annotations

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
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "_posts"
COVERS_YML = ROOT / "_data" / "covers.yml"
VOICE = ROOT / "_notes" / "voice-guide.md"
DRY = "--dry-run" in sys.argv
NOTES: list[str] = []  # summary lines for the Actions run page


def log(msg: str) -> None:
    print(msg, flush=True)
    NOTES.append(msg)


def warn(msg: str) -> None:
    """Also shows as a yellow annotation on the Actions run page (visible without signing in)."""
    log("  WARNING: " + msg)
    if os.environ.get("GITHUB_ACTIONS"):
        print("::warning title=Post helper::" + msg.replace("\n", " ").replace("%", "%25"), flush=True)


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


# ---------- AI (any OpenAI-compatible chat endpoint) ----------
def http(url: str, data: dict, headers: dict, timeout: int = 90) -> dict:
    req = urllib.request.Request(url, data=json.dumps(data).encode(), method="POST",
                                 headers={"User-Agent": "site-post-helper", "Content-Type": "application/json",
                                          "Accept": "application/json", **headers})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                try:
                    return json.loads(raw)
                except ValueError:  # say what actually came back, so a failure is diagnosable
                    raise RuntimeError(f"HTTP {r.status} from {urllib.parse.urlsplit(r.geturl()).netloc}{urllib.parse.urlsplit(r.geturl()).path} "
                                       f"({r.headers.get('Content-Type')}), not JSON: {raw[:160]!r}") from None
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}: {e.read()[:300]!r}") from None


def providers():
    if os.environ.get("GITHUB_TOKEN"):
        gh = "https://models.github.ai/inference/chat/completions"
        yield ("GitHub Models", gh, os.environ["GITHUB_TOKEN"], os.environ.get("POST_HELPER_MODEL", "openai/gpt-4.1-mini"))
        yield ("GitHub Models", gh, os.environ["GITHUB_TOKEN"], "openai/gpt-4o-mini")
        # Older GitHub Models endpoint (Azure-hosted), model names without the "openai/" prefix
        yield ("GitHub Models (legacy)", "https://models.inference.ai.azure.com/chat/completions", os.environ["GITHUB_TOKEN"], "gpt-4o-mini")
    if os.environ.get("GEMINI_API_KEY"):
        yield ("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
               os.environ["GEMINI_API_KEY"], os.environ.get("GEMINI_MODEL", "gemini-2.5-flash"))


def ask_json(system: str, user: str) -> dict | None:
    errors = []
    for name, url, key, model in providers():
        for strict in (True, False):  # some endpoints reject response_format: retry without it
            body = {"model": model, "temperature": 0.3,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            if strict:
                body["response_format"] = {"type": "json_object"}
            try:
                text = http(url, body, {"Authorization": f"Bearer {key}"})["choices"][0]["message"]["content"]
                return json.loads(text[text.index("{"): text.rindex("}") + 1])
            except Exception as e:
                errors.append(f"{name} {model}{'' if strict else ' (plain)'}: {e}")
    if errors:
        warn("AI unavailable, used the simple fallbacks. " + " | ".join(errors)[:900])
    return None


# ---------- cover library ----------
def library() -> list[dict]:
    if not COVERS_YML.exists():
        return []
    out = []
    for e in yaml.safe_load(COVERS_YML.read_text(encoding="utf-8")) or []:
        img = str((e or {}).get("image") or "")
        if img and (ROOT / img.lstrip("/")).exists():
            out.append({**e, "id": str(e.get("id") or Path(img).stem)})
    return out


def prepare_library() -> int:
    """New photos added through Pages CMS: crop to 16:9, at most 1600px wide, and make a .webp twin."""
    fixed = 0
    for e in library():
        f = ROOT / e["image"].lstrip("/")
        if f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        im = Image.open(f)
        w, h = im.size
        if w > 1600 or abs(w / h - 16 / 9) > 0.02:
            im = ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"), (min(1600, w), round(min(1600, w) * 9 / 16)), Image.LANCZOS)
            if not DRY:
                im.save(f, "PNG" if f.suffix.lower() == ".png" else ("WEBP" if f.suffix.lower() == ".webp" else "JPEG"),
                        **({"quality": 80, "optimize": True, "progressive": True} if f.suffix.lower() in (".jpg", ".jpeg") else {}))
            log(f"Cover library: cropped {f.name} to 16:9")
            fixed += 1
        twin = f.with_suffix(".webp")
        if f.suffix.lower() != ".webp" and not twin.exists():
            if not DRY:
                Image.open(f).convert("RGB").save(twin, "WEBP", quality=78, method=6)
            log(f"Cover library: made {twin.name}")
            fixed += 1
    return fixed


def cover_usage() -> dict[str, int]:
    used: dict[str, int] = {}
    for p in POSTS.glob("*.md"):
        src = str(read_post(p)[0].get("cover_source") or "")
        if src.startswith("library:"):
            used[src[8:]] = used.get(src[8:], 0) + 1
    return used


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def match_cover_offline(fm: dict, body: str, lib: list[dict], usage: dict, exclude: set[str]) -> dict | None:
    """No AI: the cover whose topics appear most in the post. Whole topic phrases count triple."""
    text = " ".join([str(fm.get("title", "")), " ".join(map(str, fm.get("tags") or [])), str(fm.get("category", "")), plain(body)]).lower()
    have = words(text)
    best, best_score = None, -1e9
    for e in lib:
        if e["id"] in exclude:
            continue
        topics = [str(t).lower() for t in e.get("topics") or []]
        score = sum(3 for t in topics if re.search(r"\b" + re.escape(t) + r"\b", text))
        score += 0.5 * len(have & words(" ".join(topics) + " " + str(e.get("about", ""))))
        score -= 0.75 * usage.get(e["id"], 0)
        if score > best_score:
            best, best_score = e, score
    return best


def apply_cover(fm: dict, e: dict) -> None:
    for k in ("image_alt", "image_credit", "image_credit_url", "image_site", "image_site_url",
              "image_license", "image_license_url", "cover_source"):
        fm.pop(k, None)
    vals = {"image": e["image"], "image_alt": e.get("alt") or "", "image_credit": e.get("credit") or "",
            "image_credit_url": e.get("credit_url") or "", "image_site": e.get("site") or "", "image_site_url": e.get("site_url") or "",
            "image_license": e.get("license") or "", "image_license_url": e.get("license_url") or "", "cover_source": f"library:{e['id']}"}
    fm.update({k: v for k, v in vals.items() if v})


# ---------- post metadata ----------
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


def metadata(fm: dict, body: str, path: Path, lib: list[dict], usage: dict, exclude: set[str]) -> dict:
    others, tags = site_index(path)
    voice = VOICE.read_text(encoding="utf-8") if VOICE.exists() else ""
    covers = "\n".join(f"{e['id']} | {e.get('about', '')} | {', '.join(map(str, e.get('topics') or []))} | used {usage.get(e['id'], 0)}x"
                       for e in lib if e["id"] not in exclude)
    system = f"""You prepare the metadata around a blog post on William Golovlev's site (an AI engineer's blog).
You never edit the post itself. Reply with one JSON object with exactly these keys:

"description": 1-2 sentences, at most 155 characters, for the blog card, Google results and link previews.
  Say what the post actually covers, specifically. Write it in William's voice (guide below): plain,
  first person where natural, a dash glued to the word ("this- that") instead of an em dash.
  Never use em dashes, hype ("game-changer", "unlock", "dive in", "crucial"), or claims the post doesn't make.
"category": exactly one of {json.dumps(categories())}.
"tags": 3-6 short topic tags a reader would search for. Reuse these existing tags verbatim when they fit:
  {json.dumps(tags[:80])}. Be specific ("Hierarchical RAG", "PyTorch"), never generic ("AI", "Technology").
"related": up to 3 slugs from the list of other posts below that a reader of this post would genuinely
  want next (same series, same topic, or the project it mentions). [] if none fit. Only slugs from the list.
"cover": the id of the cover photo below that best fits what the post is about, by meaning, not by a shared
  word (a post about AI agents fits "chain-gears" or "ethernet-cable", not anything about people). Among
  similar fits, prefer one used fewer times.

Cover photos (id | what it suits | topics | times used):
{covers}

William's voice guide:
{voice[:3000]}

Other posts (slug | title | about):
""" + "\n".join(f"{o['slug']} | {o['title']} | {o['about']}" for o in others)
    user = f"Title: {fm.get('title', '')}\n\nPost:\n{plain(body)[:9000]}"
    return ask_json(system, user) or {}


def needs_work(fm: dict, body: str) -> bool:
    return (any(empty(fm.get(k)) for k in ("date", "description", "category", "tags", "image"))
            or bool(fm.get("new_cover")) or bool(YT_LINE.search(body)))


def process(path: Path, lib: list[dict]) -> bool:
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

    want_cover = empty(fm.get("image")) or bool(fm.get("new_cover"))
    usage = cover_usage()
    current = str(fm.get("cover_source") or "")
    exclude = {current[8:]} if fm.get("new_cover") and current.startswith("library:") else set()
    want_meta = want_cover or any(empty(fm.get(k)) for k in ("description", "category", "tags")) or "related" not in fm
    meta = metadata(fm, body, path, lib, usage, exclude) if want_meta else {}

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
        fm["related"], changed = [s for s in meta["related"] if s in valid][:3], True  # [] = asked, none fit
        if fm["related"]:
            log(f"  related: {', '.join(fm['related'])}")

    if want_cover and lib:
        by_id = {e["id"]: e for e in lib}
        pick = by_id.get(str(meta.get("cover") or ""))
        how = "AI match"
        if not pick or pick["id"] in exclude:
            pick, how = match_cover_offline(fm, body, lib, usage, exclude), "topic-word match (no AI)"
        if pick:
            apply_cover(fm, pick)
            changed = True
            log(f"  cover: {pick['id']} ({how}): {pick.get('about', '')}")
    elif want_cover:
        warn("The cover library (_data/covers.yml) is empty, so no cover was set.")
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
    prepare_library()
    lib = library()
    done = 0
    for f in files:
        try:
            done += process(f, lib)
        except Exception as e:  # one bad post never blocks the others
            warn(f"{f.name}: FAILED: {e}")
    log(f"\nPosts updated: {done}" + (" (dry run, nothing written)" if DRY else ""))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write("## Post helper\n\n```\n" + "\n".join(NOTES) + "\n```\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
