import re
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from nocturne import SCALES
from nocturne import palette as C
from nocturne.palette import VARIANTS
from nocturne.package import write_vlt
from nocturne.raster import rgba
from nocturne.theme import Build, build

BITMAP_ATTRS = {"image", "up", "down", "over", "up1", "up2", "down1", "down2", "over1", "over2",
                "bgimage", "itemimage", "openimage", "closedimage"}


@pytest.mark.parametrize("variant", VARIANTS)
@pytest.mark.parametrize("scale", SCALES)
def test_every_reference_resolves(scale, variant):
    files = build(scale, variant)
    root = ET.fromstring(files["theme.xml"])
    bitmaps = {e.get("id") for e in root.iter() if e.tag in ("Bitmap", "SubBitmap")}
    fonts = {e.get("id") for e in root.iter("Font")}
    for e in root.iter():
        for attr in BITMAP_ATTRS & e.attrib.keys():
            if e.get(attr) != "none":
                assert e.get(attr) in bitmaps, (e.tag, e.get("id"), attr)
        if "font" in e.attrib:
            assert e.get("font") in fonts, (e.tag, e.get("id"))
        if e.tag in ("Bitmap", "Font"):
            assert e.get("file") in files, e.get("file")
    for s in root.iter("Slider"):
        # skins2 stretches knob and background by declared size / curve box, so they must match
        pts = [tuple(map(int, p)) for p in re.findall(r"\((-?\d+),(-?\d+)\)", s.get("points"))]
        if s.get("width"):
            assert int(s.get("width")) == max(x for x, _ in pts) + 1, s.get("id")
            assert int(s.get("height")) == max(y for _, y in pts) + 1, s.get("id")


@pytest.mark.parametrize("scale", SCALES)
def test_tooltip_font_is_inter_for_the_engine_and_vlcs_default_without_it(scale):
    root = ET.fromstring(build(scale, "dark")["theme.xml"])
    fonts = {e.get("id"): e for e in root.iter("Font")}
    tip = fonts["engine.tooltipfont"]
    assert tip.get("file") == "Inter-Medium.ttf"
    assert tip.get("size") == fonts["f_time_ph"].get("size")  # the skin's small text size at this scale
    assert "tooltipfont" not in root.attrib  # VLC's own skin engine keeps its default font


VLC_MSGIDS = {line for line in (Path(__file__).parent / "vlc_msgids.txt").read_text(encoding="utf-8").splitlines()
              if line and not line.startswith("#")}
# labels VLC's catalog doesn't carry, which stay English (the Limits list in ROADMAP.md names them)
SKIN_ONLY = {"Change Skin...", "Full VLC Menu...", "Hide Playlist", "Show Playlist", "Minimal View", "Close",
             "Full View", "Maximize", "Restore Down", "Show Equalizer", "Hide Equalizer", "Turn the equalizer on",
             "Turn the equalizer off", "Show Time Left", "Show Total Time", "Stop Recording", "Unmute",
             "A-B Loop: Mark A", "A-B Loop: Mark B", "A-B Loop: Clear"}


@pytest.mark.parametrize("scale", SCALES)
def test_labels_and_tooltips_are_vlc_msgids_the_engine_translates(scale):
    files = build(scale, "dark")
    root = ET.fromstring(files["theme.xml"])
    ini = [e for e in root.iter("IniFile") if e.get("id") == "engine"]
    assert len(ini) == 1 and b"translate=yes" in files[ini[0].get("file")]
    for e in root.iter():
        for attr in ("label", "tooltiptext", "tooltiptext1", "tooltiptext2"):
            text = e.get(attr)
            if not text or re.fullmatch(r"[\d.]+K?|\$T / \$D|Volume: \$V%", text):
                continue  # numbers and live values have nothing to translate
            assert text in VLC_MSGIDS or text in SKIN_ONLY, (e.tag, e.get("id"), text)
            if attr != "label":
                assert "&" not in text, text  # FreeType draws tooltips and would show the "&"


def test_engine_ini_asks_for_the_engines_playlist_features():
    files = build(1.25)
    root = ET.fromstring(files["theme.xml"])
    ini = [e for e in root.iter("IniFile") if e.get("id") == "engine"]
    lines = files[ini[0].get("file")].decode("ascii").split()
    # the engine reads these as engine.skin.<key>; VLC's own skin engine only stores them
    assert lines[0] == "[skin]" and "playlist=only" in lines and "durations=yes" in lines


