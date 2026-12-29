<p align="center">
  <img src="assets/icons/icon-128.png" width="96" alt="Nocturne logo">
</p>

<h1 align="center">Nocturne</h1>

<p align="center">A dark skin for VLC media player 3 that keeps VLC's own layout.</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.0.1-FF8800" alt="Version 0.0.1">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
  <img src="https://img.shields.io/badge/platform-Windows-0078D6" alt="Windows">
  <img src="https://img.shields.io/badge/VLC-3.0-FF8800" alt="VLC 3.0">
</p>

![Nocturne in VLC, showing the playlist view](docs/screenshots/library.png)

VLC 3 on Windows has no dark mode. Its interface ignores the Windows dark setting, and most dark skins swap the window for a compact player that doesn't look like VLC anymore. Nocturne keeps everything where VLC puts it. You still get the title bar, the full menu bar, the docked playlist with its sidebar and art box, the seek bar with both times, the usual row of controls and the volume wedge. The whole window is dark, and VLC orange is the one accent color.

## What you get

- The playlist view VLC opens with, cover art (or the cone) in the corner of the sidebar.
- When a video starts it fills the window, the way VLC does it. The playlist button brings the list back and moves the video into the art box.
- A now-playing view with big cover art, the title and the time.
- The ten-band equalizer with preamp and an on/off switch.
- Floating controls in fullscreen.
- Loop all, loop one and shuffle, lit orange when they're on.
- Resizing from the right edge, the bottom edge or the corner grip.
- Builds for 100%, 125%, 150%, 175% and 200% display scaling, each drawn at its own size, so text and icons stay sharp.

| Now playing | Video with the playlist open |
|---|---|
| ![Now-playing view](docs/screenshots/now-playing.png) | ![Video in the art box next to the playlist](docs/screenshots/video-with-playlist.png) |
| **Equalizer** | **Fullscreen controls** |
| ![Equalizer window](docs/screenshots/equalizer.png) | ![Fullscreen control bar](docs/screenshots/fullscreen-controls.png) |

## Install

You need VLC 3.0 for Windows and Python 3.11 or newer.

```
git clone https://github.com/SysAdminDoc/NocturneVLC
cd NocturneVLC
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m nocturne install
```

Close VLC before you run `install`, since VLC saves its settings when it exits and would switch the skin back. The command builds the skin for your display scale, copies it to `%APPDATA%\vlc\skins\Nocturne.vlt` and points VLC at it. Start VLC and it's there.

To set it up by hand instead, run `.venv\Scripts\python -m nocturne build` and take the file from `dist` that matches your scaling (Settings > System > Display > Scale). In VLC, open Tools > Preferences, pick "Use custom skin", browse to the file, save and restart VLC.

## Going back

Open Tools > Preferences in VLC, choose "Native style", save and restart. The installer also keeps a copy of your old settings as `%APPDATA%\vlc\vlcrc.before-nocturne`.

## Building and testing

```
.venv\Scripts\python -m nocturne build              # every scale, into dist\
.venv\Scripts\python -m nocturne build --scale 1.5  # just one
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

All of the artwork is drawn by code in `nocturne/`, with Pillow for shapes and resvg for icons. fontTools makes the two adjusted copies of Inter. `tools/capture.py` runs VLC on a hidden desktop and screenshots it (that's where the pictures above came from), and `tools/icons.py` rebuilds the icon set from `design/logo/emblem.png`. The concept art the design was matched against lives in `design/concepts`.

## Credits

- [Inter](https://github.com/rsms/inter) by Rasmus Andersson, under the SIL Open Font License 1.1. The adjusted copies are renamed Nocturne Row and Nocturne Time, as the license asks.
- [Lucide](https://lucide.dev) icons, under the ISC license.

Nocturne isn't affiliated with VideoLAN. VLC and the VLC cone are trademarks of VideoLAN. The code is MIT licensed, and the fonts and icons keep their own licenses (see [NOTICE](NOTICE)).
