# Roadmap

## Open

- Mark 100% on the volume wedge. VLC skins scale volume to 200%, so 100% sits in the middle and reads like half volume. A small tick at the midpoint of the wedge frames would fix that.
- Minimal layout to match VLC's View > Minimal Interface: controls and seek bar only, no playlist. (Research 2026-12-30: VeLoCity's audio mini window, material3-vlc's mini player and Hind's compact audio mode show people want this.)
- Light variant built from the same code with a second palette. (Research 2026-12-30: build the palette switch so the true-black variant below can reuse it.)
- Sign the installer through SignPath Foundation's free open source program once the project has the downloads and history it asks for, so SmartScreen stops warning on first run. (Research 2026-12-30: SignPath's terms ask modified upstream code like the engine to come from a visible fork of the upstream source and a CI build, so plan one hand-started release workflow. Sign the engine DLL and the uninstaller too, since Inno Setup 7 leaves Uninstall unsigned when you sign Setup yourself. Fallback is Azure Artifact Signing, which takes individuals in the US or Canada on a paid Azure subscription.)

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs and look the way Windows draws them.
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

Added 2026-12-30 after a pass over VLC's issue tracker, the VideoLAN forum, competing skins and Microsoft's Windows docs.

### P0

- [ ] P0: Rebuild the engine on FreeType 2.15.0
  Why: the engine links FreeType 2.14.1. FreeType 2.14.3 (2026-03-22) says "All users should update", and 2.15.0 (2026-10-12) fixes more, including CVE-2026-95512. Any skin's fonts go through this code.
  Evidence: FreeType docs/CHANGES; `tools/build_engine.py:42`; VLC's 3.0.x NEWS already moves its own build to FreeType 2.15.0; VideoLAN SB-VLC-3024 shows crafted skins are an attack path.
  Touches: `tools/build_engine.py` (URL and SHA-256 in `SOURCES`), `NOTICE`, `engine/README.md`.
  Acceptance: `tools/build_engine.py` fetches freetype-2.15.0.tar.xz against a pinned SHA-256, `check_dll()` passes, VLC logs `nocturne debug:` lines with the 125% skin, its text renders as before in a `tools/capture.py` shot, and NOTICE names 2.15.0.
  Complexity: S

### P1

- [ ] P1: Credit FreeType under its GPLv2 option
  Why: NOTICE and engine/README.md say FreeType is used under the FreeType License, which isn't compatible with GPL version 2, and the engine is GPL-2.0-or-later.
  Evidence: freetype.org/license.html ("compatible with the GNU Public License (GPL) version 3, but not with the GPL version 2"); `NOTICE:26`; `engine/README.md:45`; `collect_licenses()` ships only `FreeType-FTL.txt` (`tools/build_engine.py:247`).
  Touches: `NOTICE`, `engine/README.md`, `tools/build_engine.py` (`collect_licenses`).
  Acceptance: both files say the engine uses FreeType under the GPL version 2, and the installed licenses folder carries FreeType's `LICENSE.TXT` (its dual-license statement) beside the FTL text.
  Complexity: S

- [ ] P1: Fall back to system fonts for scripts Inter doesn't cover
  Why: Inter has no Chinese, Japanese, Korean, Arabic, Hebrew, Thai or Devanagari glyphs, and skins2 draws a missing glyph as glyph 0, so titles in those scripts show as boxes in the playlist and title bar.
  Evidence: fontTools check of `nocturne/fonts/Inter-Regular.ttf` (no U+4E2D, U+3042, U+AC00, U+0627, U+05D0, U+0E01, U+0915); skins2 `src/ft2_font.cpp` calls `FT_Get_Char_Index` on one face with no fallback.
  Touches: `engine/nocturne-engine.patch` (`src/ft2_font.cpp`, `src/ft2_font.hpp`).
  Acceptance: when the skin's face has no glyph, the engine draws it from Segoe UI, Microsoft YaHei UI, Yu Gothic UI, Malgun Gothic, Leelawadee UI or Nirmala UI in `%WINDIR%\Fonts` at the same pixel size. A capture of a playlist holding files named in those seven scripts shows readable titles, and Latin rows are pixel-identical to before.
  Complexity: M

