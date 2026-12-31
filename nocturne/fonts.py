"""Font copies tuned for VLC's skin engine.

The skin engine sizes a text bitmap from the font's ascender and descender and draws playlist text at the
bottom of each row. A copy of Inter with adjusted vertical metrics makes that bitmap exactly one row
tall with the capitals centered, so rows can be roomy. The time font maps digits to Inter's tabular
figures so counters don't wobble. Modified copies get their own family name, as the OFL asks.
"""
from __future__ import annotations

import io
import math

from fontTools.ttLib import TTFont

from .raster import FONT_DIR


def _load(name: str) -> TTFont:
    # keep Inter's own head.modified: fontTools stamps the save time by default, so no two builds matched
    return TTFont(str(FONT_DIR / name), recalcTimestamp=False)


def _rename(f: TTFont, family: str) -> None:
    style = "Regular"
    for rec in f["name"].names:
        if rec.nameID == 2:
            style = rec.toUnicode()
            break
    full = f"{family} {style}" if style != "Regular" else family
    ps = (family + "-" + style).replace(" ", "")
    for rec in f["name"].names:
        if rec.nameID in (1, 16):
            rec.string = family
        elif rec.nameID == 4:
            rec.string = full
        elif rec.nameID == 6:
            rec.string = ps
        elif rec.nameID == 3:
            rec.string = f"Nocturne:{ps}"


def _set_vertical(f: TTFont, asc_units: int, desc_units: int) -> None:
    hhea, os2 = f["hhea"], f["OS/2"]
    hhea.ascent, hhea.descent, hhea.lineGap = asc_units, desc_units, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = asc_units, desc_units, 0
    os2.usWinAscent, os2.usWinDescent = max(asc_units, 0), max(-desc_units, 0)


def _tabular_digits(f: TTFont) -> None:
    gsub = f["GSUB"].table
    mapping: dict[str, str] = {}
    for rec in gsub.FeatureList.FeatureRecord:
        if rec.FeatureTag != "tnum":
            continue
        for index in rec.Feature.LookupListIndex:
            lookup = gsub.LookupList.Lookup[index]
            for sub in lookup.SubTable:
                if lookup.LookupType == 7:
                    sub = sub.ExtSubTable
                if hasattr(sub, "mapping"):
                    mapping.update(sub.mapping)
    if not mapping:
        raise RuntimeError("font has no tnum substitutions")
    for table in f["cmap"].tables:
        for cp, glyph in list(table.cmap.items()):
            # the hyphen keeps its own width: in the time left ("-01:22") a digit-wide cell reads as "- 01:22"
            if glyph in mapping and cp != 0x2D:
                table.cmap[cp] = mapping[glyph]


def _bytes(f: TTFont) -> bytes:
    buf = io.BytesIO()
    f.save(buf)
    return buf.getvalue()


def row_font(source: str, size_px: int, row_px: int) -> tuple[bytes, int, int]:
    """Inter with metrics that make a `row_px - 1` tall text bitmap with capitals centered in the row.

    Returns the font bytes and the ascender/descender in pixels that FreeType will report.
    """
    f = _load(source)
    upm = f["head"].unitsPerEm
    cap = f["OS/2"].sCapHeight * size_px / upm
    text_h = row_px - 1
    asc_px = round(row_px / 2 + cap / 2 - 1)
    desc_px = asc_px - text_h  # negative
    asc_units = math.floor(asc_px * upm / size_px)
    desc_units = math.ceil(desc_px * upm / size_px)
    _set_vertical(f, asc_units, desc_units)
    _rename(f, "Nocturne Row")
    return _bytes(f), asc_px, desc_px


def time_font(source: str) -> bytes:
    f = _load(source)
    _tabular_digits(f)
    _rename(f, "Nocturne Time")
    return _bytes(f)


def metrics_px(font_bytes: bytes, size_px: int) -> tuple[int, int]:
    """(ascender, descender) in whole pixels as FreeType rounds them (descender is negative)."""
    from PIL import ImageFont

    asc, desc = ImageFont.truetype(io.BytesIO(font_bytes), size_px).getmetrics()
    return asc, -desc
