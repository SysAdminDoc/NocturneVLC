# Roadmap

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs. They follow the Windows app mode, not the skin (dark with the app mode on Dark, seen on a capture 2026-12-30).
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Subtitle and Help on the menu bar open VLC's full menu, which holds the Subtitle and Help submenus. VLC 3 gives skins no way to open those menus, or the Help and About windows, on their own.
- Titles in Arabic, Hindi, Thai and similar scripts show their letters but not every joined or stacked form, because VLC's skin engine doesn't shape text.
- Without the engine (32-bit VLC), Media has no Open Capture Device or Open Recent Media and Tools has no Effects and Filters or Bookmarks, because VLC's own skin engine drops actions it doesn't know. View has no Advanced Controls, the speed readout doesn't reset the speed, the total time doesn't switch to the time left and there's no Continue playback offer, for the same reason. The seek bar has no chapter marks and doesn't show the time under the pointer.
- Tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- In the minimal view a playing video only shows in fullscreen. VLC's skin engine puts a video with no video area in the layout into its fullscreen window, and a skin can't grow the window when a video starts.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

- [ ] P2: A Subtitle menu of its own
  Why: the skin's Subtitle button opens VLC's whole right-click menu, where subtitles sit one submenu down. A 2026-12-29 r/VLC thread called switching subtitle and audio tracks "a chore", and #1 asks for more subtitle tools in the skin.
  Evidence: `modules/gui/qt/menus.cpp:659-660` (Qt's Subtitle menu starts with "Add &Subtitle File..." and "Sub &Track" from `spu-es`); `nocturne/theme.py:367-369` (`("Subtitle", "dialogs.popup()")`); the r/VLC thread; issue #1.
  Touches: `engine/nocturne-engine.patch` (`src/dialogs.cpp` a file dialog with subtitle extensions whose callback calls `input_AddSlave` with `SLAVE_TYPE_SPU`, the way `showChangeSkin` uses its callback; `win32/win32_popup.cpp` entries built from the `spu-es` choices with the current one checked; `parser/interpreter.cpp` the new action), `nocturne/theme.py` (the engine's button drawn over the stock `dialogs.popup()` one, the same fallback the seek row uses), "Limits of VLC skins" (the Subtitle half of the menu bar line now holds only for stock skins2).
  Acceptance: Subtitle opens a dark menu with Add Subtitle File, Disable and one entry per track with the active one checked. An added .srt shows at once, picking a track switches to it, the track entries are grayed with nothing playing, and stock skins2 still opens VLC's full menu from the same button.
  Complexity: M

- [ ] P2: Engine monitor switch for 225%, 250% and 300%
  Why: the skin and Setup have the 225, 250 and 300 builds, but the engine's monitor switch still stops at 200, so dragging VLC to a 250% monitor loads the 200% build.
  Evidence: `matchMonitorScale` in `engine/nocturne-engine.patch` (`want > 200 ? 200`); Setup's `ScaleAt` list in `installer/Nocturne.iss`.
  Touches: `engine/nocturne-engine.patch` (`matchMonitorScale` picks the nearest of 100, 125, 150, 175, 200, 225, 250 and 300, the same list as Setup's `ScaleAt`), engine/README.
  Acceptance: `matchMonitorScale` maps 216, 240 and 288 dpi to 225, 250 and 300 and never asks for a 275 build; the engine builds and a drag between this PC's monitors still switches sizes.
  Complexity: S

- [ ] P3: Keep the original text when FriBidi fails
  Why: skins2 ignores what `fribidi_log2vis` returns and draws from its output buffer even when the call failed, which FriBidi reports by returning zero.
  Evidence: `modules/gui/skins2/src/ft2_font.cpp:167` on VLC 3.0.x; `lib/fribidi.h` in FriBidi 1.0.18 ("Returns: Maximum level found plus one, or zero if any error occurred").
  Touches: `engine/nocturne-engine.patch` (`src/ft2_font.cpp` `drawString`: point `pString` at the FriBidi buffer only when the call returns nonzero; the existing `delete[] pFribidiString` at line 253 still frees it either way, so no second free).
  Acceptance: the patch checks the return, the round trip stays byte-identical, Arabic and Hebrew titles render as before, and a build with the call forced to return zero draws the original text once with one free.
  Complexity: S

- [ ] P3: Build on Python 3.14
  Why: Python 3.13 no longer gets regular Windows installers, and the build's dependencies already ship wheels for 3.14.
  Evidence: PEP 719 ("3.13.16: Thursday, 2026-10-01 (Final regular bugfix release with binary installers)"); PyPI lists `pillow-13.0.0-cp314-cp314-win_amd64.whl` and `resvg_py-0.6.0-cp310-abi3-win_amd64.whl`.
  Touches: the `.venv`, README's Python line, the repo's working notes.
  Acceptance: a fresh 3.14 venv installs `requirements-dev.txt`, the tests pass, and each build's `theme.xml` matches the 3.13 build byte for byte.
  Complexity: S
