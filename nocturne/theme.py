"""Builds the Nocturne skin (theme.xml plus every bitmap and font) for one display scale.

All geometry is written at 100% and multiplied by the scale, and every bitmap is drawn at its final
pixel size, so a 125% build is drawn for 125% rather than stretched.
"""
from __future__ import annotations

import io
import math
import re
from pathlib import Path
from xml.sax.saxutils import quoteattr

from PIL import Image

from . import NAME, __version__
from . import fonts as F
from . import palette as C
from .raster import (Canvas, cap_height, cone, flatten, glyph_pause, glyph_play, glyph_skip, glyph_stop,
                     has_partial_alpha, rgba, text_width)

PKG = Path(__file__).resolve().parent
UI = "Inter-Regular.ttf"
UI_MEDIUM = "Inter-Medium.ttf"
# translate: menu labels and tooltips go through VLC's catalog, so they're spelled as VLC 3.0.24's msgids
# (tests/vlc_msgids.txt lists the ones the skin uses)
ENGINE_INI = "[skin]\ntranslate=yes\nplaylist=only\ndurations=yes\n"
UI_SEMI = "Inter-SemiBold.ttf"
TRANSPARENT = "#FF00FF"  # skins2 treats one color as transparent; pick one we never draw

NO_VOUT = "not vlc.hasVout"


def el(tag: str, attrs: dict, children: list[str] | None = None, indent: int = 0) -> str:
    pad = "  " * indent
    a = " ".join(f"{k}={quoteattr(str(v))}" for k, v in attrs.items() if v is not None)
    head = f"{pad}<{tag} {a}" if a else f"{pad}<{tag}"
    if not children:
        return head + "/>"
    inner = "\n".join(children)
    return f"{head}>\n{inner}\n{pad}</{tag}>"


