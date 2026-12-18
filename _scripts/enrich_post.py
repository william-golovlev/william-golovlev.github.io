"""Optional local helper: asks Gemini (free tier) for FORMATTING SUGGESTIONS on a post.
It never edits the post and never writes prose. You read the list and apply what you like.

  set GEMINI_API_KEY=your-key        (PowerShell: $env:GEMINI_API_KEY="...")  never commit the key
  python _scripts/enrich_post.py _posts/2026-09-10-sql-window.md
  python _scripts/enrich_post.py _posts/x.md --dry-run    (shows what would be sent, no network)

Suggestions: code that should be fenced (with language), spots for a callout / chart / table /
click-to-open, and where a picture would help. Parts are listed in README.md > Article parts.
"""
import json, os, sys, urllib.request

PROMPT = """You review a blog post (Markdown) for FORMATTING ONLY. Do not rewrite, add or invent any text.
Return JSON: a list of objects {"quote": "<exact short text from the post>", "suggestion": one of
"fence_code", "callout", "table", "chart", "details", "figure", "heading", "why": "<one short reason>",
"language": "<for fence_code, e.g. sql, python>"}. Only suggest where it clearly helps. Max 12 items.
"chart" only if the post already states numbers to compare. POST:
"""

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    text = open(args[0], encoding="utf-8").read()
    prompt = PROMPT + text
    if "--dry-run" in sys.argv:
        print(f"Would send {len(prompt)} characters to Gemini.\n{prompt[:400]}...")
        return
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("Set GEMINI_API_KEY first (see the top of this file).")
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json"}}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=60) as r:
        out = json.load(r)
    items = json.loads(out["candidates"][0]["content"]["parts"][0]["text"])
    for i, s in enumerate(items, 1):
        print(f'{i}. [{s.get("suggestion")}{" " + s["language"] if s.get("language") else ""}] "{s.get("quote","")[:90]}"\n   {s.get("why","")}')
    print("\nNothing was changed. Apply what you want by hand.")

if __name__ == "__main__":
    main()