- [ ] P1: Open the real Effects and Filters dialog from Tools
  Why: Tools > "Effects, Sync and More..." opens VLC's whole right-click menu instead of the Effects window. VLC's Qt side can show that dialog, but stock skins2 never registers a command for it.
  Evidence: `nocturne/theme.py:809` maps it to `dialogs.popup()`; skins2 `parser/interpreter.cpp` has no `dialogs.extended()`; Qt `dialogs_provider.cpp:177-180` handles `INTF_DIALOG_BOOKMARKS` and `INTF_DIALOG_EXTENDED`; stock skins2 drops menu items with unknown actions (`parser/builder.cpp:361-364`).
  Touches: `engine/nocturne-engine.patch` (`parser/interpreter.cpp`, `commands/cmd_dialogs.hpp`, `src/dialogs.cpp`), `nocturne/theme.py` (`popups()`).
  Acceptance: the engine accepts `dialogs.extended()` and `dialogs.bookmarks()`; Tools lists "Effects and Filters" and "Bookmarks", and each opens its VLC window. Without the engine the skin still loads and those two items are simply absent.
  Complexity: S

- [ ] P1: Make the wheel over the seek bar move a fixed 10 seconds
  Why: skins2 moves the seek slider 5% of the file per wheel notch, which is a minute on a 20-minute file and six minutes on a two-hour film. Users of skins report exactly that.
  Evidence: VideoLAN forum t=167420 (2026-02-23, "time jumps are much larger, one minute or more"); skins2 `utils/var_percent.hpp:39` (`m_step( .05f )`) and `controls/ctrl_slider.cpp:448`.
  Touches: `engine/nocturne-engine.patch` (`vars/time.hpp`, `vars/time.cpp`: `StreamTime::getStep()` returns 10 s over the length, 5% when the length is unknown).
  Acceptance: one wheel notch over the seek bar moves playback 10 s (plus or minus 1 s) on both a 3-minute and a 2-hour file, shown by the elapsed time before and after in a capture. The same thread says the arrow keys also jump further under skins: check Left and Right against VLC's standard window and fix the engine side if they differ.
  Complexity: S

- [ ] P1: Respect Windows high contrast
  Why: the engine forces dark menus whatever the Windows contrast theme, and Microsoft asks high contrast apps to drop images behind text. foobar2000 turns its dark mode off in high contrast.
  Evidence: Microsoft Learn high-contrast guidance; foobar2000 changelog ("Forcefully suppressed dark mode if High Contrast is active."); `engine/nocturne-engine.patch` has no `SPI_GETHIGHCONTRAST` check.
  Touches: `engine/nocturne-engine.patch` (`win32/win32_popup.cpp`, `win32/win32_factory.cpp` on `WM_SYSCOLORCHANGE`), `README.md` (one line pointing high contrast users to Native style).
  Acceptance: with a Windows contrast theme on, the skin's menus draw in system colors and the engine sets no dark menu border. When it's turned off, the dark menus come back without restarting VLC.
  Complexity: S

- [ ] P1: Move the installer to Inno Setup 7.1.1
  Why: Inno Setup 6.7.0 added RedirectionGuard, on by default, which blocks junction and symlink redirection attacks against Setup and Uninstall. Nocturne's 6.6 build doesn't have it, and Inno 7 is now the recommended download. In a per-user setup like this one, a VLC started from the last page still inherits the mitigation (Inno plans to change that in a later 7.x), so that launch needs a check.
  Evidence: jrsoftware.org is7-whatsnew and is6-whatsnew (6.7.4 notes, 2026-10-28), isdl.php; `installer/Nocturne.iss` is built with 6.6.
  Touches: `installer/Nocturne.iss`, `tools/release.py` (`find_iscc` looks in an "Inno Setup 7" folder), the build line in `README.md`.
  Acceptance: `tools/release.py` builds Setup with ISCC 7.1.1, the dark wizard still renders, and an install, upgrade and uninstall round trip leaves `vlcrc` and `vlc-qt-interface.ini` identical apart from the managed keys. "Start VLC" opens VLC and it plays a file from a normal folder.
  Complexity: S

### P2