def test_chapter_buttons_only_for_inputs_with_chapters():
    root = ET.fromstring(build(1.25)["theme.xml"])
    buttons = {e.get("id"): e for e in root.iter("Button")}
    for layout in ("library", "library_video", "player", "fsc"):
        for side, action in (("prev", "dvd.previousChapter()"), ("next", "dvd.nextChapter()")):
            b = buttons[f"{layout}_ch_{side}"]
            assert b.get("action") == action and b.get("visible") == "dvd.isActive"


def test_engine_menus_open_over_stock_ones_that_hold_only_stock_actions():
    root = ET.fromstring(build(1.25)["theme.xml"])
    menus = {e.get("id"): [i.get("action") for i in e] for e in root.iter("PopupMenu")}
    # actions VLC's own skin engine drops (it then stops running every item after the dropped one)
    engine_only = {"dialogs.capture()", "vlc.recentMedia()", "dialogs.extended()", "dialogs.bookmarks()",
                   "dialogs.subtitle()", "vlc.subtitleTracks()"}
    for stock in ("menu_media", "menu_tools"):
        assert not engine_only & set(menus[stock]), stock
        assert menus[stock][-1] is not None, f"{stock} ends with a divider"
    media = menus["menu_media_engine"]
    # Qt's order (menus.cpp FileMenu): network, capture, recent, then the first divider; Quit last
    net = media.index("dialogs.net()")
    assert media[net + 1:net + 4] == ["dialogs.capture()", "vlc.recentMedia()", None]
    assert media[-1] == "vlc.quit()"
    assert {"dialogs.extended()", "dialogs.bookmarks()"} <= set(menus["menu_tools_engine"])
    # the engine lists the subtitle tracks after Disable each time the menu opens
    assert menus["menu_subtitle_engine"] == ["dialogs.subtitle()", None, "vlc.subtitleTracks()"]
    for layout in root.iter("Layout"):
        buttons = [b for b in layout.iter("Button")]
        ids = [b.get("id") for b in buttons]
        lid = layout.get("id")
        if f"{lid}_menu_media" not in ids:
            continue
        for name in (n.lower() for n in Build.ENGINE_MENUS):
            stock, engine = ids.index(f"{lid}_menu_{name}"), ids.index(f"{lid}_menu_{name}_engine")
            assert engine > stock, (lid, name)  # later is on top
            assert buttons[engine].get("action") == f"engine.popup(menu_{name}_engine)"
            for attr in ("x", "y", "up", "lefttop"):
                assert buttons[engine].get(attr) == buttons[stock].get(attr), (lid, name, attr)


def test_speed_readout_lets_clicks_through_to_normal_speed():
    root = ET.fromstring(build(1.0)["theme.xml"])
    buttons = {e.get("id"): e for e in root.iter("Button")}
    texts = {e.get("id"): e for e in root.iter("Text")}
    for layout in ("library", "library_video", "player", "fsc"):
        assert buttons[f"{layout}_slower"].get("action") == "vlc.slower()"
        assert buttons[f"{layout}_faster"].get("action") == "vlc.faster()"
        reset, rate = buttons[f"{layout}_speed"], texts[f"{layout}_speed_txt"]
        assert reset.get("action") == "vlc.normalSpeed()"
        assert rate.get("text") == "$Rx" and rate.get("focus") == "false"
        assert (rate.get("x"), rate.get("lefttop")) == (reset.get("x"), reset.get("lefttop"))


def test_time_left_toggle_falls_back_to_total_time_without_the_engine():
    root = ET.fromstring(build(1.25)["theme.xml"])
    ids = [e.get("id") for e in root.iter() if e.get("id")]  # document order is drawing order
    byid = {e.get("id"): e for e in root.iter() if e.get("id")}
    for p in ("library", "library_video", "player", "fsc_fsc"):
        for tag in ("show_rem", "show_len"):
            assert byid[f"{p}_t_{tag}"].get("action") == "option.toggle(remaining)"
        assert byid[f"{p}_t_rem"].get("text") == "-$l"
        assert byid[f"{p}_t_rem_cover"].get("visible") == "not engine.isLoaded"
        # stock skins2 shows everything that names an option, so later controls must cover the time left
        # while playing and the total time while stopped
        order = [ids.index(f"{p}_t_{s}") for s in ("rem", "rem_cover", "len", "len0_cover", "len0")]
        assert order == sorted(order)


