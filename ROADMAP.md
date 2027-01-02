# Roadmap

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- The Open File, Open Folder and Change Skin dialogs are Windows' own file dialogs. They follow the Windows app mode, not the skin (dark with the app mode on Dark, seen on a capture 2026-12-30).
- VLC's dark mode colors its menus and dialogs, and the engine's dark menus copy them: highlights take the Windows accent color, not the skin's orange.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows each title and, with the engine, its length. Album, artist and the other columns belong to VLC's standard interface.
- Help on the menu bar opens VLC's full menu, which holds the Help submenu, and so does Subtitle without the engine. VLC 3 gives skins no way to open the Help menu, or the Help and About windows, on their own.
- Titles in Arabic, Hindi, Thai and similar scripts show their letters but not every joined or stacked form, because VLC's skin engine doesn't shape text.
- Without the engine (32-bit VLC), Media has no Open Capture Device or Open Recent Media and Tools has no Effects and Filters or Bookmarks, because VLC's own skin engine drops actions it doesn't know. View has no Advanced Controls, the speed readout doesn't reset the speed, the total time doesn't switch to the time left and there's no Continue playback offer, for the same reason. The seek bar has no chapter marks and doesn't show the time under the pointer, and the menus and tooltips stay English.
- With the engine, the menu bar, the sidebar and the button names stay English, because they're drawn into the skin's bitmaps. So do the menu items and tooltips VLC has no translation for: Change Skin, Full VLC Menu, Show Playlist and Hide Playlist, Minimal View, Full View, Show Equalizer and Hide Equalizer, turning the equalizer on and off, Show Time Left and Show Total Time, Stop Recording, Unmute, the A-B loop steps and the Close, Maximize and Restore Down buttons. Translated tooltips in scripts that need shaping look like the titles do.
- Without the engine, tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- In the minimal view a playing video only shows in fullscreen. VLC's skin engine puts a video with no video area in the layout into its fullscreen window, and a skin can't grow the window when a video starts.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- Without the engine, the playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.

## Research-Driven Additions

- [ ] P3: An engine build for ARM64 VLC
  Why: VideoLAN ships VLC 3.0.24 for Windows on ARM (`winarm64/` beside `win64/` and `win32/`). Setup checks the exe's machine type and leaves the engine out for anything but x64, so ARM64 laptops get the skin on VLC's own engine, without the maximize, menu and tooltip fixes.
  Evidence: download.videolan.org/pub/videolan/vlc/3.0.24/ (a `winarm64/` folder dated 22-Sep-2026); `installer/Nocturne.iss` `DetectEngine` (`Machine <> $8664` leaves it out); the llvm-mingw 20261215 msvcrt build the engine already builds with has an `aarch64-w64-mingw32` target (msvcrt is the C runtime VLC 3 uses).
  Touches: `tools/build_engine.py` (an aarch64 target through llvm-mingw, with libvlccore's import library and FreeType built for it, and `check_dll` reading the AA64 machine type), `installer/Nocturne.iss` (ship both DLLs and pick by `ExeMachine`: `$AA64` gets the ARM64 one), `tools/release.py`, `engine/README.md`, README's Troubleshooting line on which VLC builds get the engine.
  Acceptance: the ARM64 DLL's PE header reads AA64 and the import check passes. On Windows 11 ARM64 with VLC 3.0.24 ARM64, Setup installs it, Tools > Messages shows the `Nocturne engine` line and maximize stops at the taskbar. An x64 VLC still gets the x64 DLL.
  Complexity: M