class Build:
    def __init__(self, scale: float, variant: str = "dark"):
        self.s = scale
        self.variant = variant
        self.files: dict[str, bytes] = {}
        self._bitmaps: list[str] = []
        self._fonts: list[str] = []
        self._ids: set[str] = set()
        self._images: dict[str, Image.Image] = {}
        self._blended: set[str] = set()
        P = self.P
        # main window geometry (pixels at this scale)
        self.W, self.H = P(1040), P(680)
        # smallest size of every main layout; installer/Nocturne.iss sizes the skin to fit it on screen
        # the control row needs 1011 when the chapter buttons, the advanced controls and the speed controls all show
        self.MIN_W, self.MIN_H = P(1016), P(624)
        self.TB, self.MB = P(36), P(32)
        self.CT = self.TB + self.MB
        self.SEEK, self.CTRL = P(30), P(52)
        self.BOT = self.SEEK + self.CTRL
        self.SBW = P(224)
        self.CH = self.H - self.CT - self.BOT
        self.ROW = P(34)
        self.ART_PAD = max(2, P(2))
        self._setup_fonts()

    def P(self, v: float) -> int:
        return int(round(v * self.s))

    # ---- assets ---------------------------------------------------------------------------------
    def bmp(self, bid: str, img: Image.Image, matte: str | None = None, blended: bool = False) -> str:
        """Register a bitmap. Small ones are packed into shared sheets later (see _pack).

        matte: the color under the bitmap; soft edges are baked onto it (see raster.flatten).
        blended: the bitmap is only drawn by a control skins2 alpha-blends (playlist item images)."""
        if bid in self._ids:
            return bid
        self._ids.add(bid)
        self._images[bid] = flatten(img, matte) if matte else img
        if blended:
            self._blended.add(bid)
        return bid

    def _save(self, path: str, img: Image.Image) -> None:
        buf = io.BytesIO()
        img.save(buf, "PNG", optimize=True)
        self.files[path] = buf.getvalue()

    def _pack(self) -> None:
        """VLC decodes every skin bitmap file through its media pipeline (about 60 ms each), so small
        bitmaps share a few atlas sheets addressed with SubBitmap; big frame sequences stay on their own."""
        sheet_w = 2048
        small = {k: v for k, v in self._images.items() if v.width <= sheet_w // 2 and v.height <= 512}
        for bid, img in self._images.items():
            if bid not in small:
                path = f"{bid}.png"
                self._save(path, img)
                self._bitmaps.append(el("Bitmap", {"id": bid, "file": path, "alphacolor": TRANSPARENT}, indent=1))
        order = sorted(small, key=lambda k: (-small[k].height, -small[k].width, k))
        sheets: list[list[tuple[str, int, int]]] = [[]]
        x = y = shelf_h = 0
        max_h = 2048
        for bid in order:
            w, h = small[bid].size
            if x + w > sheet_w:
                x, y, shelf_h = 0, y + shelf_h + 1, 0
            if y + h > max_h:
                sheets.append([])
                x = y = shelf_h = 0
            sheets[-1].append((bid, x, y))
            x += w + 1
            shelf_h = max(shelf_h, h)
        for n, placed in enumerate(sheets):
            if not placed:
                continue
            width = max(x0 + small[b].width for b, x0, _ in placed)
            height = max(y0 + small[b].height for b, _, y0 in placed)
            sheet = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            subs = []
            for bid, x0, y0 in placed:
                sheet.paste(small[bid], (x0, y0))
                subs.append(el("SubBitmap", {"id": bid, "x": x0, "y": y0, "width": small[bid].width,
                                             "height": small[bid].height}, indent=2))
            path = f"sheet{n}.png"
            self._save(path, sheet)
            self._bitmaps.append(el("Bitmap", {"id": f"sheet{n}", "file": path, "alphacolor": TRANSPARENT},
                                    subs, indent=1))

    def tile(self, bid: str, w: int, h: int, color: str, hair: str | None = None) -> str:
        """A flat tile for mosaic backgrounds. hair: 'top', 'bottom' or 'right' adds a 1 px divider."""
        c = Canvas(w, h, color)
        if hair == "top":
            c.crisp_rect(0, 0, w, 1, C.HAIRLINE)
        elif hair == "bottom":
            c.crisp_rect(0, h - 1, w, 1, C.HAIRLINE)
        elif hair == "right":
            c.crisp_rect(w - 1, 0, 1, h, C.HAIRLINE)
        return self.bmp(bid, c.image())

    def _font(self, fid: str, path: str, data: bytes, size: int):
        self.files[path] = data
        self._fonts.append(el("Font", {"id": fid, "file": path, "size": size}, indent=1))

    def _setup_fonts(self):
        P = self.P
        src = lambda n: (F.FONT_DIR / n).read_bytes()  # noqa: E731
        self.sz_title = P(13)
        self.sz_time = P(12)
        self.sz_row = P(13)
        self.sz_stage = P(19)
        self._font("f_title", "Inter-Medium.ttf", src(UI_MEDIUM), self.sz_title)
        self._font("f_stage", "Inter-SemiBold.ttf", src(UI_SEMI), self.sz_stage)
        time_bytes = F.time_font(UI_MEDIUM)
        self._font("f_time", "NocturneTime-Medium.ttf", time_bytes, self.sz_time)
        self._font("f_time_big", "NocturneTime-Medium.ttf", time_bytes, P(13))
        # "--:--" before anything plays: Inter's own spacing, since the tabular copy spaces dashes out
        self._font("f_time_ph", "Inter-Medium.ttf", src(UI_MEDIUM), self.sz_time)
        # tooltips: the engine looks this id up once the fonts exist; VLC's own skin engine never reads it
        self._font("engine.tooltipfont", "Inter-Medium.ttf", src(UI_MEDIUM), self.sz_time)
        row_bytes, asc, desc = F.row_font(UI, self.sz_row, self.ROW)
        got = F.metrics_px(row_bytes, self.sz_row)
        assert got == (asc, desc), (got, asc, desc)
        self._font("f_row", "NocturneRow-Regular.ttf", row_bytes, self.sz_row)
        self.asc = {
            "f_title": F.metrics_px(src(UI_MEDIUM), self.sz_title)[0],
            "f_time": F.metrics_px(time_bytes, self.sz_time)[0],
            "f_time_big": F.metrics_px(time_bytes, P(13))[0],
            "f_time_ph": F.metrics_px(src(UI_MEDIUM), self.sz_time)[0],
            "f_stage": F.metrics_px(src(UI_SEMI), self.sz_stage)[0],
        }
        self.cap = {
            "f_title": cap_height(UI_MEDIUM, self.sz_title),
            "f_time": cap_height(UI_MEDIUM, self.sz_time),
            "f_time_big": cap_height(UI_MEDIUM, P(13)),
            "f_time_ph": cap_height(UI_MEDIUM, self.sz_time),
            "f_stage": cap_height(UI_SEMI, self.sz_stage),
        }

    def text_y(self, fid: str, center_y: float) -> int:
        """y for a skins2 Text control so its capitals center on center_y."""
        return int(round(center_y + self.cap[fid] / 2 - self.asc[fid]))

    # ---- reusable art ---------------------------------------------------------------------------
    def label_button(self, bid, label, w, h, *, bg, icon=None, icon_color=None, text_color=None,
                     text_x=None, hover=None, press=None, radius=6, inset=0, size=13, font_name=UI,
                     icon_size=18):
        P = self.P
        # palette defaults are read here, not in the signature, so the build's color variant applies
        icon_color, text_color = icon_color or C.TEXT_2, text_color or C.TEXT_2
        hover, press = hover or C.HOVER, press or C.PRESS
        ids = {}
        for state, fill, tcol, icol in (("up", None, text_color, icon_color),
                                         ("over", hover, C.TEXT_STRONG, C.TEXT),
                                         ("down", press, C.TEXT_STRONG, C.TEXT)):
            c = Canvas(w, h, bg)
            if fill:
                c.rrect(inset, 0, w - 2 * inset, h, P(radius), fill)
            fs = P(size)
            base = h / 2 + cap_height(font_name, fs) / 2
            if icon:
                c.icon(icon, P(icon_size), icol, inset + P(24), h / 2)
            tx = text_x if text_x is not None else (w - text_width(label, font_name, fs)) / 2
            c.text(label, font_name, fs, tcol, tx, base)
            ids[state] = self.bmp(f"{bid}_{state}", c.image())
        return ids

    def icon_button(self, bid, draw, size, *, bg=None, color=None, hover_color=None):
        """draw(canvas, color) paints the glyph; returns ids for up/over/down."""
        P = self.P
        bg, color, hover_color = bg or C.CONTROLS_BG, color or C.TEXT_2, hover_color or C.TEXT
        ids = {}
        for state, fill, col in (("up", None, color), ("over", C.HOVER, hover_color), ("down", C.PRESS, hover_color)):
            c = Canvas(size, size, bg)
            if fill:
                c.rrect(0, 0, size, size, P(7), fill)
            draw(c, col)
            ids[state] = self.bmp(f"{bid}_{state}", c.image())
        return ids

    def flat_button(self, bid, w, h, *, bg=None):
        """A blank button with the usual hover and press fill. A Text drawn over it with focus="false" lets
        clicks through and gives it a label that changes."""
        P = self.P
        bg = bg or C.CONTROLS_BG
        ids = {}
        for state, fill in (("up", None), ("over", C.HOVER), ("down", C.PRESS)):
            c = Canvas(w, h, bg)
            if fill:
                c.rrect(0, 0, w, h, P(7), fill)
            ids[state] = self.bmp(f"{bid}_{state}", c.image())
        return ids

    def lucide(self, name, px=20):
        P = self.P
        return lambda c, col: c.icon(name, P(px), col, c.w / 2, c.h / 2)

    def art_tile(self, bid, size, radius, bg, cone_frac=0.62):
        """The art box, opaque on its backdrop with a margin of backdrop around it. skins2 may stretch a
        scaled image by a pixel when it keeps the ratio, and the margin makes a repeated row invisible."""
        pad = self.ART_PAD
        c = Canvas(size + 2 * pad, size + 2 * pad, bg)
        c.rrect(pad, pad, size, size, radius, C.TILE_BG, outline=C.TILE_EDGE, width=1)
        ch = size * cone_frac
        cone(c, pad + size / 2, pad + (size - ch) / 2 - size * 0.02, ch)
        return self.bmp(bid, c.image())

    # ---- XML helpers ----------------------------------------------------------------------------
    @staticmethod
    def anchors(spec: str) -> dict:
        """'tl-tr' style shorthand for lefttop/rightbottom."""
        names = {"tl": "lefttop", "tr": "righttop", "bl": "leftbottom", "br": "rightbottom"}
        a, b = spec.split("-")
        return {"lefttop": names[a], "rightbottom": names[b]}

    def image(self, bid, x, y, image, anchor="tl-tl", **kw):
        attrs = {"id": bid, "x": x, "y": y, "image": image}
        attrs.update(self.anchors(anchor))
        attrs.update(kw)
        return el("Image", attrs, indent=3)

    def button(self, bid, x, y, ids, action, tip, anchor="bl-bl", visible=None):
        attrs = {"id": bid, "x": x, "y": y, "up": ids["up"], "over": ids["over"], "down": ids["down"],
                 "action": action, "tooltiptext": tip, "visible": visible}
        attrs.update(self.anchors(anchor))
        return el("Button", attrs, indent=3)

    def checkbox(self, bid, x, y, off, on, state, act_on, act_off, tip_off, tip_on, anchor="bl-bl", visible=None):
        attrs = {"id": bid, "x": x, "y": y, "state": state,
                 "up1": off["up"], "over1": off["over"], "down1": off["down"],
                 "up2": on["up"], "over2": on["over"], "down2": on["down"],
                 "action1": act_on, "action2": act_off, "tooltiptext1": tip_off, "tooltiptext2": tip_on,
                 "visible": visible}
        attrs.update(self.anchors(anchor))
        return el("Checkbox", attrs, indent=3)

    def text(self, tid, x, y, width, text, font, color, anchor="tl-tl", align="left", visible=None, **kw):
        attrs = {"id": tid, "x": x, "y": y, "width": width, "text": text, "font": font, "color": color,
                 "alignment": align, "scrolling": "none", "focus": "false", "visible": visible}
        attrs.update(self.anchors(anchor))
        attrs.update(kw)
        return el("Text", attrs, indent=3)

    # ---- regions --------------------------------------------------------------------------------
    def title_bar(self, L: str, minimal: bool = False) -> list[str]:
        P, W, TB = self.P, self.W, self.TB
        out = []
        bg = self.tile("tb_bg", P(8), TB, C.TITLE_BG)
        if minimal:
            double = [(None, "main.setLayout(library)")]
        else:
            double = [("not main.isMaximized", "main.maximize()"), ("main.isMaximized", "main.unmaximize()")]
        for cond, act in double:
            out.append(self.image(f"{L}_tb_{act[5:9]}", 0, 0, bg, "tl-tr", width=W, height=TB, resize="mosaic",
                                  action="move", action2=act, visible=cond))
        ic = P(18)
        c = Canvas(ic, ic, C.TITLE_BG)
        cone(c, ic / 2, ic * 0.02, ic * 0.96)
        out.append(self.image(f"{L}_tb_icon", P(12), (TB - ic) // 2, self.bmp("tb_icon", c.image()), action="move"))
        ty = self.text_y("f_title", TB / 2)
        tw = W - P(44) - 3 * P(46) - P(16)
        out.append(self.text(f"{L}_title_idle", P(40), ty, tw, "VLC media player", "f_title", C.TEXT_2, "tl-tr",
                             visible="vlc.isStopped"))
        out.append(self.text(f"{L}_title", P(40), ty, tw, "$N - VLC media player", "f_title", C.TEXT_2, "tl-tr",
                             visible="not vlc.isStopped"))
        return out

    def caption_buttons(self, L: str, minimal: bool = False) -> list[str]:
        P, W, TB = self.P, self.W, self.TB
        bw = P(46)
        g = P(10)
        t = max(1, round(self.s))

        def make(name, glyph, hover_bg=C.HOVER, hover_fg=C.TEXT):
            ids = {}
            for state, fill, col in (("up", None, C.TEXT_2), ("over", hover_bg, hover_fg), ("down", hover_bg, hover_fg)):
                c = Canvas(bw, TB, C.TITLE_BG)
                if fill:
                    c.rect(0, 0, bw, TB, fill if state == "over" else (C.PRESS if hover_bg == C.HOVER else C.CLOSE_PRESS))
                x0, y0 = (bw - g) // 2, (TB - g) // 2
                glyph(c, x0, y0, col)
                ids[state] = self.bmp(f"cap_{name}_{state}", c.image())
            return ids

        def g_min(c, x0, y0, col):
            c.crisp_rect(x0, y0 + g // 2, g, t, col)

        def box(c, x, y, size, col, bg):
            c.crisp_rect(x, y, size, size, col)
            c.crisp_rect(x + t, y + t, size - 2 * t, size - 2 * t, bg)

        def g_max(c, x0, y0, col):
            box(c, x0, y0, g, col, None)

        def g_close(c, x0, y0, col):
            c.line([(x0, y0), (x0 + g, y0 + g)], col, t * 1.1)
            c.line([(x0 + g, y0), (x0, y0 + g)], col, t * 1.1)

        # boxes need the state's background to hollow them, so build them per state
        def outline_ids(name, restore):
            ids = {}
            for state, fill, col in (("up", C.TITLE_BG, C.TEXT_2), ("over", C.HOVER, C.TEXT), ("down", C.PRESS, C.TEXT)):
                c = Canvas(bw, TB, fill)
                x0, y0 = (bw - g) // 2, (TB - g) // 2
                if restore:
                    o = P(2)
                    box(c, x0 + o, y0 - o, g - o, col, fill)
                    box(c, x0, y0, g - o, col, fill)
                else:
                    box(c, x0, y0, g, col, fill)
                ids[state] = self.bmp(f"cap_{name}_{state}", c.image())
            return ids

        mn = make("min", g_min)
        mx = outline_ids("max", False)
        rs = outline_ids("restore", True)
        cl = make("close", g_close, hover_bg=C.CLOSE_HOVER, hover_fg=C.WHITE)
        x = W - 3 * bw
        if minimal:  # the middle button opens the full window, which is what maximize means here
            middle = self.button(f"{L}_cap_full", x + bw, 0, mx, "main.setLayout(library)", "Full View", "tr-tr")
        else:
            middle = self.checkbox(f"{L}_cap_max", x + bw, 0, mx, rs, "main.isMaximized", "main.maximize()",
                                   "main.unmaximize()", "Maximize", "Restore Down", "tr-tr")
        return [
            self.button(f"{L}_cap_min", x, 0, mn, "vlc.minimize()", "Minimize", "tr-tr"),
            middle,
            self.button(f"{L}_cap_close", x + 2 * bw, 0, cl, "vlc.quit()", "Close", "tr-tr"),
        ]

    MENUS = (("Media", "menu_media.show()"), ("Playback", "dialogs.miscPopup()"), ("Audio", "dialogs.audioPopup()"),
             ("Video", "dialogs.videoPopup()"), ("Subtitle", "dialogs.popup()"), ("Tools", "menu_tools.show()"),
             ("View", "menu_view.show()"), ("Help", "dialogs.popup()"))
    # The engine's own menus, opened by a button drawn over the stock one. VLC's own skin engine doesn't know
    # engine.popup(), so it drops that button and the stock one opens a menu with only actions it can run.
    ENGINE_MENUS = {"Media": "engine.popup(menu_media_engine)", "Subtitle": "engine.popup(menu_subtitle_engine)",
                    "Tools": "engine.popup(menu_tools_engine)"}

    def menu_bar(self, L: str) -> list[str]:
        P, W, TB, MB = self.P, self.W, self.TB, self.MB
        out = [self.image(f"{L}_mb_bg", 0, TB, self.tile("mb_bg", P(8), MB, C.MENU_BG, "bottom"), "tl-tr",
                          width=W, height=MB, resize="mosaic", action="move")]
        h = P(26)
        y = TB + (MB - 1 - h) // 2
        x = P(6)
        for label, action in self.MENUS:
            w = math.ceil(text_width(label, UI, P(13))) + 2 * P(9)
            ids = self.label_button(f"menu_{label.lower()}", label, w, h, bg=C.MENU_BG, text_color=C.TEXT,
                                    radius=5)
            out.append(self.button(f"{L}_menu_{label.lower()}", x, y, ids, action, "", "tl-tl"))
            if label in self.ENGINE_MENUS:
                out.append(self.button(f"{L}_menu_{label.lower()}_engine", x, y, ids, self.ENGINE_MENUS[label], "",
                                       "tl-tl"))
            x += w + P(1)
        out.append(self.resume_button(L, W - P(8), y, h, C.MENU_BG))
        return out

    def resume_button(self, L: str, right: int, y: int, h: int, bg: str) -> str:
        """VLC's Continue playback offer, shown for six seconds when a file opens where it stopped last time and
        Continue playback is set to Ask (the engine's engine.canResume). VLC's own skin engine doesn't know the
        vlc.resume() action, so it drops the button."""
        P = self.P
        label = "Continue where you left off"
        w = math.ceil(text_width(label, UI, P(13))) + 2 * P(12)
        ids = self.label_button(f"resume_{bg[1:]}", label, w, h, bg=bg, text_color=C.ACCENT, radius=5)
        return self.button(f"{L}_resume", right - w, y, ids, "vlc.resume()",
                           "Continue playback where you left off", "tr-tr", visible="engine.canResume")

    def sidebar(self, L: str, cond: str | None, video_in_tile: bool) -> list[str]:
        P, SBW, CT, CH = self.P, self.SBW, self.CT, self.CH
        out = [self.image(f"{L}_sb_bg", 0, CT, self.tile("sb_bg", SBW + 1, P(8), C.SIDEBAR_BG, "right"), "tl-bl",
                          height=CH, resize="mosaic", visible=cond)]

        def heading(bid, label):
            h = P(24)
            c = Canvas(SBW, h, C.SIDEBAR_BG)
            c.text(label, UI_SEMI, P(11), C.TEXT_3, P(20), h / 2 + cap_height(UI_SEMI, P(11)) / 2, tracking=P(0.9))
            return self.bmp(bid, c.image())

        out.append(self.image(f"{L}_sb_h1", 0, CT + P(12), heading("sb_h_playlist", "PLAYLIST"), visible=cond))
        rh = P(36)
        c = Canvas(SBW, rh, C.SIDEBAR_BG)
        c.rrect(P(8), 0, SBW - P(16), rh, P(6), C.SELECTION)
        c.rrect(P(8), P(9), P(3), rh - P(18), P(1.5), C.ACCENT)
        c.icon("list-music", P(18), C.ACCENT, P(8) + P(24), rh / 2)
        c.text("Playlist", UI, P(13), C.TEXT, P(8) + P(44), rh / 2 + cap_height(UI, P(13)) / 2)
        out.append(self.image(f"{L}_sb_playlist", 0, CT + P(36), self.bmp("sb_playlist", c.image()), visible=cond))
        out.append(self.image(f"{L}_sb_h2", 0, CT + P(86), heading("sb_h_media", "MEDIA"), visible=cond))
        rows = (("Open File...", "file", "dialogs.fileSimple()"), ("Open Folder...", "folder", "dialogs.directory()"),
                ("Open Network Stream...", "radio", "dialogs.net()"), ("Open Disc...", "disc", "dialogs.disc()"))
        for i, (label, ic, action) in enumerate(rows):
            ids = self.label_button(f"sb_{ic}", label.rstrip("."), SBW, rh, bg=C.SIDEBAR_BG, icon=ic,
                                    text_x=P(8) + P(44), inset=P(8))
            out.append(self.button(f"{L}_sb_{ic}", 0, CT + P(110) + i * rh, ids, action, "", "tl-tl", visible=cond))
        a = SBW - P(48)
        ax, ay = P(24), CT + CH - P(24) - a
        tile = self.art_tile("art_tile", a, P(10), C.SIDEBAR_BG)
        pad = self.ART_PAD
        if video_in_tile:
            vh = round(a * 9 / 16)
            out.append(el("Video", {"id": f"{L}_mini_video", "x": ax, "y": ay + (a - vh) // 2, "width": a,
                                    "height": vh, "autoresize": "false", "lefttop": "leftbottom",
                                    "rightbottom": "leftbottom"}, indent=3))
            out.append(self.image(f"{L}_art", ax - pad, ay - pad, tile, "bl-bl", width=a + 2 * pad,
                                  height=a + 2 * pad, resize="scale", art="true", visible=NO_VOUT))
        else:
            out.append(self.image(f"{L}_art", ax - pad, ay - pad, tile, "bl-bl", width=a + 2 * pad,
                                  height=a + 2 * pad, resize="scale", art="true", visible=cond))
        return out

    def playlist(self, L: str, cond: str | None) -> list[str]:
        P, W, SBW, CT, CH, ROW = self.P, self.W, self.SBW, self.CT, self.CH, self.ROW
        x0 = SBW + 1
        out = [self.image(f"{L}_pl_bg", x0, CT, self.tile("pl_bg", P(8), P(8), C.LIST_BG), "tl-br",
                          width=W - x0, height=CH, resize="mosaic", visible=cond)]
        item = Canvas(P(46), ROW - 1, None)
        item.icon("file", P(16), C.TEXT_3, P(26), (ROW - 1) / 2)
        item_id = self.bmp("pl_item", item.image(), blended=True)
        grip_w, grip_h = P(6), P(40)
        grips = {}
        for state, col in (("up", C.GRIP), ("over", C.TRACK_HOVER)):
            g = Canvas(grip_w + 2, grip_h, None)
            g.big.paste(Image.new("RGBA", g.big.size, rgba(col, 0)))
            g.rrect(1, 0, grip_w, grip_h, grip_w / 2, col)
            grips[state] = self.bmp(f"pl_grip_{state}", g.image(), matte=C.LIST_BG)
        top = P(8)
        slider = el("Slider", {"id": f"{L}_pl_scroll", "x": W - P(9), "y": CT, "points":
                               f"(0,{CH - grip_h // 2 - P(6)}),(0,{grip_h // 2 + P(6)})", "up": grips["up"],
                               "over": grips["over"], "down": grips["over"], "thickness": P(12),
                               "lefttop": "righttop", "rightbottom": "rightbottom", "visible": cond}, indent=4)
        tree = el("Playtree", {"id": f"{L}_playtree", "x": x0, "y": CT + top, "width": W - x0 - P(16),
                               "height": CH - top, "lefttop": "lefttop", "rightbottom": "rightbottom",
                               "font": "f_row", "flat": "true", "itemimage": item_id, "fgcolor": C.TEXT,
                               "playcolor": C.ACCENT_HOVER, "selcolor": C.SELECTION, "bgcolor1": C.LIST_BG,
                               "bgcolor2": C.LIST_BG, "visible": cond}, [slider], indent=3)
        out.append(tree)
        return out

    def stage(self, L: str) -> list[str]:
        P, W, CT, CH = self.P, self.W, self.CT, self.CH
        out = [self.image(f"{L}_stage_bg", 0, CT, self.tile("stage_bg", P(8), P(8), C.STAGE_BG), "tl-br",
                          width=W, height=CH, resize="mosaic", visible=NO_VOUT)]
        a = P(232)
        block = a + P(84)
        ay = CT + (CH - block) // 2
        tile = self.art_tile("art_big", a, P(14), C.STAGE_BG)
        pad = self.ART_PAD
        out.append(self.image(f"{L}_art_big", (W - a) // 2 - pad, ay - pad, tile, width=a + 2 * pad,
                              height=a + 2 * pad, resize="scale",
                              art="true", xkeepratio="true", ykeepratio="true", visible=NO_VOUT))
        tw = P(640)
        ty = self.text_y("f_stage", ay + a + P(34))
        out.append(self.text(f"{L}_stage_title", (W - tw) // 2, ty, tw, "$N", "f_stage", C.TEXT, align="center",
                             xkeepratio="true", ykeepratio="true", visible="not vlc.isStopped and not vlc.hasVout"))
        out.append(self.text(f"{L}_stage_idle", (W - tw) // 2, ty, tw, "Nothing playing", "f_stage", C.TEXT_3,
                             align="center", xkeepratio="true", ykeepratio="true", visible="vlc.isStopped"))
        sy = self.text_y("f_time_big", ay + a + P(64))
        out.append(self.text(f"{L}_stage_time", (W - tw) // 2, sy, tw, "$t / $d", "f_time_big", C.TEXT_3,
                             align="center", xkeepratio="true", ykeepratio="true",
                             visible="not vlc.isStopped and not vlc.hasVout"))
        return out

    def seek_frames(self, bid, length, height, n, kr, thick):
        c_h = height * n
        img = Image.new("RGBA", (length, c_h), rgba(C.CONTROLS_BG))
        for m in range(n):
            c = Canvas(length, height, C.CONTROLS_BG)
            ty = (height - thick) / 2
            c.rrect(kr - thick / 2, ty, length - 2 * kr + thick, thick, thick / 2, C.TRACK)
            if m:
                fx = kr + (length - 2 * kr) * m / (n - 1)
                c.rrect(kr - thick / 2, ty, fx - kr + thick, thick, thick / 2, C.ACCENT)
            img.paste(c.image(), (0, m * height))
        return self.bmp(bid, img)

    def knob(self, bid, box, r, color, matte=None):
        matte = matte or C.CONTROLS_BG
        c = Canvas(box, box, None)
        c.big.paste(Image.new("RGBA", c.big.size, rgba(color, 0)))
        c.ellipse(box / 2, box / 2, r, color)
        return self.bmp(bid, c.image(), matte=matte)

    def seek_row(self, L: str, *, x=0, y=None, width=None, anchor_left="bl", anchor_right="br", prefix="") -> list[str]:
        P = self.P
        W = width if width is not None else self.W
        y0 = y if y is not None else self.H - self.BOT
        SEEK = self.SEEK
        out = []
        if not prefix:
            out.append(self.image(f"{L}_seekrow", 0, y0, self.tile("seek_bg", P(8), SEEK, C.CONTROLS_BG, "top"),
                                  "bl-br", width=W, height=SEEK, resize="mosaic"))
        cy = y0 + SEEK / 2
        tw = P(56)
        ty = self.text_y("f_time", cy)
        ty_ph = self.text_y("f_time_ph", cy)
        la, ra = f"{anchor_left}-{anchor_left}", f"{anchor_right}-{anchor_right}"
        out.append(self.text(f"{L}{prefix}_t_now", x + P(16), ty, tw, "$t", "f_time", C.TEXT_2, la,
                             visible="not vlc.isStopped"))
        out.append(self.text(f"{L}{prefix}_t_now0", x + P(16), ty_ph, tw, "--:--", "f_time_ph", C.TEXT_3, la,
                             visible="vlc.isStopped"))
        # Total time, or time left when the engine's "remaining" option is on; a click on it switches. VLC's own
        # skin engine resolves neither option.* nor engine.isLoaded and shows every control that uses one, so the
        # order below leaves it on the total time: it drops the buttons (unknown action), the time-left text sits
        # under a cover only it shows, and the stopped placeholder covers the total time it then shows as well.
        right = x + W - P(16)
        rw = P(62)  # "-1:23:45" in the tabular time font
        flat = self.flat_button("btn_time", tw + P(10), P(24))
        for tag, vis, tip in (("show_rem", "not option.remaining", "Show Time Left"),
                              ("show_len", "option.remaining", "Show Total Time")):
            out.append(self.button(f"{L}{prefix}_t_{tag}", right - tw - P(4), round(cy - P(12)), flat,
                                   "option.toggle(remaining)", tip, ra, visible=f"not vlc.isStopped and {vis}"))
        out.append(self.text(f"{L}{prefix}_t_rem", right - rw, ty, rw, "-$l", "f_time", C.TEXT_2, ra,
                             align="right", visible="not vlc.isStopped and option.remaining"))
        cover_y = ty - P(2)
        out.append(self.image(f"{L}{prefix}_t_rem_cover", right - rw, cover_y,
                              self.bmp("time_cover_rem", Canvas(rw, P(20), C.CONTROLS_BG).image()), ra,
                              visible="not engine.isLoaded"))
        out.append(self.text(f"{L}{prefix}_t_len", right - tw, ty, tw, "$d", "f_time", C.TEXT_2, ra,
                             align="right", visible="not vlc.isStopped and not option.remaining"))
        out.append(self.image(f"{L}{prefix}_t_len0_cover", right - tw, cover_y,
                              self.bmp("time_cover", Canvas(tw, P(20), C.CONTROLS_BG).image()), ra,
                              visible="vlc.isStopped"))
        out.append(self.text(f"{L}{prefix}_t_len0", right - tw, ty_ph, tw, "--:--", "f_time_ph", C.TEXT_3, ra,
                             align="right", visible="vlc.isStopped"))
        sx = x + P(80)
        length = W - 2 * P(80)
        hb = P(20) | 1  # odd, so the curve row is the frame's middle row
        sy = round(cy - hb / 2)
        kr, thick, n = P(8), P(4), 100
        frames = self.seek_frames(f"seek_seq{prefix}", length, hb, n, kr, thick)
        # The engine cuts this gap into the track at each chapter start, centered on the curve row. It looks the
        # bitmap up by this fixed id, and VLC's own skin engine leaves it unused.
        self.bmp("seek_tick", Canvas(max(2, P(2)), (thick + P(2)) | 1, C.CONTROLS_BG).image())
        k_box = P(18) | 1
        up = self.knob("seek_knob_up", k_box, P(5.5), C.ACCENT)
        over = self.knob("seek_knob_over", k_box, P(7.5), C.ACCENT_HOVER)
        down = self.knob("seek_knob_down", k_box, P(7.5), C.ACCENT_PRESS)
        stretch = f"{anchor_left}-{anchor_right}"
        bg = el("SliderBackground", {"id": f"{L}{prefix}_seek_bgseq", "image": frames, "nbvert": n}, indent=4)
        attrs = {"id": f"{L}{prefix}_seek", "x": sx, "y": sy,
                 **slider_box([(kr, hb // 2), (length - kr, hb // 2)]), "value": "time", "up": up, "over": over,
                 "down": down, "thickness": hb, "tooltiptext": "$T / $D", "visible": "not vlc.isStopped"}
        attrs.update(self.anchors(stretch))
        out.append(el("Slider", attrs, [bg], indent=3))
        idle = Canvas(length, hb, C.CONTROLS_BG)
        idle.rrect(kr - thick / 2, (hb - thick) / 2, length - 2 * kr + thick, thick, thick / 2, C.TRACK)
        out.append(self.image(f"{L}{prefix}_seek_idle", sx, sy, self.bmp(f"seek_idle{prefix}", idle.image()), stretch,
                              width=length, height=hb, resize="scale", visible="vlc.isStopped"))
        return out

    def wedge_frames(self, bid, w, h, n):
        # VLC's skin volume runs to 200%, so a gap at the middle marks 100%, where the knob sits at (w - 1) / 2
        gw = max(1, round(self.P(2)))
        gx = round((w - 1) / 2 - (gw - 1) / 2)
        img = Image.new("RGBA", (w, h * n), rgba(C.CONTROLS_BG))
        for m in range(n):
            c = Canvas(w, h, C.CONTROLS_BG)
            c.polygon([(0, h), (w, 0), (w, h)], C.TRACK)
            fx = w * m / (n - 1)
            if m:
                c.polygon([(0, h), (fx, h - h * fx / w), (fx, h)], C.ACCENT)
            c.crisp_rect(gx, 0, gw, h, C.CONTROLS_BG)
            img.paste(c.image(), (0, m * h))
        return self.bmp(bid, img)

    def controls(self, L: str, mode: str, *, y=None, width=None, fsc=False) -> list[str]:
        P = self.P
        W = width if width is not None else self.W
        CTRL = self.CTRL
        y0 = y if y is not None else self.H - CTRL
        out = []
        if not fsc:
            out.append(self.image(f"{L}_ctrl_bg", 0, y0, self.tile("ctrl_bg", P(8), CTRL, C.CONTROLS_BG), "bl-br",
                                  width=W, height=CTRL, resize="mosaic"))
        anchor = "bl-bl" if not fsc else "tl-tl"
        ranchor = "br-br" if not fsc else "tr-tr"
        pb = P(40)
        play_ids, pause_ids = {}, {}
        for state, fill in (("up", C.ACCENT), ("over", C.ACCENT_HOVER), ("down", C.ACCENT_PRESS)):
            for ids, glyph, name in ((play_ids, glyph_play, "play"), (pause_ids, glyph_pause, "pause")):
                c = Canvas(pb, pb, C.CONTROLS_BG)
                c.rrect(0, 0, pb, pb, P(8), fill)
                glyph(c, pb / 2, pb / 2, P(15), C.ON_ACCENT)
                ids[state] = self.bmp(f"btn_{name}_{state}", c.image())
        out.append(self.checkbox(f"{L}_play", P(16), y0 + (CTRL - pb) // 2, play_ids, pause_ids, "vlc.isPlaying",
                                 "vlc.play()", "vlc.pause()", "Play", "Pause", anchor))
        b = P(36)
        by = y0 + (CTRL - b) // 2
        gs = P(14)
        prev = self.icon_button("btn_prev", lambda c, col: glyph_skip(c, c.w / 2, c.h / 2, gs, col, False), b)
        stop = self.icon_button("btn_stop", lambda c, col: glyph_stop(c, c.w / 2, c.h / 2, gs, col), b)
        nxt = self.icon_button("btn_next", lambda c, col: glyph_skip(c, c.w / 2, c.h / 2, gs, col, True), b)
        out.append(self.button(f"{L}_prev", P(68), by, prev, "playlist.previous()", "Previous", anchor))
        out.append(self.button(f"{L}_stop", P(104), by, stop, "vlc.stop()", "Stop", anchor))
        out.append(self.button(f"{L}_next", P(140), by, nxt, "playlist.next()", "Next", anchor))
        div = self.bmp("ctrl_div", Canvas(1, P(20), C.HAIRLINE).image())
        out.append(self.image(f"{L}_div1", P(186), y0 + (CTRL - P(20)) // 2, div, anchor))
        if fsc:
            exit_fs = self.icon_button("btn_unfull", self.lucide("minimize"), b)
            out.append(self.button(f"{L}_full", P(198), by, exit_fs, "vlc.fullscreen()", "Leave Fullscreen", anchor))
        else:
            full = self.icon_button("btn_full", self.lucide("maximize"), b)
            out.append(self.button(f"{L}_full", P(198), by, full, "vlc.fullscreen()", "Fullscreen", anchor))
        eq_off = self.icon_button("btn_eq", self.lucide("sliders-horizontal"), b)
        eq_on = self.icon_button("btn_eq_on", self.lucide("sliders-horizontal"), b, color=C.ACCENT,
                                 hover_color=C.ACCENT_HOVER)
        out.append(self.checkbox(f"{L}_eq", P(234), by, eq_off, eq_on, "eq.isVisible", "eq.show()", "eq.hide()",
                                 "Show Equalizer", "Hide Equalizer", anchor))
        if not fsc:
            pl_off = self.icon_button("btn_pl", self.lucide("list-music"), b)
            pl_on = self.icon_button("btn_pl_on", self.lucide("list-music"), b, color=C.ACCENT,
                                     hover_color=C.ACCENT_HOVER)
            px = P(270)
            if mode == "library":
                out.append(self.button(f"{L}_pl_hide", px, by, pl_on, "main.setLayout(player)", "Hide Playlist",
                                       anchor, visible=NO_VOUT))
                out.append(self.button(f"{L}_pl_show", px, by, pl_off, "main.setLayout(library_video)",
                                       "Show Playlist", anchor, visible="vlc.hasVout"))
            elif mode == "library_video":
                out.append(self.button(f"{L}_pl_hide", px, by, pl_on, "main.setLayout(player)", "Hide Playlist",
                                       anchor))
            else:
                # stopped: the library view, where the next video fills the window; playing: the
                # playlist beside the video, since the library view gives a playing video the whole window
                out.append(self.button(f"{L}_pl_show", px, by, pl_off, "main.setLayout(library)",
                                       "Show Playlist", anchor, visible=NO_VOUT))
                out.append(self.button(f"{L}_pl_show_v", px, by, pl_off, "main.setLayout(library_video)",
                                       "Show Playlist", anchor, visible="vlc.hasVout"))
        dx = P(316) if not fsc else P(280)
        out.append(self.image(f"{L}_div2", dx, y0 + (CTRL - P(20)) // 2, div, anchor))
        lx = dx + P(12)
        loop_off = self.icon_button("btn_loop", self.lucide("repeat"), b)
        loop_all = self.icon_button("btn_loop_all", self.lucide("repeat"), b, color=C.ACCENT, hover_color=C.ACCENT_HOVER)
        loop_one = self.icon_button("btn_loop_one", self.lucide("repeat-1"), b, color=C.ACCENT,
                                    hover_color=C.ACCENT_HOVER)
        out.append(self.checkbox(f"{L}_loop", lx, by, loop_off, loop_all, "playlist.isLoop", "playlist.setLoop(true)",
                                 "playlist.setLoop(false);playlist.setRepeat(true)", "Repeat All", "Repeat One", anchor,
                                 visible="not playlist.isRepeat"))
        out.append(self.button(f"{L}_loop1", lx, by, loop_one, "playlist.setRepeat(false)", "Repeat Off", anchor,
                               visible="playlist.isRepeat"))
        sh_off = self.icon_button("btn_shuffle", self.lucide("shuffle"), b)
        sh_on = self.icon_button("btn_shuffle_on", self.lucide("shuffle"), b, color=C.ACCENT,
                                 hover_color=C.ACCENT_HOVER)
        out.append(self.checkbox(f"{L}_shuffle", lx + P(36), by, sh_off, sh_on, "playlist.isRandom",
                                 "playlist.setRandom(true)", "playlist.setRandom(false)", "Random On", "Random Off",
                                 anchor))
        # chapters, for any input that has them (discs, chaptered MKV and MP4); skins2 sets dvd.isActive from
        # the input's chapter count
        cdx = lx + P(82)
        out.append(self.image(f"{L}_div3", cdx, y0 + (CTRL - P(20)) // 2, div, anchor, visible="dvd.isActive"))
        ch_prev = self.icon_button("btn_ch_prev", self.lucide("chevrons-left"), b)
        ch_next = self.icon_button("btn_ch_next", self.lucide("chevrons-right"), b)
        out.append(self.button(f"{L}_ch_prev", cdx + P(12), by, ch_prev, "dvd.previousChapter()", "Previous chapter",
                               anchor, visible="dvd.isActive"))
        out.append(self.button(f"{L}_ch_next", cdx + P(48), by, ch_next, "dvd.nextChapter()", "Next chapter",
                               anchor, visible="dvd.isActive"))
        # volume, right aligned
        lw, hw = P(92), P(18) | 1
        wx = W - P(16) - lw
        wy = y0 + (CTRL - hw) // 2
        frames = self.wedge_frames("vol_seq", lw, hw, 101)
        kh = hw + 2 * P(3)
        kc = Canvas(P(3) + 2, kh, None)
        kc.big.paste(Image.new("RGBA", kc.big.size, rgba(C.TEXT, 0)))
        kc.rrect(1, 0, P(3), kh, P(1.5), C.TEXT)
        knob = self.bmp("vol_knob", kc.image(), matte=C.CONTROLS_BG)
        bg = el("SliderBackground", {"id": f"{L}_vol_bgseq", "image": frames, "nbvert": 101}, indent=4)
        attrs = {"id": f"{L}_vol", "x": wx, "y": wy, **slider_box([(0, hw // 2), (lw - 1, hw // 2)]),
                 "value": "volume", "up": knob, "over": knob, "down": knob, "thickness": kh,
                 "tooltiptext": "Volume: $V%"}
        attrs.update(self.anchors(ranchor))
        out.append(el("Slider", attrs, [bg], indent=3))
        vw = P(44)
        vx = wx - P(8) - vw
        out.append(self.text(f"{L}_vol_pct", vx, self.text_y("f_time", y0 + CTRL / 2), vw, "$V%", "f_time",
                             C.TEXT_2, ranchor, align="right"))
        mute_off = self.icon_button("btn_vol", self.lucide("volume-2"), b)
        mute_on = self.icon_button("btn_mute", self.lucide("volume-x"), b, color=C.ACCENT, hover_color=C.ACCENT_HOVER)
        mx = vx - P(2) - b
        out.append(self.checkbox(f"{L}_mute", mx, by, mute_off, mute_on, "vlc.isMute", "vlc.mute()",
                                 "vlc.mute()", "Mute", "Unmute", ranchor))
        # speed: slower, the rate and faster. The rate sits on a button that goes back to normal speed through
        # the engine's vlc.normalSpeed(); VLC's own skin engine drops that button and keeps the rest.
        sdx = mx - P(10)
        out.append(self.image(f"{L}_div4", sdx, y0 + (CTRL - P(20)) // 2, div, ranchor))
        fx = sdx - P(12) - b
        rw = P(48)
        rx = fx - rw
        slower = self.icon_button("btn_slower", self.lucide("minus"), b)
        faster = self.icon_button("btn_faster", self.lucide("plus"), b)
        out.append(self.button(f"{L}_slower", rx - b, by, slower, "vlc.slower()", "Slower", ranchor))
        out.append(self.button(f"{L}_speed", rx, by, self.flat_button("btn_speed", rw, b), "vlc.normalSpeed()",
                               "Revert to normal play speed", ranchor))
        out.append(self.text(f"{L}_speed_txt", rx, self.text_y("f_time", y0 + CTRL / 2), rw, "$Rx", "f_time",
                             C.TEXT_2, ranchor, align="center", focus="false"))
        out.append(self.button(f"{L}_faster", fx, by, faster, "vlc.faster()", "Faster", ranchor))
        if not fsc:
            out += self.advanced_controls(L, rx - b, by, y0, div, ranchor)
        return out

    def ab_glyph(self, a_color=None):
        """The A-B loop button's glyph, the letters A and B with a dash between, as in VLC's Qt icons. A takes
        a_color once it's marked; the rest follow the button's color."""
        P = self.P
        fs = P(13)
        wa, wb, gap = text_width("A", UI_SEMI, fs), text_width("B", UI_SEMI, fs), P(10)

        def draw(c, col):
            x = (c.w - wa - gap - wb) / 2
            base = c.h / 2 + cap_height(UI_SEMI, fs) / 2
            c.text("A", UI_SEMI, fs, a_color or col, x, base)
            c.line([(x + wa + P(3), c.h / 2), (x + wa + gap - P(3), c.h / 2)], col, P(1.5))
            c.text("B", UI_SEMI, fs, col, x + wa + gap, base)
        return draw

    def advanced_controls(self, L, right, by, y0, div, ranchor) -> list[str]:
        """Record, snapshot, A-B loop and next frame left of the speed group, the order of VLC's own advanced
        row, shown by View > Advanced Controls (the engine's "advanced" option). VLC's own skin engine shows
        anything naming an option, so a cover only it shows hides them there."""
        P, CTRL = self.P, self.CTRL
        b = P(36)
        adv = "option.advanced"
        adx = right - P(10)
        fx = adx - P(12) - b
        abx, sx, rx = fx - b, fx - 2 * b, fx - 3 * b
        rec_off = self.icon_button("btn_rec", self.lucide("circle-dot"), b)
        rec_on = self.icon_button("btn_rec_on", self.lucide("circle-dot"), b, color=C.ACCENT, hover_color=C.ACCENT_HOVER)
        snap = self.icon_button("btn_snap", self.lucide("camera"), b)
        frame = self.icon_button("btn_frame", self.lucide("step-forward"), b)
        # A-B loop: one button per state (off, A marked, looping) in the same spot, each clicking vlc.abLoop()
        ab_off = self.icon_button("btn_ab", self.ab_glyph(), b)
        ab_a = self.icon_button("btn_ab_a", self.ab_glyph(C.ACCENT), b)
        ab_on = self.icon_button("btn_ab_on", self.ab_glyph(), b, color=C.ACCENT, hover_color=C.ACCENT_HOVER)
        out = [self.checkbox(f"{L}_rec", rx, by, rec_off, rec_on, "vlc.isRecording", "vlc.toggleRecord()",
                             "vlc.toggleRecord()", "Record", "Stop Recording", ranchor, visible=adv),
               self.button(f"{L}_snap", sx, by, snap, "vlc.snapshot()", "Take a snapshot", ranchor, visible=adv),
               self.button(f"{L}_ab", abx, by, ab_off, "vlc.abLoop()", "A-B Loop: Mark A", ranchor,
                           visible=f"{adv} and not engine.abA and not engine.abLoop"),
               self.button(f"{L}_ab_a", abx, by, ab_a, "vlc.abLoop()", "A-B Loop: Mark B", ranchor,
                           visible=f"{adv} and engine.abA"),
               self.button(f"{L}_ab_on", abx, by, ab_on, "vlc.abLoop()", "A-B Loop: Clear", ranchor,
                           visible=f"{adv} and engine.abLoop"),
               self.button(f"{L}_frame", fx, by, frame, "vlc.nextFrame()", "Next frame", ranchor, visible=adv),
               self.image(f"{L}_div5", adx, y0 + (CTRL - P(20)) // 2, div, ranchor, visible=adv)]
        cw = adx + 1 - rx
        out.append(self.image(f"{L}_adv_cover", rx, by, self.bmp("adv_cover", Canvas(cw, b, C.CONTROLS_BG).image()),
                              ranchor, visible="not engine.isLoaded"))
        return out

    def edges(self, L: str, mode: str) -> list[str]:
        """Resize handles along the right and bottom edges. skins2 can't draw an invisible hit area (a
        nearly transparent pixel comes out black), so each strip repeats the tiles of the region it sits
        on and is invisible because it matches them exactly."""
        P, W, H, TB, MB, CT, CH = self.P, self.W, self.H, self.TB, self.MB, self.CT, self.CH
        g = P(14)
        c = Canvas(g, g, C.CONTROLS_BG)
        for i, j in ((2, 0), (1, 1), (0, 2), (2, 1), (1, 2), (2, 2)):
            if i + j >= 2:
                c.ellipse(g - P(3) - (2 - i) * P(4), g - P(3) - (2 - j) * P(4), P(1), C.TEXT_3)
        sized = "not main.isMaximized"
        out = [self.image(f"{L}_grip", W - g, H - g, self.bmp("grip", c.image()), "br-br", action="resizeSE",
                          visible=sized)]
        e = P(4)
        x = W - e
        menu = self.tile("mb_bg", P(8), MB, C.MENU_BG, "bottom")
        seek = self.tile("seek_bg", P(8), self.SEEK, C.CONTROLS_BG, "top")
        ctrl = self.tile("ctrl_bg", P(8), self.CTRL, C.CONTROLS_BG)
        if mode == "player":
            content = self.tile("stage_bg", P(8), P(8), C.STAGE_BG)
        else:
            content = self.tile("pl_bg", P(8), P(8), C.LIST_BG)
        strips = [("menu", TB, MB, menu, "tr-tr", None)]
        if mode == "library_video":
            strips.append(("content", CT, CH, content, "tr-br", None))
        else:
            black = self.tile("vout_bg", P(8), P(8), "#000000")
            strips += [("content", CT, CH, content, "tr-br", NO_VOUT),
                       ("content_v", CT, CH, black, "tr-br", "vlc.hasVout")]
        strips += [("seek", H - self.BOT, self.SEEK, seek, "br-br", None),
                   ("ctrl", H - self.CTRL, self.CTRL - g, ctrl, "br-br", None)]
        for name, y, h, tile, anchor, vis in strips:
            out.append(self.image(f"{L}_edge_r_{name}", x, y, tile, anchor, width=e, height=h, resize="mosaic",
                                  action="resizeE", visible=f"{vis} and {sized}" if vis else sized))
        out.append(self.image(f"{L}_edge_b", 0, H - e, ctrl, "bl-br", width=W - g, height=e, resize="mosaic",
                              action="resizeS", visible=sized))
        return out

    # ---- windows --------------------------------------------------------------------------------
    def main_layout(self, lid: str, mode: str) -> str:
        P = self.P
        items: list[str] = []
        content = (self.W, self.CH)
        if mode == "library_video":
            cond = None
        else:
            cond = NO_VOUT
        if mode != "library_video":
            items.append(el("Video", {"id": f"{lid}_vout", "x": 0, "y": self.CT, "width": content[0],
                                      "height": content[1], "autoresize": "false", "lefttop": "lefttop",
                                      "rightbottom": "rightbottom"}, indent=3))
        items += self.title_bar(lid)
        items += self.menu_bar(lid)
        if mode == "player":
            items += self.stage(lid)
        else:
            items += self.sidebar(lid, cond, video_in_tile=(mode == "library_video"))
            items += self.playlist(lid, cond)
        items += self.seek_row(lid)
        items += self.controls(lid, mode)
        items += self.edges(lid, mode)
        items += self.caption_buttons(lid)
        min_w, min_h = self.MIN_W, self.MIN_H
        return el("Layout", {"id": lid, "width": self.W, "height": self.H, "minwidth": min_w, "minheight": min_h,
                             "maxwidth": 10000, "maxheight": 10000}, items, indent=2)

    def minimal_layout(self) -> str:
        """View > Minimal View, like VLC's Minimal Interface: the title bar, the seek row and the controls. With
        no Video control here, skins2 plays video in its own window. The playlist button, the middle caption
        button and a double click on the title bar bring the full window back."""
        P, L, TB, SEEK, CTRL = self.P, "minimal", self.TB, self.SEEK, self.CTRL
        H = TB + SEEK + CTRL
        items = self.title_bar(L, minimal=True)
        items += self.seek_row(L, y=TB)
        items += self.controls(L, "minimal", y=TB + SEEK)
        e = P(4)  # resize strips along the right edge, matching the rows they sit on (see edges)
        seek = self.tile("seek_bg", P(8), SEEK, C.CONTROLS_BG, "top")
        ctrl = self.tile("ctrl_bg", P(8), CTRL, C.CONTROLS_BG)
        for name, y, h, tile in (("seek", TB, SEEK, seek), ("ctrl", TB + SEEK, CTRL, ctrl)):
            items.append(self.image(f"{L}_edge_r_{name}", self.W - e, y, tile, "tr-tr", width=e, height=h,
                                    resize="mosaic", action="resizeE"))
        h = P(26)
        items.append(self.resume_button(L, self.W - 3 * P(46) - P(8), (TB - h) // 2, h, C.TITLE_BG))
        items += self.caption_buttons(L, minimal=True)
        return el("Layout", {"id": L, "width": self.W, "height": H, "minwidth": self.MIN_W, "minheight": H,
                             "maxwidth": 10000, "maxheight": H}, items, indent=2)

    def eq_window(self) -> str:
        P = self.P
        w, h = P(560), P(276)
        head = P(44)
        c = Canvas(w, h, C.CONTROLS_BG)
        c.rect(0, 0, w, head, C.TITLE_BG)
        c.crisp_rect(0, head - 1, w, 1, C.HAIRLINE)
        c.text("Equalizer", UI_SEMI, P(13), C.TEXT, P(18), head / 2 + cap_height(UI_SEMI, P(13)) / 2)
        labels = ["Preamp", "60", "170", "310", "600", "1K", "3K", "6K", "12K", "14K", "16K"]
        top, bottom = head + P(30), h - P(52)
        # preamp on the left, then the ten bands spread so both side margins match
        x_first, x_last = P(124), w - P(52)
        xs = [P(60)] + [round(x_first + i * (x_last - x_first) / 9) for i in range(10)]
        for db, frac in (("+20 dB", 0.0), ("0 dB", 0.5), ("-20 dB", 1.0)):
            yy = top + (bottom - top) * frac
            c.text(db, UI, P(10), C.TEXT_3, P(10), yy + cap_height(UI, P(10)) / 2)
        c.crisp_rect(P(92), top, 1, bottom - top, C.HAIRLINE)
        for x, label in zip(xs, labels):
            c.rrect(x - P(1.5), top, P(3), bottom - top, P(1.5), C.TRACK)
            c.crisp_rect(round(x - P(6)), round((top + bottom) / 2), P(12), 1, C.TEXT_3)
            lw = text_width(label, UI, P(11))
            c.text(label, UI, P(11), C.TEXT_2, x - lw / 2, h - P(24) + cap_height(UI, P(11)) / 2)
        c.crisp_rect(0, 0, w, 1, C.HAIRLINE)
        c.crisp_rect(0, h - 1, w, 1, C.HAIRLINE)
        c.crisp_rect(0, 0, 1, h, C.HAIRLINE)
        c.crisp_rect(w - 1, 0, 1, h, C.HAIRLINE)
        bg = self.bmp("eq_bg", c.image())
        items = [self.image("eq_bg_img", 0, 0, bg, action="move")]
        # enable switch
        sw_w, sw_h = P(34), P(18)
        sws = {}
        for on in (False, True):
            for state in ("up", "over", "down"):
                s = Canvas(sw_w + P(64), sw_h + P(8), C.TITLE_BG)
                track = C.ACCENT if on else C.TRACK
                if state != "up":
                    track = C.ACCENT_HOVER if on else C.TRACK_HOVER
                s.text("Enable", UI, P(12), C.TEXT_2, 0, s.h / 2 + cap_height(UI, P(12)) / 2)
                tx = P(58)
                s.rrect(tx, P(4), sw_w, sw_h, sw_h / 2, track)
                kx = tx + (sw_w - sw_h / 2) if on else tx + sw_h / 2
                s.ellipse(kx, P(4) + sw_h / 2, sw_h / 2 - P(3), C.WHITE if on else C.TEXT_2)
                sws[(on, state)] = self.bmp(f"eq_sw_{'on' if on else 'off'}_{state}", s.image())
        off = {k: sws[(False, k)] for k in ("up", "over", "down")}
        on = {k: sws[(True, k)] for k in ("up", "over", "down")}
        items.append(self.checkbox("eq_enable", w - P(52) - sw_w - P(64), (head - sw_h - P(8)) // 2, off, on,
                                   "equalizer.isEnabled", "equalizer.enable()", "equalizer.disable()",
                                   "Turn the equalizer on", "Turn the equalizer off", "tl-tl"))
        close = {}
        for state, fill, col in (("up", None, C.TEXT_2), ("over", C.CLOSE_HOVER, C.WHITE), ("down", C.CLOSE_PRESS, C.WHITE)):
            cc = Canvas(P(44), head - 1, C.TITLE_BG)
            if fill:
                cc.rect(0, 0, P(44), head - 1, fill)
            g = P(10)
            x0, y0 = (P(44) - g) / 2, (head - 1 - g) / 2
            cc.line([(x0, y0), (x0 + g, y0 + g)], col, max(1, round(self.s)) * 1.1)
            cc.line([(x0 + g, y0), (x0, y0 + g)], col, max(1, round(self.s)) * 1.1)
            close[state] = self.bmp(f"eq_close_{state}", cc.image())
        items.append(self.button("eq_close", w - P(44), 0, close, "eq.hide()", "Close", "tl-tl"))
        kw, kh = P(18), P(10)
        knobs = {}
        for name, col in (("on", C.ACCENT), ("on_over", C.ACCENT_HOVER), ("off", C.TEXT_3), ("off_over", C.TEXT_2)):
            k = Canvas(kw, kh, None)
            k.big.paste(Image.new("RGBA", k.big.size, rgba(col, 0)))
            k.rrect(0, 0, kw, kh, P(3), col)
            knobs[name] = self.bmp(f"eq_knob_{name}", k.image(), matte=C.CONTROLS_BG)
        sh = bottom - top
        for i, x in enumerate(xs):
            value = "equalizer.preamp" if i == 0 else f"equalizer.band({i - 1})"
            for enabled in (True, False):
                k_up = knobs["on" if enabled else "off"]
                k_over = knobs["on_over" if enabled else "off_over"]
                items.append(el("Slider", {"id": f"eq_s{i}_{int(enabled)}", "x": x - P(10), "y": top,
                                           **slider_box([(P(10), sh), (P(10), 0)]),
                                           "value": value, "up": k_up, "over": k_over, "down": k_over,
                                           "thickness": P(20), "tooltiptext": labels[i],
                                           "visible": "equalizer.isEnabled" if enabled else "not equalizer.isEnabled"},
                                indent=3))
        layout = el("Layout", {"id": "eq_layout", "width": w, "height": h}, items, indent=2)
        return el("Window", {"id": "eq", "visible": "false", "x": P(180), "y": P(220), "dragdrop": "false"},
                  [layout], indent=1)

    def fsc_window(self) -> str:
        P = self.P
        w, h = P(840), P(104)  # room for the chapter buttons beside the speed controls
        r = P(12)
        c = Canvas(w, h, None)
        c.big.paste(Image.new("RGBA", c.big.size, rgba(C.CONTROLS_BG, 0)))
        c.rrect(0, 0, w, h, r, C.CONTROLS_BG, outline=C.TILE_EDGE, width=1)
        bg = self.bmp("fsc_bg", c.image(), matte=C.FSC_MATTE)
        items = [self.image("fsc_bg_img", 0, 0, bg, action="move")]
        items += self.seek_row("fsc", x=0, y=P(10), width=w, anchor_left="tl", anchor_right="tr", prefix="_fsc")
        items += self.controls("fsc", "fsc", y=P(44), width=w, fsc=True)
        layout = el("Layout", {"id": "fsc_layout", "width": w, "height": h}, items, indent=2)
        return el("Window", {"id": "fullscreenController", "position": "South", "ymargin": P(36),
                             "dragdrop": "false"}, [layout], indent=1)

    def popups(self) -> list[str]:
        def menu(mid, items):
            kids = []
            for it in items:
                if it is None:
                    kids.append(el("MenuSeparator", {}, indent=2))
                else:
                    kids.append(el("MenuItem", {"label": it[0], "action": it[1]}, indent=2))
            return el("PopupMenu", {"id": mid}, kids, indent=1)

        opens = [("Open &File...", "dialogs.fileSimple()"), ("&Open Multiple Files...", "dialogs.file()"),
                 ("Open &Folder...", "dialogs.directory()"), ("Open &Disc...", "dialogs.disc()"),
                 ("Open &Network Stream...", "dialogs.net()")]
        media_rest = [None, ("Open playlist...", "playlist.load()"), ("Save Playlist...", "playlist.save()"), None,
                      ("Convert / Stream...", "dialogs.streamingWizard()"), None, ("&Quit", "vlc.quit()")]
        full_vlc = [None, ("Full VLC Menu...", "dialogs.popup()"), ("&Preferences", "dialogs.prefs()")]
        return [
            # VLC's own skin engine keys popup actions by position and stops running the ones past an item it
            # dropped, so the stock menus hold only actions it knows and the engine's copies (opened through
            # ENGINE_MENUS) put the rest where VLC's standard menus have them
            menu("menu_media", opens + media_rest),
            menu("menu_media_engine", opens + [("Open &Capture Device...", "dialogs.capture()"),
                                               ("Open &Recent Media", "vlc.recentMedia()")] + media_rest),
            menu("menu_tools", [("Equalizer", "eq.show()"), ("Media &Information", "dialogs.fileInfo()"),
                                ("&Messages", "dialogs.messages()")] + full_vlc),
            menu("menu_tools_engine", [("Equalizer", "eq.show()"), ("&Effects and Filters", "dialogs.extended()"),
                                       ("Media &Information", "dialogs.fileInfo()"),
                                       ("Bookmarks", "dialogs.bookmarks()"), ("&Messages", "dialogs.messages()")]
                 + full_vlc),
            # Qt's Subtitle menu: Add Subtitle File, then the tracks; the engine lists them after Disable
            menu("menu_subtitle_engine", [("Add &Subtitle File...", "dialogs.subtitle()"), None,
                                          ("Disable", "vlc.subtitleTracks()")]),
            menu("menu_view", [("Show Playlist", "main.setLayout(library_video)"),
                               ("Hide Playlist", "main.setLayout(player)"),
                               ("Minimal View", "main.setLayout(minimal)"), None,
                               ("&Fullscreen", "vlc.fullscreen()"), ("Always on &top", "vlc.onTop()"), None,
                               ("Equalizer", "eq.show()"), ("Change Skin...", "dialogs.changeSkin()"),
                               # engine only, so it stays last (VLC's own skin engine drops it)
                               ("&Advanced Controls", "option.toggle(advanced)")]),
        ]

    def theme_xml(self) -> str:
        P = self.P
        # skins2 makes each layout it adds the active one, so the default view goes last
        layouts = [self.main_layout("player", "player"), self.main_layout("library_video", "library_video"),
                   self.minimal_layout(), self.main_layout("library", "library")]
        windows = [el("Window", {"id": "main", "x": P(120), "y": P(80), "dragdrop": "true", "playondrop": "true"},
                      layouts, indent=1),
                   self.eq_window(), self.fsc_window()]
        popups = self.popups()
        label = {"dark": "", "light": " Light", "black": " True black"}[self.variant]
        info = el("ThemeInfo", {"name": f"{NAME}{label} {__version__} ({round(self.s * 100)}%)", "author": "SysAdminDoc",
                                "webpage": "https://github.com/SysAdminDoc/NocturneVLC"}, indent=1)
        soft = sorted(b for b, img in self._images.items() if b not in self._blended and has_partial_alpha(img))
        if soft:
            raise ValueError(f"bitmaps with soft alpha would render with dark edges in skins2: {soft}")
        self._pack()
        # engine.ini asks the engine for its per-skin features; VLC's own skin engine only stores its keys
        self.files["engine.ini"] = ENGINE_INI.encode("ascii")
        engine_ini = el("IniFile", {"id": "engine", "file": "engine.ini"}, indent=1)
        body = [info, engine_ini, *self._fonts, *self._bitmaps, *popups, *windows]
        check_ids("\n".join(body))
        head = ('<?xml version="1.0" encoding="utf-8"?>\n'
                '<!DOCTYPE Theme PUBLIC "-//VideoLAN//DTD VLC Skins V2.0//EN" "skin.dtd">\n')
        # tooltipfont stays VLC's default: VLC's own skin engine reads the Theme tag before any Font, so a
        # skin font isn't found there. The engine takes the "engine.tooltipfont" Font instead.
        return head + el("Theme", {"version": "2.0", "magnet": "12", "alpha": "255",
                                   "movealpha": "255"}, body) + "\n"


def slider_box(points: list[tuple[int, int]]) -> dict:
    """skins2 scales a slider's knob path and background by (declared size / curve bounding box), and that
    box is (max x + 1, max y + 1) of the curve. Declaring exactly the box keeps both at their drawn size."""
    return {"points": ",".join(f"({x},{y})" for x, y in points),
            "width": max(x for x, _ in points) + 1, "height": max(y for _, y in points) + 1}


def check_ids(xml: str) -> None:
    """skins2's builder also stores each slider's background under "<id>_bg". A control already using
    that id gets freed while its layout still points at it, and VLC crashes on the first redraw."""
    ids = re.findall(r'<(\w+) id="([^"]+)"', xml)
    taken = {i for _, i in ids}
    clash = sorted(i + "_bg" for tag, i in ids if tag == "Slider" and i + "_bg" in taken)
    if clash:
        raise ValueError(f"ids collide with skins2's slider backgrounds: {clash}")


def build(scale: float, variant: str = "dark") -> dict[str, bytes]:
    """Returns every file of the skin, theme.xml included, keyed by path inside the .vlt.

    The paths have no folders. VLC 4's skins2 joins member names onto its backslash temp path with "/" and
    vlc_mkdir_parent splits on backslashes only, so when a folder's entry comes first (VLC 4 lists folders first)
    the temp folder itself is never made and the .vlt fails to load, VLC's own default.vlt included.

    variant: a color set from nocturne.palette.VARIANTS (dark, light or black)."""
    b = Build(scale, variant)
    with C.use(variant):
        xml = b.theme_xml()  # draws bitmaps as a side effect, so it runs before files are collected
    files = dict(b.files)
    files["theme.xml"] = xml.encode("utf-8")
    # the bundled fonts and the drawn icons travel with their licenses (SIL OFL 1.1, ISC)
    files["Inter-OFL.txt"] = (PKG / "fonts" / "OFL.txt").read_bytes()
    files["Lucide-LICENSE.txt"] = (PKG / "icons" / "LICENSE").read_bytes()
    return files
