"""Radio intake: turns "Add a song" requests from Pages CMS into radio tracks.

Pages CMS saves each request as _radio_inbox/<name>.md (title, station, audio, ...) and the uploaded
audio in assets/radio-inbox/. For each request this:
  1. converts the audio (wav, flac, m4a, mp3, ...) to a 192 kbps mp3 at a steady loudness
     (so every track on the radio plays at the same volume) -> assets/radio/<title-slug>.mp3
  2. adds the track to that station in _data/radio.yml (top or bottom), keeping the file's comments
  3. deletes the request and the uploaded original

Runs in GitHub Actions (.github/workflows/radio-intake.yml). Local run: python _scripts/radio_intake.py
Needs: ffmpeg on PATH, pip install pyyaml ruamel.yaml
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import yaml
from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parent.parent
INBOX = ROOT / "_radio_inbox"
RADIO_YML = ROOT / "_data" / "radio.yml"
OUT_DIR = ROOT / "assets" / "radio"
NOTES: list[str] = []


def log(msg: str) -> None:
    print(msg, flush=True)
    NOTES.append(msg)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "track"


def read_request(path: Path) -> dict:
    text = path.read_text(encoding="utf-8-sig")
    m = re.match(r"\A---\s*\n(.*?)\n---", text, re.S)
    return (yaml.safe_load(m.group(1) if m else text) or {})


def convert(src: Path, dest: Path) -> None:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-vn", "-map_metadata", "-1",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(dest)]
    subprocess.run(cmd, check=True)


def main() -> int:
    requests = sorted(INBOX.glob("*.md")) + sorted(INBOX.glob("*.yml"))
    if not requests:
        print("No song requests.")
        return 0

    y = YAML()
    y.preserve_quotes = True
    y.width = 4096
    y.indent(mapping=2, sequence=4, offset=2)
    radio = y.load(RADIO_YML.read_text(encoding="utf-8"))
    stations = {st["id"]: st for st in radio["stations"]}
    failed = 0

    for req in requests:
        r = read_request(req)
        title = str(r.get("title") or "").strip()
        station = str(r.get("station") or "").strip()
        audio = str(r.get("audio") or "").strip()
        where = f"{req.name} ({title or 'no title'})"
        src = ROOT / audio.lstrip("/") if audio else None
        problems = []
        if not title:
            problems.append("no title")
        if station not in stations:
            problems.append(f"station '{station}' isn't one of {', '.join(stations)}")
        if not src or not src.is_file():
            problems.append(f"audio file '{audio}' wasn't found (upload it in the form's audio field)")
        if problems:
            log(f"SKIPPED {where}: " + "; ".join(problems) + ". Fix the request in Pages CMS and save again.")
            failed += 1
            continue

        name, n = slugify(title), 2
        while (OUT_DIR / f"{name}.mp3").exists():
            name, n = f"{slugify(title)}-{n}", n + 1
        dest = OUT_DIR / f"{name}.mp3"
        try:
            convert(src, dest)
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            log(f"SKIPPED {where}: couldn't convert the audio ({e}). Is it a real audio file?")
            failed += 1
            continue

        track = {"title": title}
        if r.get("note"):
            track["note"] = str(r["note"])
        track["file"] = dest.name
        yt = str(r.get("youtube") or "").strip()
        m = re.search(r"(?:v=|youtu\.be/|^)([\w-]{11})(?:\W|$)", yt)
        if m:
            track["youtube"] = m.group(1)

        st = stations[station]
        if st.get("tracks") is None or not hasattr(st["tracks"], "insert"):
            st["tracks"] = []
        tracks = st["tracks"]
        if hasattr(tracks, "fa"):
            tracks.fa.set_block_style()  # an empty `tracks: []` would otherwise stay inline
        if str(r.get("position") or "").lower().startswith("top"):
            tracks.insert(0, track)
        else:
            tracks.append(track)
        if str(st.get("accent") or "").lower().startswith("coming soon"):
            st["accent"] = "Always on."

        mb = dest.stat().st_size / 1e6
        log(f"Added '{title}' to {st.get('name', station)} ({'top' if str(r.get('position') or '').lower().startswith('top') else 'bottom'}) "
            f"as assets/radio/{dest.name} ({mb:.1f} MB).")
        req.unlink()
        if src.resolve() != dest.resolve():
            src.unlink()

    with RADIO_YML.open("w", encoding="utf-8", newline="\n") as f:
        y.dump(radio, f)

    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write("## Radio intake\n\n" + "\n".join(f"- {n}" for n in NOTES) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
