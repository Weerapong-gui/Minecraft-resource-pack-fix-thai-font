#!/usr/bin/env python3
"""Build the Thai font fix resource pack.

Minecraft Java has no Thai glyphs in its bitmap font, so Thai falls back to
unifont, which gives every vowel/tone mark its own advance (marks "float").
This pack adds a TTF provider with a Thai-only subset of Noto Sans Thai, whose
combining marks have zero advance and draw over the previous consonant.

Minecraft does no OpenType shaping, so the GSUB rule that raises a tone mark
above an upper vowel (e.g. ที่) never runs. We remap the tone marks to their
raised ".small" glyphs so they never collide with upper vowels.

Usage: .venv/bin/python build.py   ->  dist/thai-font-pack.zip + dist/thai-font-pack.sha1
"""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
SRC_FONT = ROOT / "src-font" / "NotoSansThai-Regular.ttf"
PACK_DIR = ROOT / "pack"
DIST = ROOT / "dist"
FONT_OUT = PACK_DIR / "assets" / "thaifix" / "font" / "thai.ttf"

# Resource pack format for Minecraft 26.3 (version.json -> pack_version.resource_major)
PACK_FORMAT = 97

# TTF rendering knobs; tune from in-game screenshots.
TTF_SIZE = 11.0
TTF_SHIFT = [0.0, 1.0]
TTF_OVERSAMPLE = 4.0

THAI_RANGE = range(0x0E01, 0x0E5C)
# Tone marks / thanthakhat -> raised variants so they clear upper vowels.
RAISED_MARKS = {0x0E48: "uni0E48.small", 0x0E49: "uni0E49.small", 0x0E4A: "uni0E4A.small",
                0x0E4B: "uni0E4B.small", 0x0E4C: "uni0E4C.small"}


def build_font() -> None:
    font = TTFont(SRC_FONT)

    opts = subset.Options()
    opts.layout_features = []  # Minecraft ignores OpenType layout anyway
    opts.name_IDs = ["*"]       # keep copyright/license names (OFL)
    opts.notdef_outline = True
    opts.glyph_names = True     # keep "uniXXXX.small" names for the remap below
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=list(THAI_RANGE), glyphs=list(RAISED_MARKS.values()))
    sub.subset(font)

    # Remap after subsetting: the subsetter rebuilds cmap from the original mapping.
    for table in font["cmap"].tables:
        if table.isUnicode():
            for cp, glyph in RAISED_MARKS.items():
                if cp in table.cmap:
                    table.cmap[cp] = glyph

    FONT_OUT.parent.mkdir(parents=True, exist_ok=True)
    font.save(FONT_OUT)


def ttf_provider() -> dict:
    return {"type": "ttf", "file": "thaifix:thai.ttf", "size": TTF_SIZE,
            "shift": TTF_SHIFT, "oversample": TTF_OVERSAMPLE}


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_pack() -> None:
    if PACK_DIR.exists():
        shutil.rmtree(PACK_DIR)
    build_font()

    write_json(PACK_DIR / "pack.mcmeta", {"pack": {
        "description": "Thai font fix (สระไม่ลอย)",
        "min_format": PACK_FORMAT, "max_format": PACK_FORMAT}})

    # Same provider order as vanilla 26.3, with Thai inserted before unifont.
    write_json(PACK_DIR / "assets/minecraft/font/default.json", {"providers": [
        {"type": "reference", "id": "minecraft:include/space"},
        {"type": "reference", "id": "minecraft:include/default", "filter": {"uniform": False}},
        ttf_provider(),
        {"type": "reference", "id": "minecraft:include/unifont"},
    ]})
    write_json(PACK_DIR / "assets/minecraft/font/uniform.json", {"providers": [
        {"type": "reference", "id": "minecraft:include/space"},
        ttf_provider(),
        {"type": "reference", "id": "minecraft:include/unifont"},
    ]})

    shutil.copy(ROOT / "src-font" / "OFL.txt", PACK_DIR / "assets/thaifix/font/OFL.txt")


def zip_pack() -> str:
    DIST.mkdir(exist_ok=True)
    out = DIST / "thai-font-pack.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(PACK_DIR.rglob("*")):
            if f.is_file():
                info = zipfile.ZipInfo(str(f.relative_to(PACK_DIR)), date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, f.read_bytes())  # fixed timestamps -> reproducible sha1
    sha1 = hashlib.sha1(out.read_bytes()).hexdigest()
    (DIST / "thai-font-pack.sha1").write_text(sha1 + "\n")
    return sha1


if __name__ == "__main__":
    build_pack()
    print("sha1:", zip_pack())