def test_advanced_controls_toggle_from_the_view_menu_and_fit_at_the_smallest_width():
    b = Build(1.0)
    root = ET.fromstring(b.theme_xml())
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    byid = {e.get("id"): e for e in root.iter() if e.get("id")}
    view = [e for e in root.iter("PopupMenu") if e.get("id") == "menu_view"][0]
    assert list(view)[-1].get("action") == "option.toggle(advanced)"  # engine-only items go last
    assert "fsc_rec" not in byid
    for p in ("library", "library_video", "player"):
        assert byid[f"{p}_rec"].get("action1") == "vlc.toggleRecord()"
        assert byid[f"{p}_snap"].get("action") == "vlc.snapshot()"
        assert byid[f"{p}_frame"].get("action") == "vlc.nextFrame()"
        assert all(byid[f"{p}_{c}"].get("visible") == "option.advanced" for c in ("rec", "snap", "frame"))
        # A-B loop sits between snapshot and next frame, as in VLC's own row, one button per state in one spot
        ab = [byid[f"{p}_{c}"] for c in ("ab", "ab_a", "ab_on")]
        assert {e.get("action") for e in ab} == {"vlc.abLoop()"} and len({e.get("x") for e in ab}) == 1
        assert int(byid[f"{p}_snap"].get("x")) < int(ab[0].get("x")) < int(byid[f"{p}_frame"].get("x"))
        assert [e.get("visible") for e in ab] == ["option.advanced and not engine.abA and not engine.abLoop",
                                                  "option.advanced and engine.abA", "option.advanced and engine.abLoop"]
        assert byid[f"{p}_adv_cover"].get("visible") == "not engine.isLoaded"
        assert ids.index(f"{p}_adv_cover") > max(ids.index(f"{p}_frame"), ids.index(f"{p}_ab_on"))
        cover_x = int(byid[f"{p}_adv_cover"].get("x"))
        assert cover_x == int(byid[f"{p}_rec"].get("x"))  # the cover still starts at the row's first button
        # right-anchored controls move left by the width the window loses
        rec_left = int(byid[f"{p}_rec"].get("x")) - (b.W - b.MIN_W)
        chapters_right = int(byid[f"{p}_ch_next"].get("x")) + b.P(36)
        assert rec_left >= chapters_right + b.P(8)


@pytest.mark.parametrize("scale", [1.0, 1.25])
def test_volume_wedge_marks_100_percent_at_the_knob_midpoint(scale):
    b = Build(scale)
    b.theme_xml()
    frames = b._images["vol_seq"]
    w, h = frames.width, frames.height // 101
    full = frames.crop((0, 100 * h, w, 101 * h))
    bottom = h - 1
    mid = (w - 1) // 2  # the knob's x at 100% (the slider spans 0 to w - 1)
    assert full.getpixel((mid, bottom))[:3] == rgba(C.CONTROLS_BG)[:3]
    for x in (mid - 4, mid + 4):  # the gap is 2 to 3 pixels wide at these scales
        assert full.getpixel((x, bottom))[:3] == rgba(C.ACCENT)[:3]


@pytest.mark.parametrize("scale", [1.0, 3.0])
def test_chapter_tick_covers_the_seek_track_in_the_bar_color(scale):
    # the engine draws "seek_tick" centered on the curve row at each chapter start, so it has to cut the
    # whole track (filled or not) and stay inside the bar's own frame
    b = Build(scale)
    root = ET.fromstring(b.theme_xml())
    assert "seek_tick" in {e.get("id") for e in root.iter("SubBitmap")}
    tick = b._images["seek_tick"]
    track = b._images["seek_seq"]
    hb = track.height // 100
    assert tick.width >= 2 and tick.height % 2 == 1 and b.P(4) < tick.height < hb
    assert {tick.getpixel((x, y))[:3] for x in range(tick.width) for y in range(tick.height)} == {
        rgba(C.CONTROLS_BG)[:3]}


def test_generated_fonts_dont_change_with_the_clock(monkeypatch):
    # fontTools stamps head.modified with the save time unless told not to, which made every build differ
    from fontTools.ttLib.tables import _h_e_a_d

    from nocturne import fonts as F
    out = []
    for stamp in (3_800_000_000, 3_900_000_000):
        monkeypatch.setattr(_h_e_a_d, "timestampNow", lambda stamp=stamp: stamp)
        out.append((F.time_font("Inter-Medium.ttf"), F.row_font("Inter-Regular.ttf", 13, 32)[0]))
    assert out[0] == out[1]


def test_vlt_has_theme_first(tmp_path):
    out = write_vlt(build(1.0), tmp_path / "Nocturne-100.vlt")
    with tarfile.open(out, "r:") as tf:
        names = tf.getnames()
    assert names[0] == "theme.xml"
    assert all("/" not in n and "\\" not in n and ".." not in n for n in names)  # VLC 4 can't unpack folders


