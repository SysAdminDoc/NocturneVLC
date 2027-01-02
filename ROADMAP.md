# Roadmap

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs. They follow the Windows app mode, not the skin (dark with the app mode on Dark, seen on a capture 2026-12-30).
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Help on the menu bar opens VLC's full menu, which holds the Help submenu, and so does Subtitle without the engine. VLC 3 gives skins no way to open the Help menu, or the Help and About windows, on their own.
- Titles in Arabic, Hindi, Thai and similar scripts show their letters but not every joined or stacked form, because VLC's skin engine doesn't shape text.
- Without the engine (32-bit VLC), Media has no Open Capture Device or Open Recent Media and Tools has no Effects and Filters or Bookmarks, because VLC's own skin engine drops actions it doesn't know. View has no Advanced Controls, the speed readout doesn't reset the speed, the total time doesn't switch to the time left and there's no Continue playback offer, for the same reason. The seek bar has no chapter marks and doesn't show the time under the pointer, and the menus and tooltips stay English.
- With the engine, the menu bar, the sidebar and the button names stay English, because they're drawn into the skin's bitmaps. So do the menu items and tooltips VLC has no translation for: Change Skin, Full VLC Menu, Show Playlist and Hide Playlist, Minimal View, Full View, Show Equalizer and Hide Equalizer, turning the equalizer on and off, Show Time Left and Show Total Time, Stop Recording, Unmute, the A-B loop steps and the Close, Maximize and Restore Down buttons. Translated tooltips in scripts that need shaping look like the titles do.
- Without the engine, tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- In the minimal view a playing video only shows in fullscreen. VLC's skin engine puts a video with no video area in the layout into its fullscreen window, and a skin can't grow the window when a video starts.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

- [ ] P2: Show only the playlist in the skin's playlist
  Why: on Windows every skin playlist ends with a "Media Library" row, because `vlc.exe` turns the media library on, and an empty one shows a "Playlist" row. skins2 lists every child of the playlist root, while VLC's standard playlist view starts at the playlist itself. It's the first thing people see in the default view, and the sidebar has no Media Library entry that would need it.
  Evidence: `modules/gui/skins2/vars/playtree.cpp:253-260` (`buildNode( m_pPlaylist->root.pp_children[i], *this )`); `modules/gui/qt/components/playlist/playlist.cpp:90` (`p_root = p_playlist->p_playing`); the Limits entry above; `nocturne/theme.py` `sidebar()`.
  Touches: `engine/nocturne-engine.patch` (`vars/playtree.cpp`: for a skin that asks for it, the way Nocturne asks for `engine.popup`, build the tree from `p_playing`'s children; `onAppend`, `onDelete` and `insertItems` treat `p_playing` as the tree's root, and `onUpdateItem` skips Media Library items quietly instead of logging "cannot find node" for each one; `buildTree` also clears `m_allItems`, which `clear()` leaves full), `vars/var_tree.cpp` (`firstLeaf()` reads `begin()` with no empty check and `countLeafs()` counts an empty tree as one leaf, so a tree with no rows has to work there first), `controls/ctrl_tree.cpp` (deleting the last row calls `setSelected` on the iterator after it, which is `end()` once the tree can be empty), `nocturne/theme.py`, the Limits entry, README's "What you get".
  Acceptance: with the engine, an empty playlist shows no rows, and a full one shows only its items. Files added while VLC runs (drag and drop, Open File, a folder) appear in order, and deleting a row, double-click play and the playing highlight still work. Deleting the last row, clearing the playlist and scrolling or pressing keys in an empty one don't crash, in a build with `-D_GLIBCXX_DEBUG` too. eDark under the engine still shows its Media Library row, and without the engine the rows show as they do now.
  Complexity: L

- [ ] P3: Show each playlist item's length
  Why: VLC's standard playlist shows title, duration and album by default, and the skin playlist shows titles only.
  Evidence: `modules/gui/qt/components/playlist/sorting.h:52` (`COLUMN_DEFAULT (COLUMN_TITLE|COLUMN_DURATION|COLUMN_ALBUM)`); `modules/gui/skins2/controls/ctrl_tree.cpp` draws one text per row; the Limits entry above.
  Touches: `engine/nocturne-engine.patch` (`vars/playtree.cpp` keeps each item's duration and updates it in `onUpdateItem`, which today only compares titles, so a length VLC learns after it reads the file still shows; `controls/ctrl_tree.cpp` draws it right-aligned in the row's font and color and shortens the title first, for a skin that asks for it), `nocturne/theme.py`, the Limits entry.
  Acceptance: with the engine, a row with a known length shows it at the right as m:ss or h:mm:ss, a stream without one shows nothing, a long title ends before the time, and the playing row keeps its accent color. A folder of files VLC hasn't read yet gets its lengths as VLC reads them, without reopening the playlist. Other skins under the engine and every skin without it look as they do now.
  Complexity: M

- [ ] P3: An engine build for ARM64 VLC
  Why: VideoLAN ships VLC 3.0.24 for Windows on ARM (`winarm64/` beside `win64/` and `win32/`). Setup checks the exe's machine type and leaves the engine out for anything but x64, so ARM64 laptops get the skin on VLC's own engine, without the maximize, menu and tooltip fixes.
  Evidence: download.videolan.org/pub/videolan/vlc/3.0.24/ (a `winarm64/` folder dated 22-Sep-2026); `installer/Nocturne.iss` `DetectEngine` (`Machine <> $8664` leaves it out); the llvm-mingw 20261215 msvcrt build the engine already builds with has an `aarch64-w64-mingw32` target (msvcrt is the C runtime VLC 3 uses).
  Touches: `tools/build_engine.py` (an aarch64 target through llvm-mingw, with libvlccore's import library and FreeType built for it, and `check_dll` reading the AA64 machine type), `installer/Nocturne.iss` (ship both DLLs and pick by `ExeMachine`: `$AA64` gets the ARM64 one), `tools/release.py`, `engine/README.md`, README's Troubleshooting line on which VLC builds get the engine.
  Acceptance: the ARM64 DLL's PE header reads AA64 and the import check passes. On Windows 11 ARM64 with VLC 3.0.24 ARM64, Setup installs it, Tools > Messages shows the `Nocturne engine` line and maximize stops at the taskbar. An x64 VLC still gets the x64 DLL.
  Complexity: M
