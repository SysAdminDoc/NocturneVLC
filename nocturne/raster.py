"""Pixel drawing for skin assets.

Shapes are drawn 4x oversized on an opaque background and reduced, so edges are smooth with no dark
fringe. Icons (resvg) and text (FreeType through Pillow) are rendered at their final size afterwards,
which keeps them as crisp as the platform renders them.
"""
from __future__ import annotations

import io
import math
import re
from functools import lru_cache
from pathlib import Path

import resvg_py
from PIL import Image, ImageDraw, ImageFont

PKG = Path(__file__).resolve().parent
ICON_DIR = PKG / "icons"
FONT_DIR = PKG / "fonts"
SS = 4


def rgba(color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def flatten(img: Image.Image, matte: str) -> Image.Image:
    """Bake soft edges onto the color the bitmap will sit on and make alpha all-or-nothing.

    skins2 on Windows only alpha-blends text and playlist item images. Images, buttons and slider
    knobs go through a binary clip mask, so a pixel with partial alpha comes out as a dark premultiplied
    value. Fully transparent pixels stay transparent (holes in the mask)."""
    base = Image.new("RGBA", img.size, rgba(matte))
    base.alpha_composite(img)
    base.putalpha(img.getchannel("A").point(lambda v: 255 if v else 0))
    return base


def has_partial_alpha(img: Image.Image) -> bool:
    lo, hi = img.getchannel("A").point(lambda v: 255 if 0 < v < 255 else 0).getextrema()
    return hi > 0


@lru_cache(maxsize=None)
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


@lru_cache(maxsize=None)
def _icon_png(name: str, size: int, color: str, stroke: float) -> bytes:
    svg = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
    svg = svg.replace("currentColor", color)
    svg = re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{stroke}"', svg)
    return bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size))


def icon(name: str, size: int, color: str, stroke: float = 2.0) -> Image.Image:
    return Image.open(io.BytesIO(_icon_png(name, size, color, stroke))).convert("RGBA")


class Canvas:
    """An opaque image built from supersampled shapes, then icons and text on top."""

    def __init__(self, w: int, h: int, bg: str | None, alpha_bg: bool = False):
        self.w, self.h = w, h
        fill = (0, 0, 0, 0) if bg is None else rgba(bg)
        self.big = Image.new("RGBA", (w * SS, h * SS), fill)
        self.draw = ImageDraw.Draw(self.big)
        self.later: list = []

    # supersampled shapes; coordinates are final pixels (floats allowed)
    def _b(self, *v):
        return [round(x * SS) for x in v]

    def rect(self, x, y, w, h, fill):
        self.draw.rectangle(self._b(x, y, x + w, y + h), fill=rgba(fill) if isinstance(fill, str) else fill)
        return self

    def rrect(self, x, y, w, h, r, fill, outline=None, width=1.0):
        box = self._b(x, y, x + w, y + h)
        box[2] -= 1
        box[3] -= 1
        f = rgba(fill) if isinstance(fill, str) else fill
        if not outline:
            self.draw.rounded_rectangle(box, radius=round(r * SS), fill=f)
            return self
        # two nested fills instead of a stroked outline: Pillow's stroked corners leave hairline gaps where
        # the arcs meet the straight edges, which show up as dark notches after the reduce
        o = rgba(outline) if isinstance(outline, str) else outline
        k = round(width * SS)
        self.draw.rounded_rectangle(box, radius=round(r * SS), fill=o)
        inner = [box[0] + k, box[1] + k, box[2] - k, box[3] - k]
        self.draw.rounded_rectangle(inner, radius=max(0, round(r * SS) - k), fill=f)
        return self

    def ellipse(self, cx, cy, r, fill, outline=None, width=1.0):
        o = rgba(outline) if outline else None
        self.draw.ellipse(self._b(cx - r, cy - r, cx + r, cy + r), fill=rgba(fill) if fill else None,
                          outline=o, width=round(width * SS) if o else 0)
        return self

    def polygon(self, pts, fill):
        self.draw.polygon([tuple(round(c * SS) for c in p) for p in pts], fill=rgba(fill))
        return self

    def line(self, pts, color, width):
        self.draw.line([tuple(round(c * SS) for c in p) for p in pts], fill=rgba(color), width=max(1, round(width * SS)))
        return self

    # native-resolution layers, applied after the reduce
    def icon(self, name, size, color, cx, cy, stroke=2.0):
        self.later.append(("img", icon(name, size, color, stroke), cx - size / 2, cy - size / 2))
        return self

    def paste(self, img: Image.Image, x, y):
        self.later.append(("img", img, x, y))
        return self

    def text(self, s, font_name, size, color, x, y, anchor="ls", tracking=0.0):
        self.later.append(("text", s, font_name, size, color, x, y, anchor, tracking))
        return self

    def crisp_rect(self, x, y, w, h, color):
        """A rectangle on whole pixels, drawn after the reduce (hairlines, caption glyphs)."""
        self.later.append(("crisp", x, y, w, h, color))
        return self

    def image(self) -> Image.Image:
        out = self.big.reduce(SS)
        for item in self.later:
            kind = item[0]
            if kind == "img":
                _, img, x, y = item
                layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
                layer.paste(img, (round(x), round(y)))
                out = Image.alpha_composite(out, layer)
            elif kind == "crisp":
                _, x, y, w, h, color = item
                ImageDraw.Draw(out).rectangle([x, y, x + w - 1, y + h - 1], fill=rgba(color))
            else:
                _, s, font_name, size, color, x, y, anchor, tracking = item
                f = font(font_name, size)
                layer = Image.new("RGBA", out.size, rgba(color, 0))
                d = ImageDraw.Draw(layer)
                if tracking:
                    pen = x
                    for ch in s:
                        d.text((pen, y), ch, font=f, fill=rgba(color), anchor=anchor)
                        pen += f.getlength(ch) + tracking
                else:
                    d.text((x, y), s, font=f, fill=rgba(color), anchor=anchor)
                out = Image.alpha_composite(out, layer)
        return out


