# Changelog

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
