"""Colors. Dark is sampled from the approved concept (design/concepts/concept-a-2.png); Light and True black
are built from it. The names below hold the dark colors until use() swaps in another variant for a build."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager

TITLE_BG = "#131316"
MENU_BG = "#19191D"
SIDEBAR_BG = "#161619"
LIST_BG = "#131317"
CONTROLS_BG = "#16161A"
STAGE_BG = "#111113"
TILE_BG = "#1E1E22"
TILE_EDGE = "#2C2C31"

HAIRLINE = "#2A2A2F"
HOVER = "#26262B"
PRESS = "#2F2F35"
SELECTION = "#35271C"
GRIP = "#2E2E34"  # the playlist scrollbar's handle at rest

ACCENT = "#FF8800"
ACCENT_HOVER = "#FF9A2E"
ACCENT_PRESS = "#E57A00"
ON_ACCENT = "#161618"

TEXT = "#E8E8EB"
TEXT_2 = "#BDBDC4"
TEXT_3 = "#8A8A93"
TEXT_STRONG = "#FFFFFF"  # a label under the pointer
TRACK = "#64646A"
TRACK_HOVER = "#78787F"
CLOSE_HOVER = "#C42B1C"
CLOSE_PRESS = "#A52314"
FSC_MATTE = "#0A0A0B"  # what the fullscreen controller floats over: dark video
WHITE = "#FFFFFF"

CONE_ORANGE = "#FF8800"
CONE_SHADE = "#E06F00"
CONE_STRIPE = "#F4F4F6"

DARK = {k: v for k, v in dict(globals()).items() if k.isupper()}

# Windows 11's light surfaces. The orange, the dim text and the tracks are darkened until they meet WCAG
# contrast on the surfaces they're drawn on (4.5:1 as text, 3:1 as a graphic; test_colors_meet_wcag_contrast)
LIGHT = {
    **DARK,
    "TITLE_BG": "#EEEEF1",
    "MENU_BG": "#F4F4F6",
    "SIDEBAR_BG": "#F0F0F3",
    "LIST_BG": "#FAFAFB",
    "CONTROLS_BG": "#F2F2F5",
    "STAGE_BG": "#E7E7EB",
    "TILE_BG": "#FFFFFF",
    "TILE_EDGE": "#D6D6DC",
    "HAIRLINE": "#DADADF",
    "HOVER": "#E2E2E7",
    "PRESS": "#D6D6DC",
    "SELECTION": "#FBE2C8",
    "GRIP": "#C9C9CF",
    "ACCENT": "#A85400",
    "ACCENT_HOVER": "#9E5307",
    "ACCENT_PRESS": "#8C4600",
    "ON_ACCENT": "#FFFFFF",
    "TEXT": "#1C1C21",
    "TEXT_2": "#46464E",
    "TEXT_3": "#666670",
    "TEXT_STRONG": "#0E0E11",
    "TRACK": "#878793",
    "TRACK_HOVER": "#74747C",
}

# the dark variant with every surface pure black, for OLED screens
BLACK = {
    **DARK,
    "TITLE_BG": "#000000",
    "MENU_BG": "#000000",
    "SIDEBAR_BG": "#000000",
    "LIST_BG": "#000000",
    "CONTROLS_BG": "#000000",
    "STAGE_BG": "#000000",
    "TILE_BG": "#111113",
    "TILE_EDGE": "#26262B",
    "HAIRLINE": "#222226",
    "HOVER": "#1C1C20",
    "PRESS": "#26262B",
    "SELECTION": "#2E1F12",
    "GRIP": "#2A2A2F",
    "ON_ACCENT": "#000000",
    "FSC_MATTE": "#000000",
}

VARIANTS = {"dark": DARK, "light": LIGHT, "black": BLACK}


@contextmanager
def use(variant: str) -> Iterator[None]:
    """Point this module's color names at another variant until the block ends."""
    if variant not in VARIANTS:
        raise ValueError(f"unknown color variant {variant!r}; pick one of {', '.join(VARIANTS)}")
    names = globals()
    before = {k: names[k] for k in DARK}
    names.update(VARIANTS[variant])
    try:
        yield
    finally:
        names.update(before)