def text_width(s: str, font_name: str, size: int, tracking: float = 0.0) -> float:
    f = font(font_name, size)
    if tracking:
        return sum(f.getlength(ch) for ch in s) + tracking * (len(s) - 1)
    return f.getlength(s)


def cap_height(font_name: str, size: int) -> float:
    """Cap height in pixels (Inter: 1490/2048 em)."""
    return _cap_units(font_name) * size


@lru_cache(maxsize=None)
def _cap_units(font_name: str) -> float:
    from fontTools.ttLib import TTFont

    f = TTFont(str(FONT_DIR / font_name), lazy=True)
    return f["OS/2"].sCapHeight / f["head"].unitsPerEm


# ---- transport glyphs (filled, geometric) -------------------------------------------------------

def glyph_play(c: Canvas, cx, cy, size, color):
    h = size
    w = size * 0.86
    x0 = cx - w * 0.42
    c.polygon([(x0, cy - h / 2), (x0 + w, cy), (x0, cy + h / 2)], color)


def glyph_pause(c: Canvas, cx, cy, size, color):
    bw = size * 0.3
    gap = size * 0.26
    r = bw * 0.28
    c.rrect(cx - gap / 2 - bw, cy - size / 2, bw, size, r, color)
    c.rrect(cx + gap / 2, cy - size / 2, bw, size, r, color)


def glyph_stop(c: Canvas, cx, cy, size, color):
    s = size * 0.82
    c.rrect(cx - s / 2, cy - s / 2, s, s, s * 0.16, color)


def glyph_skip(c: Canvas, cx, cy, size, color, forward: bool):
    h = size * 0.9
    tri_w = size * 0.68
    bar_w = size * 0.15
    total = tri_w + bar_w + size * 0.04
    left = cx - total / 2
    if forward:
        c.polygon([(left, cy - h / 2), (left + tri_w, cy), (left, cy + h / 2)], color)
        c.rrect(left + total - bar_w, cy - h / 2, bar_w, h, bar_w * 0.3, color)
    else:
        c.rrect(left, cy - h / 2, bar_w, h, bar_w * 0.3, color)
        x1 = left + total
        c.polygon([(x1, cy - h / 2), (x1 - tri_w, cy), (x1, cy + h / 2)], color)


def cone(c: Canvas, cx, top, height, with_base=True):
    """A flat traffic cone: orange body, two light bands, a base plate."""
    from . import palette as P

    base_h = height * 0.12 if with_base else 0
    body_h = height - base_h
    tip_w = height * 0.12
    foot_w = height * 0.62
    bottom = top + body_h

    def at(t):  # half width at fraction t of the body height
        return (tip_w + (foot_w - tip_w) * t) / 2

    def inner(t):  # where the shaded right side starts, at fraction t
        return cx + at(0) * 0.2 + (at(1) * 0.35 - at(0) * 0.2) * t

    bands = ((0.28, 0.42), (0.6, 0.74))
    c.polygon([(cx - at(0), top), (cx + at(0), top), (cx + at(1), bottom), (cx - at(1), bottom)], P.CONE_ORANGE)
    c.polygon([(inner(0), top), (cx + at(0), top), (cx + at(1), bottom), (inner(1), bottom)], P.CONE_SHADE)
    for t0, t1 in bands:
        y0, y1 = top + body_h * t0, top + body_h * t1
        c.polygon([(cx - at(t0), y0), (inner(t0), y0), (inner(t1), y1), (cx - at(t1), y1)], P.CONE_STRIPE)
        c.polygon([(inner(t0), y0), (cx + at(t0), y0), (cx + at(t1), y1), (inner(t1), y1)], "#D2D2D8")
    if with_base:
        bw = foot_w * 1.32
        c.rrect(cx - bw / 2, bottom - height * 0.01, bw, base_h, base_h * 0.35, P.CONE_SHADE)
