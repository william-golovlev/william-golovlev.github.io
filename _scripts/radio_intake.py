"""Radio intake: makes every track in _data/radio.yml ready to play.

In Pages CMS ("Radio") William adds a track to a station's list and uploads its audio file right there
(WAV, MP3, FLAC, M4A...). It lands in assets/radio/. For every track this then:
  1. converts audio that isn't ready yet to a 192 kbps mp3 at a steady loudness (so every track plays
     at the same volume) -> assets/radio/<title-slug>.mp3, and deletes the original upload.
     "Ready" = an mp3 carrying the comment tag below, so nothing is converted twice.
  2. stores the file as /assets/radio/x.mp3, the form Pages CMS expects (a bare x.mp3 shows as an error there)
  3. turns a YouTube link in the youtube field into its id
  4. switches a station's "Coming soon." line to "Always on." once it has tracks (and back when emptied)

Runs in GitHub Actions (.github/workflows/radio-intake.yml) after every save to the radio.
Local run: python _scripts/radio_intake.py      Needs: ffmpeg + ffprobe on PATH, pip install ruamel.yaml
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parent.parent
RADIO_YML = ROOT / "_data" / "radio.yml"
AUDIO = ROOT / "assets" / "radio"
TAG = "chillout-fm-ready"
NOTES: list[str] = []


def log(msg: str) -> None:
    print(msg, flush=True)
    NOTES.append(msg)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "track"


def ready(f: Path) -> bool:
    if f.suffix.lower() != ".mp3":
        return False
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "default=nw=1:nk=1", str(f)],
                         capture_output=True, text=True)
    return TAG in out.stdout


def convert(src: Path, dest: Path) -> None:
    tmp = dest.with_name(dest.stem + ".converting.mp3")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-vn", "-map_metadata", "-1",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
                    "-metadata", f"comment={TAG}", str(tmp)], check=True)
    tmp.replace(dest)


def main() -> int:
    y = YAML()
    y.preserve_quotes = True
    y.width = 4096
    y.indent(mapping=2, sequence=4, offset=2)
    radio = y.load(RADIO_YML.read_text(encoding="utf-8"))
    changed, failed = False, 0
    in_use = {Path(str(t.get("file") or "")).name for st in radio["stations"] for t in (st.get("tracks") or [])}

    for st in radio["stations"]:
        tracks = st.get("tracks") or []
        for t in tracks:
            title = str(t.get("title") or "").strip() or "Untitled"
            src = AUDIO / Path(str(t.get("file") or "")).name
            if not str(t.get("file") or "").strip() or not src.is_file():
                log(f"PROBLEM: '{title}' on {st.get('name')}: its audio file '{t.get('file')}' isn't in assets/radio. Upload it again.")
                failed += 1
                continue
            if not ready(src):
                name, n = slugify(title), 2
                while (AUDIO / f"{name}.mp3").exists() and (AUDIO / f"{name}.mp3") != src or f"{name}.mp3" in in_use - {src.name}:
                    name, n = f"{slugify(title)}-{n}", n + 1
                dest = AUDIO / f"{name}.mp3"
                try:
                    convert(src, dest)
                except (subprocess.CalledProcessError, FileNotFoundError) as e:
                    log(f"PROBLEM: '{title}': couldn't convert {src.name} ({e}). Is it a real audio file?")
                    failed += 1
                    continue
                if src != dest:
                    src.unlink()
                log(f"'{title}' ({st.get('name')}): {src.name} -> {dest.name}, {dest.stat().st_size / 1e6:.1f} MB at steady volume.")
                src = dest
            if t.get("file") != f"/assets/radio/{src.name}":  # the form Pages CMS itself saves
                t["file"], changed = f"/assets/radio/{src.name}", True
            yt = str(t.get("youtube") or "").strip()
            m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", yt)
            if m and yt != m.group(1):
                t["youtube"], changed = m.group(1), True
        accent = str(st.get("accent") or "").lower()
        if tracks and accent.startswith("coming soon"):
            st["accent"], changed = "Always on.", True
        elif not tracks and accent.startswith("always on"):
            st["accent"], changed = "Coming soon.", True
        if hasattr(st.get("tracks"), "fa") and tracks:
            st["tracks"].fa.set_block_style()  # an emptied-then-refilled `tracks: []` would otherwise stay inline

    if changed or NOTES:
        with RADIO_YML.open("w", encoding="utf-8", newline="\n") as f:
            y.dump(radio, f)
    if not NOTES:
        print("Every track is ready.")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write("## Radio intake\n\n" + ("\n".join(f"- {n}" for n in NOTES) or "Every track is ready.") + "\n")
    for n in NOTES:
        if n.startswith("PROBLEM") and os.environ.get("GITHUB_ACTIONS"):
            print("::warning title=Radio::" + n, flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