- [ ] P2: Fail a silent uninstall while VLC is open
  Why: an interactive uninstall waits for VLC to close, but `/VERYSILENT` goes ahead, and VLC then rewrites `vlcrc` on exit pointing at the skin that was just removed.
  Evidence: `installer/Nocturne.iss:644-647` (`Result := UninstallSilent or ...`).
  Touches: `installer/Nocturne.iss` (`InitializeUninstall`).
  Acceptance: `unins000.exe /VERYSILENT /SUPPRESSMSGBOXES` with vlc.exe running exits non-zero and leaves the skin, engine and `vlcrc` untouched. With VLC closed it uninstalls as before.
  Complexity: S

- [ ] P2: Write a plugins.dat for the engine folder
  Why: libvlccore scans every folder in `VLC_PLUGIN_PATH`, so every 64-bit libVLC 3 program (VLC, python-vlc scripts, apps built on libVLC) loads the engine DLL at startup just to read its description when no cache exists.
  Evidence: `src/modules/bank.c` and `src/libvlc-module.c` (plugins cache) on VLC's 3.0.x branch; python-vlc keeps an existing `VLC_PLUGIN_PATH`; OBS's VLC source loads the installed `libvlc.dll`.
  Touches: `installer/Nocturne.iss` (run the found VLC's `vlc-cache-gen.exe` on `{app}\plugins` after copying the DLL), `README.md` (say which programs see the variable).
  Acceptance: after install, `plugins.dat` sits beside `libnocturne_plugin.dll`, a verbose VLC log no longer says it can't read that folder's `plugins.dat`, and VLC still loads the engine. A reinstall regenerates the cache.
  Complexity: S

- [ ] P2: Rescue windows whose title bar is off screen
  Why: the engine's off-screen check accepts a window that overlaps any monitor by one pixel, so a window saved with its title bar above the screen (after a resolution change) can't be dragged back.
  Evidence: `engine/nocturne-engine.patch` line 275 (`MonitorFromRect(..., MONITOR_DEFAULTTONULL)` on the whole window).
  Touches: `engine/nocturne-engine.patch` (`Win32Factory::isOnScreen`, `Theme::applyConfig`).
  Acceptance: a `nocturne-config` with the main window at y=-500 reopens at the work area's top-left plus 40; a window hanging half off the right edge with its title bar visible keeps its place.
  Complexity: S

- [ ] P2: Size the dark menus for the monitor they open on
  Why: the dark popup menus cache one font from the system DPI and scale by the screen DC, so on a second monitor at a different scale they come out too big or too small next to VLC's Qt menus.
  Evidence: `engine/nocturne-engine.patch` lines 377-392 (`menuFont()`, `scaled()`); Microsoft Learn `GetDpiForWindow` and the high-DPI guide.
  Touches: `engine/nocturne-engine.patch` (`win32/win32_popup.cpp`: `SystemParametersInfoForDpi(SPI_GETNONCLIENTMETRICS, ...)` with the owner window's DPI, one cached font per DPI).
  Acceptance: on a 100% plus 150% two-monitor setup, the Media menu's text matches the height of VLC's Playback menu on both monitors.
  Complexity: S

- [ ] P2: Playback speed readout with slower, faster and normal-speed buttons
  Why: VLC's standard window has speed control, and dark-skin users name it as the thing every skin is missing. skins2 already offers `vlc.faster()`, `vlc.slower()` and the `$R` speed text, but no way back to normal speed.
  Evidence: VideoLAN forum t=151391 ("Playback speed was exactly what I found missing in a bunch of dark themes"); VLC issue #2412 (no normal-speed action); MPC-HC 2.8.7 speed steps; skins2 `parser/interpreter.cpp` and `utils/var_text.cpp`.
  Touches: `nocturne/theme.py` (`controls()`), `engine/nocturne-engine.patch` (a `vlc.normalSpeed()` action that sets the playlist's `rate` to 1).
  Acceptance: the control row shows the current rate (for example "1.50x") with slower and faster buttons, and the reset button returns to 1.00x. Without the engine the reset button is inert and the rest works.
  Complexity: M

- [ ] P2: Chapter buttons for discs and chaptered files
  Why: VLC's standard window shows chapter navigation when the media has chapters. skins2 has the actions and a matching state, and Nocturne uses neither.
  Evidence: skins2 `dvd.previousChapter()`, `dvd.nextChapter()`, `dvd.rootMenu()` (`parser/interpreter.cpp`); `dvd.isActive` is true for any input with chapters (`src/vlcproc.cpp:525`); ModernX and uosc chapter navigation.
  Touches: `nocturne/theme.py` (`controls()`, two Lucide icons), `nocturne/icons/`.
  Acceptance: with a chaptered MKV or a DVD, previous and next chapter buttons appear in the control row and jump chapters; with a plain file they're hidden.
  Complexity: S

- [ ] P2: Taskbar thumbnail buttons and playback progress
  Why: VLC's standard window puts previous, play/pause and next buttons in its taskbar thumbnail, and skins have none. VLC's tracker also asks for playback progress on the taskbar button.
  Evidence: VLC issue #12136 (taskbar commands for skins) and #30596 (2026-12-10, taskbar progress); VLC 3.0.x `modules/gui/qt/main_interface_win32.cpp` (the thumb button code to port); Microsoft Learn `ITaskbarList3::ThumbBarAddButtons` and the taskbar extensions page (wait for "TaskbarButtonCreated").
  Touches: `engine/nocturne-engine.patch` (`win32/win32_factory.cpp`: the hidden parent window owns the taskbar button; a new `win32/win32_taskbar.cpp`).
  Acceptance: hovering VLC's taskbar button shows three working buttons whose play/pause icon follows the state, and the button's progress fills as a track plays and shows paused when paused. Checked on a real desktop, since the hidden-desktop captures have no taskbar.
  Complexity: M

- [ ] P2: Snap Layouts and Win+Arrow for the skin's window
  Why: the skin draws its own maximize button, so Windows 11's Snap Layouts flyout never appears and Win+Arrow snapping misbehaves with skins.
  Evidence: VLC issue #20646 (snap with skins); Microsoft Learn "Support snap layouts for desktop apps" (`HTMAXBUTTON` from `WM_NCHITTEST`); EpicGames/raddebugger PR #1057 (turning non-client clicks back into client presses); melak47/BorderlessWindow (`WS_THICKFRAME` is needed for Aero Snap).
  Touches: `engine/nocturne-engine.patch` (`win32/win32_window.cpp`, `win32/win32_factory.cpp`: hit-test the control whose action is `main.maximize()`; add `WS_MAXIMIZEBOX` and `WS_THICKFRAME` with `WM_NCCALCSIZE` returning 0; send snap results through the existing work-area maximize).
  Acceptance: hovering the maximize button on Windows 11 shows the Snap Layouts flyout and picking a zone places the window. Win+Left and Win+Right snap, Win+Up maximizes to the work area, and dragging a maximized window still restores it under the pointer.
  Complexity: L

- [ ] P2: Check VLC's own keyboard accelerators under the engine
  Why: users of skins say shortcuts like Ctrl+P stop working. skins2 hands keys to VLC's Qt side, which only matches accelerators found on its popup menu, so some may fail. Recommend: fix whatever fails, because these are VLC's existing accelerators and the skin's promise is VLC's standard behavior, so nothing new gets added.
  Evidence: VideoLAN forum t=167746 (2026-09-06) and t=151391 ("standard shortcuts or keys do not work"); skins2 `src/top_window.cpp:198-210` and Qt `dialogs_provider.cpp:853-881` (`sendKey`).
  Touches: `tools/capture.py` (a step for Ctrl key chords), `engine/nocturne-engine.patch` (`src/top_window.cpp`) if a fix is needed.
  Acceptance: a hidden-desktop run shows Ctrl+O opening Open File, Ctrl+P opening Preferences and Ctrl+E opening Effects and Filters with the engine loaded, or each failing one is fixed and then passes.
  Complexity: M

- [ ] P2: Pin and back up the engine toolchain
  Why: MSYS2 has started dropping MINGW64 packages, and the engine needs an msvcrt toolchain to match VLC's libvlccore, so a future `pacman -Syu` can leave the engine unbuildable.
  Evidence: msys2.org news (2026-10-24: "we've recently begun dropping MINGW64 builds from leaf packages"); `tools/build_engine.py` (`msys_root`, `check_dll`).
  Touches: `tools/build_engine.py` (write `pacman -Q` versions of gcc, binutils, the CRT, fribidi, cmake and ninja into the build log and source archive), `engine/README.md` (exact versions and a tested fallback toolchain).
  Acceptance: the engine source archive lists the toolchain versions it was built with, and engine/README.md names one fallback (for example llvm-mingw's msvcrt build) that has produced a DLL passing `check_dll()`.
  Complexity: M

- [ ] P2: Bump Pillow to 13.1.0
  Why: Pillow 13.0.0 is hit by GHSA-rr9w-vmjp-9cg9 (ImageMath divide crash). Nocturne never calls ImageMath and Pillow is only used at build time, but the pin keeps two Dependabot alerts open.
  Evidence: Pillow's repo advisory GHSA-rr9w-vmjp-9cg9 (patched in 13.1.0); Pillow RELEASING.md (releases on January 2).
  Touches: `requirements.txt`.
  Acceptance: `pip install -r requirements-dev.txt` gets Pillow 13.1.0, the tests pass, all five scales build, and both alerts close.
  Complexity: S

### P3

- [ ] P3: Skin options the engine stores, starting with a remaining-time toggle
  Why: VLC's standard window and mpv's ModernX switch the total time to time remaining on a click, but a skins2 Text control can't take a click and skins only see VLC's own states.
  Evidence: skins2 `share/skins2/skin.dtd` (Text has no action) and `utils/var_text.cpp` (`$L` is time remaining); ModernX README.
  Touches: `engine/nocturne-engine.patch` (named boolean variables with toggle actions, saved in `vlcrc`), `nocturne/theme.py` (the time labels).
  Acceptance: clicking the total time shows the time remaining with a minus sign and the choice survives a restart. Without the engine the total time shows as now.
  Complexity: M

- [ ] P3: Advanced controls for snapshot, record and frame step
  Why: VLC's View > Advanced Controls has these, recent skins (Hind) ship snapshot and record buttons, and skins2 already has the actions.
  Evidence: skins2 `vlc.snapshot()`, `vlc.toggleRecord()`, `vlc.nextFrame()`, `vlc.canRecord`, `vlc.isRecording` (`parser/interpreter.cpp`, `src/vlcproc.cpp`); Reddit post for the Hind skin ("quick snapshot/record buttons").
  Touches: `nocturne/theme.py` (`controls()`, View menu entry), the engine option from the item above.
  Acceptance: View > Advanced Controls shows and hides the three buttons. Snapshot writes an image to VLC's snapshot folder, and the record button lights while recording.
  Complexity: M (after the engine options item)

- [ ] P3: True-black (AMOLED) palette variant
  Why: OLED owners ask for pure black instead of dark gray, and other recent skins ship it.
  Evidence: VLC-OLED-Gold (Reddit, 2026-12-27); material3-vlc's AMOLED palette; `nocturne/palette.py`.
  Touches: `nocturne/palette.py`, the palette switch from the Light variant item, `installer/Nocturne.iss` (a choice on the size page).
  Acceptance: a build option produces `.vlt` files with #000000 surfaces at all five scales, and Setup offers it.
  Complexity: S (after the light variant)

- [ ] P3: Raise the empty seek and volume track to 3:1 contrast
  Why: the unfilled part of the seek bar, volume wedge and EQ tracks is 1.60:1 against the control row, under the 3:1 WCAG asks of UI components. #64646A reaches 3.07:1.
  Evidence: WCAG 2.2 SC 1.4.11 Non-text Contrast; `nocturne/palette.py` (`TRACK = "#3A3A40"` on `CONTROLS_BG = "#16161A"`).
  Touches: `nocturne/palette.py`, `docs/screenshots/`.
  Acceptance: `TRACK` measures at least 3:1 on `CONTROLS_BG`, and refreshed screenshots still read as the approved concept.
  Complexity: S

- [ ] P3: Pick the skin build that matches each monitor's scale
  Why: each install is drawn for one scale, so on a laptop plus external monitor at different scales the window looks too big or too small on one of them. VLC's tracker and forum report skins ignoring display scale.
  Evidence: VLC issue #24894; VideoLAN forum t=167394 and t=164363; Microsoft's high-DPI guide ("reload (or re-rasterize) any bitmap assets for the new DPI") and `WM_GETDPISCALEDSIZE`; Rainmeter `Library/Skin.cpp`.
  Touches: `installer/Nocturne.iss` (install all five builds under `{app}\skins`), `engine/nocturne-engine.patch` (on `WM_DPICHANGED`, load the matching build through skins2's change-skin path and answer `WM_GETDPISCALEDSIZE`).
  Acceptance: dragging VLC from a 100% monitor to a 150% one reloads the 150% build within a second, keeps playback and the window's place, and single-monitor setups behave as today.
  Complexity: L

- [ ] P3: Continue playback with the skin
  Why: VLC's standard window offers to resume where you left off, and with skins it doesn't.
  Evidence: VLC issue #22356 ("Continue playback doesn't work when using skin").
  Touches: `engine/nocturne-engine.patch` (read the saved positions and honor `qt-continue`).
  Acceptance: first confirm whether saved positions still update while the skin is in use. If they do, with "Continue playback" set to Always, reopening a half-watched file starts where it stopped.
  Complexity: L

- [ ] P3: Match the engine's maximize code to upstream's
  Why: VLC's master branch merged a work-area maximize for skins2 on 2026-12-02. Using the same function names makes any 3.0.x backport or VLC 4 port a small diff, and the engine's fix could be offered for 3.0.x. Recommend: rename now, and offer the backport after the engine has run in releases for a while.
  Evidence: VLC merge request 10536 and commit 17aa8336 (`getWorkArea(const GenericWindow&)`); VLC issue #30199.
  Touches: `engine/nocturne-engine.patch` (`src/os_factory.hpp`, `win32/win32_factory.*`, `src/window_manager.cpp`).
  Acceptance: the patch uses upstream's function names and behaves the same in the maximize, restore and drag-restore checks.
  Complexity: S

- [ ] P3: Rebase the engine on VLC 3.0.25 when it's tagged
  Why: keep the engine on VLC's current 3.0 code. The unreleased 3.0.25 section of NEWS only updates bundled libraries, and no skins2 commits are pending.
  Evidence: VLC 3.0.x NEWS; skins2 commit history on the 3.0.x branch (newest 2026-09-17).
  Touches: `tools/build_engine.py` (`VLC_VERSION` and SHA-256), `engine/README.md`, `NOTICE`.
  Acceptance: the patch applies cleanly to 3.0.25, the DLL loads in VLC 3.0.25, and the source archive carries the new tarball.
  Complexity: S

- [ ] P3: Try the skin in a VLC 4 nightly
  Why: VLC 4 keeps skins2, and the installer already leaves the engine out for it, but nobody has checked how the skin looks there.
  Evidence: skins2 commits on VLC's master branch (2026); jbkempf.com post for 3.0.24 (VLC 4.0 still in progress); `installer/Nocturne.iss` (`DetectEngine`).
  Touches: `README.md` (Install section).
  Acceptance: README says whether the skin works in VLC 4 nightlies, from a hidden-desktop capture of a current nightly.
  Complexity: S

- [ ] P3: Troubleshooting notes and a media-controls pointer in the README
  Why: there's no help for the common snags: the engine not loading in a program started before setup, a changed display scale, and the Open dialog's look. People who want the Windows media overlay also have a working plugin to try.
  Evidence: `installer/Nocturne.iss` (`ChangesEnvironment=yes`; programs keep their old environment until restarted); FlatLaf issue #1063 (the file dialog follows the Windows app mode); spmn/vlc-win10smtc v5.0.0 (GPL-3, needs the Visual C++ runtime).
  Touches: `README.md`, the file-dialog line under "Limits of VLC skins" in this file.
  Acceptance: README has a Troubleshooting section covering how to see the engine's lines in Tools > Messages, restarting programs opened before setup, rerunning Setup after a scale change, and a link to vlc-win10smtc. The limits line says whether the file dialogs follow the Windows app mode, checked on a capture.
  Complexity: S

- [ ] P3: List the skin where VLC users look
  Why: VideoLAN's skins page sends new skins to VLC Addons, and awesome-vlc is the most watched VLC list. Recommend: upload the five `.vlt` files to VLC Addons now, since the skin works without the engine, and wait on awesome-vlc until signing lands so new users don't meet SmartScreen first.
  Evidence: videolan.org/vlc/skins.html ("Please use VLC Addons website to upload and share them"); mfkl/awesome-vlc README.
  Touches: `README.md` (link to the Addons page once it exists).
  Acceptance: the skin has a VLC Addons page linked from the README, and an awesome-vlc entry is proposed after the installer is signed.
  Complexity: S
