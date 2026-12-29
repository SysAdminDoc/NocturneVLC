# Changelog

## Unreleased

- Dark skin for VLC 3 that keeps VLC's standard window: title bar, full menu bar, docked playlist with sidebar and art box, seek bar with elapsed and total time, the control row and the volume wedge.
- Video fills the window when it starts, and the playlist button brings the list back with the video moved into the art box.
- Now-playing view with large cover art, title and time.
- Ten-band equalizer window with preamp and an on/off switch.
- Floating controls in fullscreen.
- Loop all, loop one and shuffle buttons that light up when active.
- Resize from the right edge, the bottom edge or the corner grip.
- Separate builds for 100%, 125%, 150%, 175% and 200% display scaling, each drawn at its own size.
- `python -m nocturne install` builds for the current display scale, installs the skin and switches VLC to it, keeping a backup of VLC's settings. It stops with a message if VLC is open, since VLC would undo the switch when it exits.
- Uses the Inter typeface (SIL Open Font License) and Lucide icons (ISC).