def test_light_and_true_black_recolor_the_skin_and_leave_dark_alone():
    dark = build(1.0)["theme.xml"]
    light = build(1.0, "light")["theme.xml"].decode("utf-8")
    assert f'color="{C.LIGHT["TEXT_2"]}"' in light and f'color="{C.DARK["TEXT_2"]}"' not in light
    assert 'name="Nocturne Light ' in light
    with C.use("black"):
        b = Build(1.0, "black")
        b.theme_xml()
    frames = b._images["vol_seq"]
    h = frames.height // 101
    assert frames.getpixel(((frames.width - 1) // 2, 101 * h - 1))[:3] == (0, 0, 0)  # the wedge's gap shows the row
    assert build(1.0)["theme.xml"] == dark  # the palette is back to dark after the other builds


def _contrast(a, b):
    def lum(color):
        c = [v / 255 for v in rgba(color)[:3]]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# (foreground, background) pairs theme.py draws, with WCAG 2.2's minimum: 4.5 for text (1.4.3), 3 for tracks,
# icons and switch parts (1.4.11)
DRAWN_PAIRS = [
    ("ACCENT_HOVER", "LIST_BG", 4.5),  # the playing playlist row
    ("ACCENT_HOVER", "SELECTION", 4.5),  # the playing row while it's also selected (ctrl_tree.cpp keeps playcolor)
    ("ACCENT", "MENU_BG", 4.5),  # Continue playback in the menu bar
    ("ACCENT", "TITLE_BG", 4.5),  # Continue playback in the minimal view's title bar
    ("TEXT_3", "SIDEBAR_BG", 4.5),  # sidebar headings
    ("TEXT_3", "STAGE_BG", 4.5),  # "Nothing playing"
    ("TRACK", "CONTROLS_BG", 3),  # the empty seek and volume track
    ("TRACK", "TITLE_BG", 3),  # the EQ switch when it's off
    ("TRACK_HOVER", "TITLE_BG", 3),
    ("ACCENT", "CONTROLS_BG", 3),  # lit loop, shuffle, mute and record icons, the filled track
    ("ACCENT_HOVER", "HOVER", 3),  # a lit icon under the pointer
    ("ACCENT_HOVER", "PRESS", 3),  # and pressed
    ("ACCENT", "SELECTION", 3),  # the sidebar's Playlist icon and bar
    ("ON_ACCENT", "ACCENT", 3),  # the play button's glyph
    ("ON_ACCENT", "ACCENT_HOVER", 3),
    ("ON_ACCENT", "ACCENT_PRESS", 3),
]


@pytest.mark.parametrize("variant", sorted(C.VARIANTS))
def test_colors_meet_wcag_contrast(variant):
    colors = C.VARIANTS[variant]
    low = [(fg, bg, round(_contrast(colors[fg], colors[bg]), 2)) for fg, bg, need in DRAWN_PAIRS
           if _contrast(colors[fg], colors[bg]) < need]
    assert not low


def test_minimal_view_is_the_two_bars_at_a_fixed_height_and_opens_from_the_view_menu():
    b = Build(1.25)
    root = ET.fromstring(b.theme_xml())
    mini = next(e for e in root.iter("Layout") if e.get("id") == "minimal")
    height = b.TB + b.SEEK + b.CTRL
    assert int(mini.get("height")) == int(mini.get("minheight")) == int(mini.get("maxheight")) == height
    assert int(mini.get("minwidth")) == b.MIN_W  # the whole control row still fits
    tags = {e.tag for e in mini.iter()}
    assert "Video" not in tags and "Playlist" not in tags
    assert any(e.get("action") == "main.setLayout(library)" for e in mini.iter("Button"))  # the Full View button
    view = next(e for e in root.iter("PopupMenu") if e.get("id") == "menu_view")
    assert ("Minimal View", "main.setLayout(minimal)") in [(i.get("label"), i.get("action")) for i in view]


def test_continue_offer_sits_in_every_main_layout_behind_the_engine_only_action():
    root = ET.fromstring(build(1.0)["theme.xml"])
    for layout in ("player", "library_video", "library", "minimal"):
        lay = next(e for e in root.iter("Layout") if e.get("id") == layout)
        offers = [e for e in lay.iter("Button") if e.get("action") == "vlc.resume()"]
        assert len(offers) == 1 and offers[0].get("visible") == "engine.canResume", layout
