# Roadmap

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs. They follow the Windows app mode, not the skin (dark with the app mode on Dark, seen on a capture 2026-12-30).
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Help on the menu bar opens VLC's full menu, which holds the Help submenu, and so does Subtitle without the engine. VLC 3 gives skins no way to open the Help menu, or the Help and About windows, on their own.
- Titles in Arabic, Hindi, Thai and similar scripts show their letters but not every joined or stacked form, because VLC's skin engine doesn't shape text.
- Without the engine (32-bit VLC), Media has no Open Capture Device or Open Recent Media and Tools has no Effects and Filters or Bookmarks, because VLC's own skin engine drops actions it doesn't know. View has no Advanced Controls, the speed readout doesn't reset the speed, the total time doesn't switch to the time left and there's no Continue playback offer, for the same reason. The seek bar has no chapter marks and doesn't show the time under the pointer.
- Tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- In the minimal view a playing video only shows in fullscreen. VLC's skin engine puts a video with no video area in the layout into its fullscreen window, and a skin can't grow the window when a video starts.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

- [ ] P1: Start VLC from Setup without RedirectionGuard
  Why: Setup is built with Inno Setup 6.7.4, which turns RedirectionGuard on by default. A per-user Setup passes it on to the VLC its last page starts, and that VLC can't open files through junctions or links a normal user made (OneDrive Personal Vault among them) until it's restarted. The guard protects installers that run elevated, and this one never does.
  Evidence: Inno Setup 6.7.4 notes (2026-10-28, with `PrivilegesRequired` at lowest "the RedirectionGuard mitigation is still inherited"); Inno's RedirectionGuard help topic (default yes, the OneDrive Personal Vault case); MSRC's RedirectionGuard post (processes that "don't run with elevated permissions" gain nothing); `installer/Nocturne.iss:42` and the `[Run]` entry at :115, with no `RedirectionGuard` line; `dist/NocturneVLC-0.0.5-Setup.exe` holds "Inno Setup Setup Data (6.7.0)"; `tools/release.py:45` finds ISCC only in the "Inno Setup 6" folder, which holds 6.7.4 on the build PC.
  Touches: `installer/Nocturne.iss` (`RedirectionGuard=no` in `[Setup]`, with a comment on why), `tools/release.py` (print the ISCC version it found), README's "Inno Setup 6.6 or newer" build line.
  Acceptance: Setup's log says RedirectionGuard isn't enabled. With a folder of media reached through a junction made by a normal user (`mklink /J`), the VLC started by "Start VLC" on the last page plays a file through it, and `plugins.dat` is still written.
  Complexity: S

- [ ] P2: Only tar and zip skin files reach libarchive
  Why: VLC 3.0.24 ships libarchive 3.8.9 and opens a skin with every format and filter libarchive has. The fixes in 3.8.10 to 3.8.12 sit mostly in readers no skin uses (RAR, RAR5, 7-Zip, ISO 9660, CAB, LHA, WARC), and 13 of the 15 most downloaded skins on VLC's addons site and Pling are zip files, the other 2 gzip tars.
  Evidence: `modules/stream_extractor/archive.c` (`archive_read_support_format_all`, `archive_read_support_filter_all`); `contrib/src/libarchive/rules.mak` at the 3.0.24 tag (3.8.9) and on 3.0.x (3.8.11 since 2026-11-30); libarchive releases 3.8.10 to 3.8.12 and CVE-2026-14164, CVE-2026-4424 and CVE-2026-5121; VideoLAN's skins2 how-to (tar.gz or zip); `src/input/access.c:318` and `modules/stream_filter/inflate.c`, which hand a gzip'd .vlt over already inflated.
  Touches: `engine/nocturne-engine.patch` (`src/theme_loader.cpp`: in `unarchive`, peek 512 bytes after `vlc_stream_NewURL`; a tar header ("ustar" at byte 257) or a zip header ("PK" 03 04) goes on to `vlc_stream_directory_Attach`, anything else skips straight to the XML path and logs what it found), `engine/README.md`.
  Acceptance: VLC's `default.vlt`, eDark, every Nocturne build, a Winamp 2 `.wsz` and a handful of zip and gzip skins from VLC's addons site load with the engine as before, and a plain `theme.xml` still loads. A RAR, 7z or ISO file renamed `.vlt` is refused with a `nocturne` line in Tools > Messages, with no archive module lines after it.
  Complexity: S

