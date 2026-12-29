# Changelog

## v0.0.3 - 2026-12-29

- Dark menus and dialogs. The installer turns on VLC's own dark mode, so the Playback, Audio, Video, Subtitle and Help menus, the right-click menu and VLC's dialogs (Preferences, Media Information and the rest) are dark. Uninstalling puts VLC's earlier setting back.
- The skin's Media, Tools and View menus are dark too when VLC's dark mode is on, drawn by the engine to match VLC's own dark menus.
- The README no longer says VLC 3 has no dark mode. Recent 3.0 releases have one for the native interface.
- `tools/capture.py` can press Escape, Enter, Tab and the arrow keys, which reach an open menu.

## v0.0.2 - 2026-12-29

- Maximize stops at the taskbar. VLC's skin engine used to cover the whole monitor, so Windows treated VLC as a fullscreen app and the taskbar disappeared.
- Dragging a maximized window by its title bar restores it and keeps it under the pointer.
- VLC reopens maximized if you closed it maximized, and restoring brings back the size you had before. It used to reopen unmaximized but still as big as the whole screen.
- A window saved on a monitor that's been unplugged since opens on the main screen.
- The installer adds the Nocturne engine, VLC 3.0.24's skin engine with those fixes, as a per-user plugin loaded through the `VLC_PLUGIN_PATH` environment variable. VLC's own files aren't changed. Uninstalling removes it, and it's left out for a 32-bit VLC or a VLC that isn't version 3.
- With the engine, VLC's Preferences work as before. The skin file, system tray, taskbar, transparency, playlist and video settings still apply, and saving Preferences doesn't switch the engine off.
- `tools/build_engine.py` builds the engine from VLC, FreeType and FriBidi source tarballs pinned by SHA-256, and `tools/release.py` puts it in the installer and attaches its complete source to the release.
- `tools/capture.py` can drag windows, print a window's position and size, and take coordinates measured from the right or bottom edge.

## v0.0.1 - 2026-12-28

- Dark skin for VLC 3 that keeps VLC's standard window: title bar, full menu bar, docked playlist with sidebar and art box, seek bar with elapsed and total time, the control row and the volume wedge.
- Video fills the window when it starts, and the playlist button brings the list back with the video moved into the art box.
- Now-playing view with large cover art, title and time.
- Ten-band equalizer window with preamp and an on/off switch.
- Floating controls in fullscreen.
- Loop all, loop one and shuffle buttons that light up when active.
- Resize from the right edge, the bottom edge or the corner grip.
- The mouse wheel changes the volume over the video, the artwork, the sidebar and the controls, like VLC's standard window.
- Separate builds for 100%, 125%, 150%, 175% and 200% display scaling, each drawn at its own size.
- Windows installer that adds the skin to VLC for the current user, with no admin rights needed. It marks the size that fits your display, switches VLC to Nocturne and saves a copy of VLC's old settings. If VLC is open, it asks you to close it first.
- Uninstalling from Settings > Apps removes the skin and puts back the skin setting VLC had before, or VLC's own look.
- Silent installs with `/VERYSILENT`, `/SIZE=` to pick a size and `/VLCDIR=` for a portable VLC's settings folder.
- `python -m nocturne install` builds for the current display scale, installs the skin and switches VLC to it, keeping a backup of VLC's settings. It works before VLC has ever been started, and it stops with a message if VLC is open, since VLC would undo the switch when it exits.
- Each skin file carries the Inter and Lucide license texts.
- `tools/release.py` builds the five skins, the installer and `SHA256SUMS.txt` into `dist`.
- `tools/capture.py` can screenshot an installer's wizard on the hidden desktop and click its buttons.
- Uses the Inter typeface (SIL Open Font License) and Lucide icons (ISC).
