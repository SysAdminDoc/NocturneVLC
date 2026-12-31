# Roadmap

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs. They follow the Windows app mode, not the skin (dark with the app mode on Dark, seen on a capture 2026-12-30).
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Subtitle and Help on the menu bar open VLC's full menu, which holds the Subtitle and Help submenus. VLC 3 gives skins no way to open those menus, or the Help and About windows, on their own.
- Titles in Arabic, Hindi, Thai and similar scripts show their letters but not every joined or stacked form, because VLC's skin engine doesn't shape text.
- Without the engine (32-bit VLC), Tools ends with a divider and no Effects and Filters or Bookmarks, because VLC's own skin engine drops actions it doesn't know and the divider before them stays. View has no Advanced Controls, the speed readout doesn't reset the speed, the total time doesn't switch to the time left and there's no Continue playback offer, for the same reason.
- Tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- In the minimal view a playing video only shows in fullscreen. VLC's skin engine puts a video with no video area in the layout into its fullscreen window, and a skin can't grow the window when a video starts.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

- [ ] P1: Backport upstream's skins2 teardown order fix
  Why: VLC 3.0.24's `Dialogs::~Dialogs` unloads Qt's dialogs provider before it removes the `intf-popupmenu` callback, so a popup request from the video thread while VLC quits can reach a provider that's already gone. The engine inherits that order.
  Evidence: VLC commit da7f89c on master (2026-12-08), "skins2: remove the popup callback before unloading the provider". `modules/gui/skins2/src/dialogs.cpp:121-131` on 3.0.x still has the old order, and the patch leaves it alone.
  Touches: `engine/nocturne-engine.patch` (`src/dialogs.cpp`), CHANGELOG.
  Acceptance: the patched destructor deletes the callback before `module_unneed`, the patch round trip stays byte-identical, the DLL builds, and quitting with Ctrl+Q while a video plays leaves no new file in `%APPDATA%\vlc\crashdump` over three hidden-desktop runs.
  Complexity: S

- [ ] P1: Bring the light colors up to WCAG contrast
  Why: in the light set the playing playlist row is 2.66:1 against the list and 2.22:1 when it's also selected (text needs 4.5:1), the seek and volume track is 1.75:1, lit loop and shuffle icons are 2.90:1 and the EQ switch's off track is 1.68:1 (graphics need 3:1). The sidebar headers come in at 4.43:1 and "Nothing playing" at 4.09:1. Dark and true black pass every one of these.
  Evidence: ratios computed from `LIGHT` in `nocturne/palette.py` for the pairs `nocturne/theme.py` draws (playcolor and selcolor at line 463, tracks at 498, 572 and 584, the EQ switch at 872, the sidebar header at 406, the idle text at 484). skins2 draws a playing row's text in the play color whether or not the row is selected, on the selection color when it is (`controls/ctrl_tree.cpp:621` and 638 on 3.0.x). WCAG 2.2 SC 1.4.3 and 1.4.11.
  Touches: `nocturne/palette.py` (`LIGHT` values for `ACCENT`, `ACCENT_HOVER`, `SELECTION`, `TRACK`, `TRACK_HOVER`, `TEXT_3`), `nocturne/theme.py` if the playing row needs its own light color, `tests/test_build.py` (one contrast test over these pairs, the playing row on both the list and the selection color, and the Continue playback label, which is `ACCENT` text on `MENU_BG` at 2.95:1 and on `TITLE_BG` at 2.80:1 in light, for all three color sets, lit icons on their hover and pressed backgrounds included).
  Acceptance: the test passes for dark, light and black at 4.5:1 for text and 3:1 for tracks and icons, the dark `theme.xml` stays byte-identical, and a light capture shows the playing row (selected and not), the Continue playback label and the empty track clearly.
  Complexity: S

