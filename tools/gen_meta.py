#!/usr/bin/env python3
"""Write Unity .meta files with deterministic GUIDs (not run by default).

Unity treats a package installed from git as read-only and skips any asset
that has no .meta file next to it, so the sounds only appear in a project once
.meta files are committed. Each GUID is the MD5 of
"com.mascari4615.cc0-game-sfx/<path>", so running this again, on any machine,
gives the same GUIDs and references in projects stay valid.

    python tools/gen_meta.py           # write missing .meta files
    python tools/gen_meta.py --check   # list missing .meta files, exit 1 if any

Existing .meta files are never overwritten.
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = "com.mascari4615.cc0-game-sfx"
TEXT_EXT = {".txt", ".md", ".json", ".html", ".htm", ".xml", ".csv", ".yaml", ".bytes"}

FOLDER = """fileFormatVersion: 2
guid: {guid}
folderAsset: yes
DefaultImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""
AUDIO = """fileFormatVersion: 2
guid: {guid}
AudioImporter:
  externalObjects: {{}}
  serializedVersion: 7
  defaultSettings:
    serializedVersion: 2
    loadType: 0
    sampleRateSetting: 0
    sampleRateOverride: 44100
    compressionFormat: 1
    quality: 1
    conversionMode: 0
    preloadAudioData: 1
  platformSettingOverrides: {{}}
  forceToMono: 0
  normalize: 1
  loadInBackground: 0
  ambisonic: 0
  3D: 1
  userData:
  assetBundleName:
  assetBundleVariant:
"""
TEXT = """fileFormatVersion: 2
guid: {guid}
TextScriptImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""
DEFAULT = """fileFormatVersion: 2
guid: {guid}
DefaultImporter:
  externalObjects: {{}}
  userData:
  assetBundleName:
  assetBundleVariant:
"""


def hidden(rel):
    # Unity skips names starting with "." and ending with "~", and .meta files themselves.
    # Also skip what .gitignore keeps out of the repository, so no .meta is committed without its asset.
    return (any(p.startswith(".") or p.endswith("~") or p == "__pycache__" for p in rel.parts)
            or rel.suffix in (".meta", ".pyc"))


def assets():
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if not hidden(rel):
            yield p, rel


def template(p):
    if p.is_dir():
        return FOLDER
    ext = p.suffix.lower()
    if ext == ".wav":
        return AUDIO
    if ext in TEXT_EXT:
        return TEXT
    return DEFAULT


def main():
    check = "--check" in sys.argv
    missing = []
    for p, rel in assets():
        meta = p.with_name(p.name + ".meta")
        if meta.exists():
            continue
        missing.append(rel.as_posix())
        if not check:
            guid = hashlib.md5(f"{PACKAGE}/{rel.as_posix()}".encode("utf-8")).hexdigest()
            meta.write_text(template(p).format(guid=guid), encoding="utf-8", newline="\n")
    if check:
        for m in missing:
            print("missing", m)
        print(f"{len(missing)} missing .meta file(s)")
        return 1 if missing else 0
    print(f"wrote {len(missing)} .meta file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
