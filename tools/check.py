#!/usr/bin/env python3
"""Check that catalog.json matches the files in sounds/.

Standard library only. Run from anywhere:

    python tools/check.py

Checks: every catalog entry has a file and every file has an entry, SHA-256,
WAV header (channels, sample rate, bit depth, duration), unique ids and paths,
no duplicate audio, no silent file, path naming, and that LICENSE is present.
Exits 1 on any failure.
"""
import array
import hashlib
import json
import math
import re
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SILENCE_DBFS = -60.0
NAME_RE = re.compile(r"sounds/[a-z0-9]+(?:-[a-z0-9]+)*/[a-z0-9]+(?:-[a-z0-9]+)*\.wav")

errors = []


def fail(msg):
    errors.append(msg)


def peak_dbfs(path):
    with wave.open(str(path), "rb") as w:
        width = w.getsampwidth()
        frames = w.readframes(w.getnframes())
    if width == 3:
        n = len(frames) // 3
        buf = bytearray(n * 4)
        buf[1::4] = frames[0::3]
        buf[2::4] = frames[1::3]
        buf[3::4] = frames[2::3]
        a = array.array("i")
        a.frombytes(bytes(buf))
        full = 2 ** 31
    elif width == 2:
        a = array.array("h")
        a.frombytes(frames)
        full = 2 ** 15
    elif width == 4:
        a = array.array("i")
        a.frombytes(frames)
        full = 2 ** 31
    else:
        raise ValueError(f"unsupported sample width {width}")
    if sys.byteorder != "little":
        a.byteswap()
    if not a:
        return -math.inf
    peak = max(max(a), -min(a))
    return -math.inf if peak == 0 else 20 * math.log10(peak / full)


def check_meta():
    """Once any Unity .meta file is present, every asset needs one, with a unique GUID.

    With no .meta files at all the package is not ready for a Unity git install yet;
    that is reported as a note, not a failure.
    """
    metas = [p for p in ROOT.rglob("*.meta") if not any(x.startswith(".") for x in p.relative_to(ROOT).parts)]
    if not metas:
        print("note: no .meta files; Unity skips assets of a git package without them (see tools/gen_meta.py)")
        return
    guids = {}
    for m in metas:
        target = m.with_name(m.name[:-5])
        rel = m.relative_to(ROOT).as_posix()
        if not target.exists():
            fail(f".meta without asset: {rel}")
        found = re.search(r"^guid: ([0-9a-f]{32})$", m.read_text(encoding="utf-8"), re.M)
        if not found:
            fail(f".meta without guid: {rel}")
        elif found.group(1) in guids:
            fail(f"duplicate guid {found.group(1)}: {rel} and {guids[found.group(1)]}")
        else:
            guids[found.group(1)] = rel
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT)
        if any(x.startswith(".") or x.endswith("~") or x == "__pycache__" for x in rel.parts):
            continue
        if p.suffix in (".meta", ".pyc"):
            continue
        if not p.with_name(p.name + ".meta").exists():
            fail(f"asset without .meta: {rel.as_posix()}")


def main():
    if not (ROOT / "LICENSE").is_file():
        fail("LICENSE missing")
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    sounds = catalog["sounds"]
    if catalog.get("count") != len(sounds):
        fail(f"count field {catalog.get('count')} != {len(sounds)} entries")

    on_disk = {p.relative_to(ROOT).as_posix() for p in (ROOT / "sounds").rglob("*") if p.is_file() and p.suffix != ".meta"}
    listed = [s["path"] for s in sounds]
    for p in sorted(on_disk - set(listed)):
        fail(f"file not in catalog: {p}")
    for p in sorted(set(listed) - on_disk):
        fail(f"catalog entry without file: {p}")
    for field in ("id", "path"):
        seen = {}
        for s in sounds:
            if s[field] in seen:
                fail(f"duplicate {field}: {s[field]}")
            seen[s[field]] = True

    cat_counts = {}
    hashes = {}
    for s in sounds:
        rel = s["path"]
        cat_counts[s["category"]] = cat_counts.get(s["category"], 0) + 1
        if not NAME_RE.fullmatch(rel):
            fail(f"bad path name: {rel}")
        if rel.split("/")[1] != s["category"]:
            fail(f"category does not match folder: {rel}")
        if Path(rel).stem != s["id"]:
            fail(f"id does not match file name: {rel}")
        path = ROOT / rel
        if not path.is_file():
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != s["sha256"]:
            fail(f"sha256 mismatch: {rel}")
        if digest in hashes:
            fail(f"duplicate audio: {rel} == {hashes[digest]}")
        hashes[digest] = rel
        try:
            with wave.open(str(path), "rb") as w:
                ch, sr, width, n = w.getnchannels(), w.getframerate(), w.getsampwidth(), w.getnframes()
            peak = peak_dbfs(path)
        except Exception as e:  # broken or unreadable file
            fail(f"cannot read WAV: {rel}: {e}")
            continue
        if ch != s["channels"]:
            fail(f"channels {ch} != {s['channels']}: {rel}")
        if sr != s["sample_rate"]:
            fail(f"sample rate {sr} != {s['sample_rate']}: {rel}")
        if width * 8 != s["bit_depth"]:
            fail(f"bit depth {width * 8} != {s['bit_depth']}: {rel}")
        if abs(n / sr - s["duration"]) > 0.002:
            fail(f"duration {n / sr:.4f} != {s['duration']}: {rel}")
        if peak < SILENCE_DBFS:
            fail(f"silent ({peak:.1f} dBFS): {rel}")
        if abs(peak - s["sample_peak_dbfs"]) > 0.2:
            fail(f"peak {peak:.2f} != catalog {s['sample_peak_dbfs']}: {rel}")

    for c in catalog.get("categories", []):
        if cat_counts.get(c["id"], 0) != c["count"]:
            fail(f"category count {c['id']}: {cat_counts.get(c['id'], 0)} != {c['count']}")
    if {c["id"] for c in catalog.get("categories", [])} != set(cat_counts):
        fail("category list does not match sounds")

    check_meta()

    if errors:
        for e in errors:
            print("FAIL", e)
        print(f"{len(errors)} problem(s)")
        return 1
    print(f"OK: {len(sounds)} sounds in {len(cat_counts)} categories, hashes, headers, peaks and names match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