- [ ] P2: Refuse skin files whose DOCTYPE points anywhere but skin.dtd
  Why: skins2 reads `theme.xml` with its DTD turned on, so a crafted skin can name a local file as its DTD or an entity and pull local text into the parsed theme. VideoLAN's fix lives in VLC 4's xml module and needs libxml2 2.14, so VLC 3 users won't get it, and the engine is the skins2 they run for every skin.
  Evidence: VLC merge request !10966 (opened 2026-12-14, still open); `modules/gui/skins2/parser/xmlparser.cpp:62` calls `xml_ReaderUseDTD`, and `LoadCatalog` (line 111) maps only the public id `-//VideoLAN//DTD VLC Skins V2.0//EN` to VLC's own `skin.dtd`, so a DOCTYPE with just `SYSTEM "skin.dtd"` skips the catalog. VLC's own default skin uses `<!DOCTYPE Theme PUBLIC "-//VideoLAN//DTD VLC Skins V2.0//EN" "skin.dtd">`.
  Touches: `engine/nocturne-engine.patch` (`parser/xmlparser.cpp` or `src/theme_loader.cpp`: read the prolog before parsing, past the XML declaration, comments and processing instructions, and allow either no DOCTYPE or exactly that public id with system id `skin.dtd` and no internal subset; refuse a UTF-16 or UTF-32 byte order mark; otherwise log and fail the load).
  Acceptance: Nocturne, VLC's default skin and eDark still load (if eDark's DOCTYPE differs, allow its form only when it resolves to VLC's own DTD). Test `theme.xml` files are refused with a `nocturne` log line, VLC falling back the way it does for any broken skin, when the DOCTYPE names `C:\Windows\win.ini`, declares an entity in an internal subset or uses `SYSTEM "skin.dtd"` with a `skin.dtd` packed beside it, when a comment comes before any of those, and when the file is UTF-16.
  Complexity: S