- [ ] P2: The engine says which version it is
  Why: every Troubleshooting step starts from the `nocturne` lines in Tools > Messages, but none of them names the engine build, and the DLL has no version resource. A report can't tell 0.0.5 from 0.0.3, and portable or hand installs have no Setup entry to look at.
  Evidence: README.md Troubleshooting; the patch's log calls (`msg_Dbg`/`msg_Warn` for features only); `tools/build_engine.py:321` links with `g++ -shared` and no resource file.
  Touches: `tools/build_engine.py` (pass the version from `nocturne/__init__.py` as a define, compile a VERSIONINFO resource with the toolchain's `windres`, and add `windres` to the tools it checks for), `engine/nocturne-engine.patch` (`src/skin_main.cpp`: one `msg_Info` line at start with the engine and VLC versions, reusing the libvlccore version reader the plugin cache code has), README Troubleshooting.
  Acceptance: Tools > Messages shows "Nocturne engine 0.0.6 on VLC 3.0.24" (or whatever the versions are) as the first `nocturne` line, at the verbosity the README already asks for. The DLL's Properties > Details shows the Nocturne version and the GPL notice. Both the MSYS2 and the llvm-mingw builds have it, and the import check still passes.
  Complexity: S

- [ ] P2: Let the release build pick the engine's toolchain
  Why: MSYS2 began dropping MINGW64 builds of leaf packages on 2026-10-24. The engine builds with llvm-mingw too, but `tools/release.py` can't pass that choice on, so a release still depends on MINGW64 staying whole.
  Evidence: msys2.org news (2026-10-24, "we've recently begun dropping MINGW64 builds from leaf packages"); `tools/release.py:125` (`engine = build_engine.build()`, no command line); `tools/build_engine.py:458` (`def build(jobs: int = 2, toolchain: str | None = None)`); `engine/README.md`'s llvm-mingw section.
  Touches: `tools/release.py` (`--toolchain` and `--jobs`, passed to `build_engine.build`), README's build section, `engine/README.md`.
  Acceptance: `tools/release.py --toolchain <llvm-mingw msvcrt folder>` builds a Setup whose DLL is the llvm-mingw one, with clang named in the source archive's `TOOLCHAIN.txt`. A run with no arguments builds exactly as before.
  Complexity: S

- [ ] P2: Show only the playlist in the skin's playlist
  Why: on Windows every skin playlist ends with a "Media Library" row, because `vlc.exe` turns the media library on, and an empty one shows a "Playlist" row. skins2 lists every child of the playlist root, while VLC's standard playlist view starts at the playlist itself. It's the first thing people see in the default view, and the sidebar has no Media Library entry that would need it.
  Evidence: `modules/gui/skins2/vars/playtree.cpp:253-260` (`buildNode( m_pPlaylist->root.pp_children[i], *this )`); `modules/gui/qt/components/playlist/playlist.cpp:90` (`p_root = p_playlist->p_playing`); the Limits entry above; `nocturne/theme.py` `sidebar()`.
  Touches: `engine/nocturne-engine.patch` (`vars/playtree.cpp`: build the tree from `p_playing`'s children; `onAppend`, `onDelete` and `insertItems` treat `p_playing` as the tree's root), the Limits entry, README's "What you get".
  Acceptance: with the engine, an empty playlist shows no rows, and a full one shows only its items. Files added while VLC runs (drag and drop, Open File, a folder) appear in order, and deleting a row, double-click play and the playing highlight still work. Without the engine the rows show as they do now.
  Complexity: M

- [ ] P2: The skin's menus and tooltips in VLC's language
  Why: Playback, Audio and Video open VLC's own translated menus, while Media, Tools, View, Subtitle and every tooltip stay English. VLC's catalogs already translate nearly all of them when the skin uses VLC's own wording: 70 of the 104 catalogs in VLC 3.0.24 for Windows translate at least 80% of the labels (checked 2027-01-01 against the installed `locale\*\LC_MESSAGES\vlc.mo`).
  Evidence: `nocturne/theme.py` (`MENUS` sends three menus to Qt's popups; `popups()` holds the rest); VLC 3.0.24 `modules/gui/qt/menus.cpp` msgids ("Open &File...", "Open &Recent Media", "Always on &top"); `src/libvlccore.sym` exports `vlc_gettext`, and `src/modules/textdomain.c` says "In-tree plugins share their gettext domain with LibVLC"; `modules/gui/skins2/parser/builder.cpp:368` passes labels through untranslated; the engine's menus already draw `&` as an access key (`DrawTextW` with `DT_HIDEPREFIX`).
  Touches: `nocturne/theme.py` (menu and tooltip text spelled as VLC's msgids, `&` included), `engine/nocturne-engine.patch` (`parser/builder.cpp`: run menu item labels and control tooltips through `vlc_gettext`), `tests/test_build.py` (every label is a msgid in VLC 3.0.24's `po/vlc.pot`, or on a short list of skin-only words), the Limits list (menu bar, sidebar and button names are drawn into the bitmaps and stay English).
  Acceptance: with VLC's language set to German in Preferences > Interface and VLC restarted, the Media, Tools, View and Subtitle menus and the control tooltips show German, with working access keys. English reads as it does now. Without the engine the menus show in English with an underlined access key, as Windows draws `&`.
  Complexity: M

- [ ] P3: Tooltips in the skin's font
  Why: skins2 looks up the Theme's `tooltipfont` before it has loaded any of the skin's fonts, so a skin font is never found and tooltips use VLC's FreeSans.
  Evidence: `modules/gui/skins2/parser/builder.cpp` (`build()` runs `ADD_OBJECTS( Theme )` before `ADD_OBJECTS( Font )`; `addTheme` calls `getFont( rData.m_tooltipfont )`; `getFont` falls back to `fonts/FreeSans.ttf`); the Limits entry above.
  Touches: `engine/nocturne-engine.patch` (`parser/builder.cpp`: make the tooltip once fonts are loaded, from a font id that VLC's own engine never looks up, because stock skins2 creates no tooltip at all when `tooltipfont` names a font it can't find yet), `nocturne/theme.py`, the Limits entry.
  Acceptance: with the engine, tooltips draw in Inter at the skin's size at every scale. Without the engine they still show, in VLC's default font, and neither logs "invalid tooltip font".
  Complexity: S

- [ ] P3: An engine-only choice in Setup for people on other skins
  Why: authors of new skins list skins2 bugs the engine already fixes. Violet-Dusk and MaliAmp (2026-12) list fullscreen controls lost after a skin change and tooltips opening on the main monitor, and WMP12-VLC-Skin #6 shows Japanese titles as boxes. Today the engine only comes with Nocturne set as the skin.
  Evidence: github.com/ZiRRuSH/violet-dusk and github.com/ZiRRuSH/MaliAmp READMEs; 4rft5/WMP12-VLC-Skin issue #6; CHANGELOG v0.0.4 (fullscreen controls after Change Skin, glyph fallback) and v0.0.5 (tooltips on the pointer's monitor); `installer/Nocturne.iss` has no engine-only path.
  Touches: `installer/Nocturne.iss` (a Colors page choice to keep the current skin that installs the engine, `VLC_PLUGIN_PATH` and `plugins.dat` but leaves `intf`, `skins2-last` and the dark palette alone, with uninstall removing only what it added), README Install, `engine/README.md`.
  Acceptance: on a VLC set to eDark, an engine-only install keeps eDark, Tools > Messages shows `nocturne` lines and maximize stops at the taskbar. Uninstall leaves eDark set and clears `VLC_PLUGIN_PATH`. Violet-Dusk and MaliAmp load under the engine.
  Complexity: M

- [ ] P3: Show each playlist item's length
  Why: VLC's standard playlist shows title, duration and album by default, and the skin playlist shows titles only.
  Evidence: `modules/gui/qt/components/playlist/sorting.h:52` (`COLUMN_DEFAULT (COLUMN_TITLE|COLUMN_DURATION|COLUMN_ALBUM)`); `modules/gui/skins2/controls/ctrl_tree.cpp` draws one text per row; the Limits entry above.
  Touches: `engine/nocturne-engine.patch` (`vars/playtree.cpp` keeps each item's duration; `controls/ctrl_tree.cpp` draws it right-aligned in the row's font and color and shortens the title first), the Limits entry.
  Acceptance: with the engine, a row with a known length shows it at the right as m:ss or h:mm:ss, a stream without one shows nothing, a long title ends before the time, and the playing row keeps its accent color. Without the engine rows look as they do now.
  Complexity: M

- [ ] P3: Rounded corners on Windows 11
  Why: Windows 11 rounds app windows, but VLC's skin windows stay square, because skins2 gives every skin window a window region and Microsoft says those can never be rounded. A frameless window can ask for rounding once the region is gone, the way MPC-BE rounds its menus.
  Evidence: Microsoft Learn "Apply rounded corners in desktop apps for Windows 11" (frameless windows "can be rounded" with `DWMWCP_ROUND`, window regions can't); `modules/gui/skins2/src/top_window.cpp:410` and `win32/win32_graphics.cpp:321` (`SetWindowRgn` on every refresh); MPC-BE `controls/MenuEx.cpp` (`DWMWCP_ROUNDSMALL`).
  Touches: `engine/nocturne-engine.patch` (`win32/win32_graphics.cpp`: clear the region when the mask covers the whole window; `win32/win32_window.cpp`: `DWMWA_WINDOW_CORNER_PREFERENCE` set to round on the main and EQ windows and to square while maximized or fullscreen, loaded through `GetProcAddress` like the menu border).
  Acceptance: on Windows 11 the main and EQ windows have rounded corners, and maximized and fullscreen windows stay square. A skin with transparent areas keeps its shape, and Windows 10 looks the same as now. The check needs the real desktop, since the hidden desktop's captures don't show the rounding.
  Complexity: M