- [ ] P2: Refresh the engine folder's plugin cache after a VLC update
  Why: VLC only accepts a `plugins.dat` whose header names the running version. After VLC updates past 3.0.24, every 64-bit program built on libVLC goes back to loading the engine DLL to scan its folder, until Nocturne's Setup runs again.
  Evidence: `src/modules/cache.c:65` (`#define CACHE_STRING "cache "PACKAGE_NAME" "PACKAGE_VERSION`) and the header check at 391-398. `src/modules/bank.c` loads any plugin it has no cache entry for with `module_InitDynamic`.
  Touches: `engine/nocturne-engine.patch` (`src/skin_main.cpp`: compare the engine folder's `plugins.dat` header with "cache vlc " plus the running version, and when they differ start `<VLC folder>\vlc-cache-gen.exe "<engine folder>"` hidden with `CREATE_NO_WINDOW`, once per start). The running version has to come from `libvlccore.dll`'s version resource (`FindResource` and `LoadResource` on the loaded module, kernel32 only): libvlccore exports no version call, `PACKAGE_VERSION` is fixed at build time, and `ALLOWED_IMPORTS` in `tools/build_engine.py` has no `version.dll`.
  Acceptance: with the header's version edited to another one, a single VLC start under the skin rewrites `plugins.dat` with the running version and no window flashes. A start with a current cache starts nothing. A missing `plugins.dat`, a missing `vlc-cache-gen.exe` or an unreadable version resource leaves VLC starting as it does today. The log says which happened, and `check_dll` still passes.
  Complexity: M

- [ ] P2: Tell people on VLC older than 3.0.24 to update
  Why: VLC 3.0.23 and earlier carry the skin archive path traversal and heap overflow that 3.0.24 fixed, and 32-bit or hand installs run that stock skins2. Setup only checks that the version starts with "3.".
  Evidence: VideoLAN SB-VLC-3024 ("Affected versions : VLC media player 3.0.23 and earlier"); `installer/Nocturne.iss:243`, where the version is only read for 64-bit VLC (the 32-bit branch at 238 returns first).
  Touches: `installer/Nocturne.iss` (read `GetVersionNumbersString` and compare it with 3.0.24.0 on its own, apart from `DetectEngine`, so 32-bit VLC gets the warning too; add a line to the last page and the log), the Install line in README.
  Acceptance: pointed at a 64-bit and a 32-bit VLC 3.0.23 `vlc.exe`, Setup's last page says to update VLC and links videolan.org. With 3.0.24 it says nothing, and silent installs only log it.
  Complexity: S

- [ ] P2: Leave VLC 4 on its own interface
  Why: Setup leaves the engine out for VLC 4 but still writes `intf=skins2,any` and the skin, and VLC 4 nightlies never finish unpacking Nocturne's skin, so VLC opens no window at all. A VLC 3 install with Nocturne that updates to 4 lands in the same place, and VLC's 4.0 milestone is due 2027-01-31.
  Evidence: `installer/Nocturne.iss:243-246` (`DetectEngine` logs "is not VLC 3, so the Nocturne engine is left out") while the vlcrc edit at 705 (`SetKeyLine(Text, 'intf', IntfLine)`) runs either way; README.md:57; the VLC 4 unpacking item in Roadmap_Blocked.md; the GitLab 4.0 milestone.
  Touches: `installer/Nocturne.iss` (with VLC 4 found, copy the skin but leave `intf` and `skins2-last` alone, and say why on the last page and in the log), README (Install keeps one line on VLC 4; Troubleshooting says that if VLC stops opening after an update to VLC 4, uninstalling Nocturne from Settings > Apps puts VLC's own interface back).
  Acceptance: pointed at a VLC 4 nightly `vlc.exe`, Setup copies the skin, leaves vlcrc's `intf` as it was and says VLC 4 can't run the skin yet. With 3.0.24 nothing changes. A VLC 4 nightly started once over a 3.0.24 vlcrc holding Nocturne's lines shows whether it reads them, and the Troubleshooting line follows what it does. Uninstalling still restores the previous `intf` when it holds Nocturne's value.
  Complexity: S

- [ ] P2: A-B loop in Advanced Controls
  Why: VLC's standard advanced row is record, snapshot, A-B loop and frame by frame. Nocturne's has three of the four, and MPC-BE has had A-B repeat since 2021.
  Evidence: `modules/gui/qt/components/controller.hpp:39` (`ADV_TB_DEFAULT "12;11;13;14"`) and `InputManager::setAtoB` in `modules/gui/qt/input_manager.cpp`; the MPC-BE changelog ("Added "Repeat A-B" functionality.").
  Touches: `engine/nocturne-engine.patch` (`commands/cmd_input.cpp` a `vlc.abLoop()` command, `parser/interpreter.cpp`, `src/vlcproc.cpp` seeking back to A once the time passes B and clearing on a new input, two bool vars for the button's look), `nocturne/theme.py` (a three-state button in the advanced row before next frame, as in Qt), `tests/test_build.py`. Advanced Controls is already engine-only, so the stock skins2 line in "Limits of VLC skins" needs no change.
  Acceptance: the first click marks A, the second marks B and playback loops between them, the third clears it. The button shows each state, a new file clears it, the row still fits at the minimum width (raise `MIN_W` and the installer's MinWidth together if it has to grow), and stock skins2 drops the button while the rest of the row stays where it is.
  Complexity: M

- [ ] P2: Seek bar shows the time under the pointer and chapter marks
  Why: VLC's own seek bar shows the time under the mouse and marks where chapters start. Nocturne's tooltip only shows elapsed and total time, and its bar has no marks. MPC-HC added a seekbar preview on 2026-12-17, and an r/VLC post about a seek-preview companion app was among the month's top posts.
  Evidence: `modules/gui/qt/util/input_slider.cpp:116` (TimeTooltip) and line 494 (`option.points << point.time`); MPC-HC 2.8.7 release notes; r/VLC top posts for 2026-12.
  Touches: `engine/nocturne-engine.patch` (`controls/ctrl_slider.cpp` and `ctrl_slider.hpp`: today only `CtrlSliderCursor` has tooltip text and `CtrlSliderBg` inherits an empty one, so give the background the hovered time on mouse moves; `src/tooltip.cpp` so a visible tooltip moves with new text instead of keeping its first spot; ticks at the seekpoint times from `INPUT_GET_TITLE_INFO`; `src/vlcproc.cpp`, whose input callback forwards `INPUT_EVENT_CHAPTER` but drops `INPUT_EVENT_TITLE` at its `default: return VLC_SUCCESS;`), `nocturne/theme.py` (a tick bitmap under a fixed id the engine looks up, which stock skins2 leaves unused), the stock skins2 line in "Limits of VLC skins".
  Acceptance: hovering the seek bar shows the time at the pointer and follows it, and leaving shows elapsed and total again, in the main, minimal and fullscreen controls and after a resize. An MKV with chapters shows one tick per chapter start at all five scales and in all three color sets and redraws them after a title switch, a file without chapters or a stream with no length shows none, the volume slider stays as it is, and stock skins2 behaves as it does today.
  Complexity: L

- [ ] P2: Media > Open Recent Media
  Why: VLC's standard Media menu lists recent media and the skin's doesn't. The engine already reads that list from `vlc-qt-interface.ini` for Continue playback.
  Evidence: `modules/gui/qt/menus.cpp:376-382` ("Open &Recent Media", shown only when `qt-recentplay` is on, placed after Open Network Stream and Open Capture Device, above the first divider); `modules/gui/qt/recents.cpp:84-118` (`addRecent` skips everything when the setting is off and anything `qt-recentplay-filter` matches, caps the list and calls `save()` on every add, and the destructor saves again at exit); `VlcProc::loadResumeTimes` in `engine/nocturne-engine.patch` already parses `[RecentsMRL]`, but into a `std::map` that drops the order. Stock skins2 keys popup actions by position in a `std::map` and runs one only when `n < m_actions.size()` (`src/popup.cpp:76`), so a dropped item in mid-menu turns off the last entries, Quit included. That's why engine-only items sit last today.
  Touches: `engine/nocturne-engine.patch` (`win32/win32_popup.cpp` a submenu built from `[RecentsMRL] list=` in order each time it opens, at most ten items as Qt shows, so Qt's filter and cap come with it; `parser/interpreter.cpp` the new action and one that opens a named popup; only if Qt turns out not to add files played under a skin, `src/vlcproc.cpp` adding them with Qt's rules), `nocturne/theme.py` (a second Media popup in Qt's order, opened by an engine-only Media button stacked over the stock one, so stock skins2 drops the button and keeps today's menu; the same for Tools, which lets stock Tools lose its trailing divider), `tests/test_build.py`, the stock skins2 lines in "Limits of VLC skins".
  Acceptance: with the engine, Media > Open Recent Media sits where VLC puts it and opens a dark list of the same items VLC's own menu would show, newest first. Picking one plays it, files played this session show up without a restart, `qt-recentplay=0` hides the entry and records nothing, a path matching `qt-recentplay-filter` never shows, and Quit stays last. There's no Clear entry: Qt keeps its own copy of the list and rewrites the file on the next add and at exit, and its Clear isn't reachable under a skin. Stock skins2 gets today's Media menu and a Tools menu with no trailing divider, every entry working.
  Complexity: M

- [ ] P2: A Subtitle menu of its own
  Why: the skin's Subtitle button opens VLC's whole right-click menu, where subtitles sit one submenu down. A 2026-12-29 r/VLC thread called switching subtitle and audio tracks "a chore", and #1 asks for more subtitle tools in the skin.
  Evidence: `modules/gui/qt/menus.cpp:659-660` (Qt's Subtitle menu starts with "Add &Subtitle File..." and "Sub &Track" from `spu-es`); `nocturne/theme.py:367-369` (`("Subtitle", "dialogs.popup()")`); the r/VLC thread; issue #1.
  Touches: `engine/nocturne-engine.patch` (`src/dialogs.cpp` a file dialog with subtitle extensions whose callback calls `input_AddSlave` with `SLAVE_TYPE_SPU`, the way `showChangeSkin` uses its callback; `win32/win32_popup.cpp` entries built from the `spu-es` choices with the current one checked; `parser/interpreter.cpp` the new action), `nocturne/theme.py` (the engine's button drawn over the stock `dialogs.popup()` one, the same fallback the seek row uses), "Limits of VLC skins" (the Subtitle half of the menu bar line now holds only for stock skins2).
  Acceptance: Subtitle opens a dark menu with Add Subtitle File, Disable and one entry per track with the active one checked. An added .srt shows at once, picking a track switches to it, the track entries are grayed with nothing playing, and stock skins2 still opens VLC's full menu from the same button.
  Complexity: M

- [ ] P2: Skin builds for 225%, 250% and 300% display scaling
  Why: Windows offers 225, 250 and 300 percent, but Setup and the engine stop at 200, so a 250% screen gets a window drawn at 80% of its size. Zoom Player only sells its 4K skins with its lifetime license.
  Evidence: Microsoft Learn `DEVICE_SCALE_FACTOR` (`SCALE_225_PERCENT`, `SCALE_250_PERCENT`, `SCALE_300_PERCENT`) and the XAML scaling plateaus page; `matchMonitorScale` in `engine/nocturne-engine.patch` (`want > 200 ? 200`); `installer/Nocturne.iss:327-374`; the Zoom Player shop page.
  Touches: `nocturne/__init__.py` (SCALES), `installer/Nocturne.iss` (Files entries; `DetectSize` and `NextButtonClick` both count in steps of 25 from 100, which a list that jumps from 250 to 300 breaks, so the pick, the fit fallback, the size page and `/SIZE=` all use one list of sizes), `engine/nocturne-engine.patch` (`matchMonitorScale`: the same list), `tests/test_build.py` (`test_every_reference_resolves` covers only 1.0, 1.25 and 2.0 in dark today), README. `tools/release.py` already follows `SCALES`.
  Acceptance: `python -m nocturne build` writes the 225, 250 and 300 builds in all three colors and `test_every_reference_resolves` runs over every scale and color. Setup's pick and `matchMonitorScale` map 216, 240 and 288 dpi to 225, 250 and 300, a 288 dpi screen whose work area can't fit 300 gets 250 (never a 275 that doesn't exist), the last choice on the size page is 300, and `/SIZE=275` is refused. The CHANGELOG says how much bigger Setup got.
  Complexity: M

- [ ] P3: Media > Open Capture Device
  Why: VLC's standard Media menu has it for webcams, capture cards and the desktop, and Qt's dialogs provider still answers that request under a skin.
  Evidence: `modules/gui/qt/menus.cpp:369-370` ("Open &Capture Device...", right after Open Network Stream); `modules/gui/qt/dialogs_provider.cpp:165` (`case INTF_DIALOG_CAPTURE:`). The engine's `dialogs.extended()` and `dialogs.bookmarks()` go the same way.
  Touches: `engine/nocturne-engine.patch` (`commands/cmd_dialogs.hpp`, `parser/interpreter.cpp`, `src/dialogs.cpp`), `nocturne/theme.py` (the engine's own Media popup from Open Recent Media, after Open Network Stream).
  Acceptance: Media > Open Capture Device opens VLC's Open Media window on its Capture Device tab, Quit stays last, and stock skins2 shows today's Media menu.
  Complexity: S

- [ ] P3: Say where VLC's extensions live under the skin
  Why: subtitle generators like VLC Live Subs are Lua extensions, and under a skin VLC lists extensions only in Tools > Full VLC Menu > Interface, which nobody would guess. #1 asks for subtitle generation in the skin.
  Evidence: `modules/gui/qt/menus.cpp:1095-1118` (the skins-only "Interface" submenu ends with `ExtensionsMenu`); the VLC Live Subs manual; issue #1.
  Touches: README Troubleshooting (one line).
  Acceptance: README says in one line that extensions sit under Tools > Full VLC Menu > Interface, matching what `menus.cpp:1095-1118` builds when Qt runs as the dialogs provider. Qt's popups don't draw on the hidden desktop, so the source is the check.
  Complexity: S

- [ ] P3: Keep the original text when FriBidi fails
  Why: skins2 ignores what `fribidi_log2vis` returns and draws from its output buffer even when the call failed, which FriBidi reports by returning zero.
  Evidence: `modules/gui/skins2/src/ft2_font.cpp:167` on VLC 3.0.x; `lib/fribidi.h` in FriBidi 1.0.18 ("Returns: Maximum level found plus one, or zero if any error occurred").
  Touches: `engine/nocturne-engine.patch` (`src/ft2_font.cpp` `drawString`: point `pString` at the FriBidi buffer only when the call returns nonzero; the existing `delete[] pFribidiString` at line 253 still frees it either way, so no second free).
  Acceptance: the patch checks the return, the round trip stays byte-identical, Arabic and Hebrew titles render as before, and a build with the call forced to return zero draws the original text once with one free.
  Complexity: S

- [ ] P3: Build FriBidi from its pinned tarball so the toolchain fallback stands alone
  Why: `--toolchain` swaps the compilers, but the build still needs MSYS2's mingw64 `libfribidi.a`, `cmake.exe` and `ninja.exe`, and MSYS2 has begun dropping MINGW64 builds of leaf packages.
  Evidence: `msys_root` in `tools/build_engine.py:121-133`; MSYS2 news for 2026-10-24.
  Touches: `tools/build_engine.py` (compile FriBidi 1.0.18 from the tarball it already pins, with the chosen compiler; find cmake and ninja on PATH as well; `collect_licenses` copies the FriBidi, winpthreads and CRT license files from MSYS2's `share/licenses` today, so take FriBidi's from its tarball and the other two from the toolchain; `toolchain_versions` and the include and library paths), `engine/README.md`.
  Acceptance: with MSYS2 out of reach, `py -3.13 tools/build_engine.py --toolchain <llvm-mingw folder>` finishes the whole run: a DLL that `check_dll` passes and that draws a right-to-left title, every license file, a source archive and a TOOLCHAIN.txt naming the compilers actually used.
  Complexity: M

- [ ] P3: Build on Python 3.14
  Why: Python 3.13 no longer gets regular Windows installers, and the build's dependencies already ship wheels for 3.14.
  Evidence: PEP 719 ("3.13.16: Thursday, 2026-10-01 (Final regular bugfix release with binary installers)"); PyPI lists `pillow-13.0.0-cp314-cp314-win_amd64.whl` and `resvg_py-0.6.0-cp310-abi3-win_amd64.whl`.
  Touches: the `.venv`, README's Python line, the repo's working notes.
  Acceptance: a fresh 3.14 venv installs `requirements-dev.txt`, the tests pass, and each build's `theme.xml` matches the 3.13 build byte for byte.
  Complexity: S

- [ ] P3: Shorten the README's Install section
  Why: Install runs four long paragraphs of engine, dark mode and VLC 4 detail before the hand-install steps, and most readers only need Setup, the SmartScreen note and the switches.
  Evidence: `README.md:45-59`; `engine/README.md` already covers the engine.
  Touches: `README.md`, `engine/README.md`.
  Acceptance: Install fits on one screen (Setup, SmartScreen, switches, hand install, one line saying VLC 4 can't run the skin yet), the engine and dark mode detail lives in `engine/README.md` behind one link, and nothing a script reads from README changes.
  Complexity: S
