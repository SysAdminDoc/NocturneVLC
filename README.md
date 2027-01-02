<p align="center">
  <img src="assets/icons/icon-128.png" width="96" alt="Nocturne logo">
</p>

<h1 align="center">Nocturne</h1>

<p align="center">A dark skin for VLC media player 3 that keeps VLC's own layout.</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.0.6-FF8800" alt="Version 0.0.6">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
  <img src="https://img.shields.io/badge/platform-Windows-0078D6" alt="Windows">
  <img src="https://img.shields.io/badge/VLC-3.0-FF8800" alt="VLC 3.0">
</p>

![Nocturne in VLC, showing the playlist view](docs/screenshots/library.png)

VLC 3 starts out light on Windows. Recent versions have a basic dark mode for the native interface, and most dark skins swap the window for a compact player that doesn't look like VLC anymore. Nocturne keeps everything where VLC puts it. You still get the title bar, the full menu bar, the docked playlist with its sidebar and art box, the seek bar with both times, the usual row of controls and the volume wedge. The whole window is dark, and VLC orange is the one accent color.

## What you get

- The playlist view VLC opens with, cover art (or the cone) in the corner of the sidebar.
- When a video starts it fills the window, the way VLC does it. The playlist button brings the list back and moves the video into the art box.
- A now-playing view with big cover art, the title and the time.
- View > Minimal View shrinks the window to the seek bar and the controls, handy for music. A video keeps playing there but only shows in fullscreen, so the middle caption button (or a double click on the title bar) brings the full window back.
- The ten-band equalizer with preamp and an on/off switch.
- Floating controls in fullscreen.
- Loop all, loop one and shuffle, lit orange when they're on.
- Previous and next chapter buttons that show up for DVDs and files with chapters.
- With the engine, the seek bar marks where each chapter starts, and hovering it shows the time under the pointer.
- Slower and faster buttons around the playback speed. Clicking the speed puts it back to normal (that part needs the engine).
- Click the total time to see the time left instead, and VLC remembers which one you picked (with the engine).
- View > Advanced Controls adds record, snapshot, A-B loop and next-frame buttons to the control row (with the engine). Click A-B once to mark where the loop starts, again to mark its end, and a third time to clear it.
- VLC's Continue playback setting (Tools > Preferences > Interface) works with the skin. On Ask, the default, a "Continue where you left off" button shows at the right of the menu bar for six seconds when a file opens that you stopped partway through. On Always it picks up there right away (with the engine).
- Resizing from the right edge, the bottom edge or the corner grip.
- Dark drop-down and right-click menus, and dark VLC dialogs like Preferences and Media Information.
- Media has Open Recent Media and Open Capture Device, like VLC's standard Media menu (with the engine).
- Subtitle has Add Subtitle File and every subtitle track of what's playing, with the current one marked (with the engine). Without the engine it opens VLC's full menu.
- The playlist lists just what's in it, without the "Media Library" and "Playlist" rows VLC's skin engine adds (with the engine).
- Each playlist row shows the item's length at the right (with the engine).
- Most menu items and tooltips in VLC's language (Tools > Preferences > Interface > Language), from VLC's own translations, and typing an underlined letter in an open menu picks that item (with the engine). The menu bar and the button names are part of the artwork, so they stay English.
- Builds for every Windows display scale from 100% to 300%, each drawn at its own size, so text and icons stay sharp. Drag VLC to a monitor with another scale and it switches to that monitor's size on its own, in the same spot and without stopping what's playing (with the engine).
- Dark by default, plus a light version and a true-black one for OLED screens. Setup asks which you want.

| Now playing | Video with the playlist open |
|---|---|
| ![Now-playing view](docs/screenshots/now-playing.png) | ![Video in the art box next to the playlist](docs/screenshots/video-with-playlist.png) |
| **Equalizer** | **Fullscreen controls** |
| ![Equalizer window](docs/screenshots/equalizer.png) | ![Fullscreen control bar](docs/screenshots/fullscreen-controls.png) |

## Install

You need VLC 3.0 for Windows, and 3.0.24 or newer if you can, since older versions have skin file bugs that 3.0.24 fixed. Setup's last page tells you if yours is older. Download `NocturneVLC-0.0.6-Setup.exe` from the [latest release](https://github.com/SysAdminDoc/NocturneVLC/releases/latest), close VLC and run it. It doesn't need admin rights. Setup marks the skin size that fits your display (one size down if that one wouldn't fit the screen), so in most cases you just click Next, pick the colors and click Install. The next time VLC starts, it's in Nocturne.

The installer isn't code signed yet, so Windows SmartScreen may say it protected your PC. Click "More info" and then "Run anyway". The release also has a `SHA256SUMS.txt` if you'd like to check the download first.

Setup copies every size in the colors you picked to `%APPDATA%\vlc\skins\Nocturne`, points VLC at the one for your display and saves your old VLC settings as `%APPDATA%\vlc\vlcrc.before-nocturne`. It works silently too: `/VERYSILENT` installs with no window, `/SIZE=150` picks a size, `/COLORS=light` (or `dark`, or `black` for true black) picks the colors, and `/VLCDIR=<folder>` points it at a portable VLC's settings folder.

Setup also adds the Nocturne engine, VLC's skin engine with its Windows bugs fixed (maximize stops at the taskbar, for one) plus the extras this page marks "with the engine". With the dark and true-black colors it turns on VLC's own dark mode too. The [engine notes](engine/README.md) explain both.

If you like another skin and only want the engine's fixes for it, pick "Just the engine" on Setup's first page, or pass `/MODE=engine`. VLC keeps its skin and dark mode. Running Setup again lets you switch either way, and going from the full install to just the engine gives VLC back the interface, skin and dark mode it had before Nocturne. If the VLC Setup finds can't load the engine (the 32-bit build or VLC 4), `/MODE=engine` stops without changing anything.

VLC 4 can't run the skin yet, so with VLC 4 Setup copies the skin and leaves VLC on its own interface.

To install by hand, take the skin file for your scaling (`Nocturne-100.vlt` up to `Nocturne-300.vlt`, see Settings > System > Display > Scale) from the same release. The light ones are named `Nocturne-Light-125.vlt` and so on, and the true-black ones `Nocturne-Black-125.vlt`. In VLC, open Tools > Preferences, pick "Use custom skin", browse to the file, save and restart VLC. A hand install gets the skin without the engine's fixes.

## Going back

Uninstall "Nocturne for VLC" in Settings > Apps. It removes the skin and the engine and puts back the skin and dark mode settings VLC had before, or VLC's own look if you weren't using a skin. If you'd rather keep Nocturne installed, open Tools > Preferences in VLC, choose "Native style", save and restart.

## Troubleshooting

If maximize still covers the taskbar or Tools has no Effects and Filters, the engine isn't loaded. Open Tools > Messages, set the verbosity to 2 and look for lines that start with `nocturne`. One of them names the engine's version and VLC's, which helps in a bug report. It shows up a moment after a skin's own Messages command opens the window, as Nocturne's Tools menu does. If your skin opens Messages some other way and the line is missing, right-click `libnocturne_plugin.dll` in `%LOCALAPPDATA%\Programs\NocturneVLC\plugins` and open Properties > Details for the version. No such lines usually means VLC was started by a program that was already running when Setup finished (a file manager, a launcher, a terminal). Windows only hands the engine's `VLC_PLUGIN_PATH` setting to programs started after Setup, so restart that program, or sign out and back in. Setup carries an x64 and an ARM64 build of the engine and installs the one that matches the VLC it finds, so install VLC before you run Setup. Of VLC 3's Windows builds, only the 32-bit one runs the skin on VLC's own engine. The ARM64 build hasn't been tried on an ARM64 PC yet, so a report from one is welcome.

VLC 4 reads the skin settings VLC 3 left behind, so after an update to VLC 4 it opens in Nocturne with the video in a separate window (or, in some of its test builds, doesn't open at all). Run Setup again or uninstall Nocturne in Settings > Apps, and either one puts VLC's own interface back.

Each skin file is drawn for one display scale. The engine picks the size for the monitor you drag VLC to. If the skin looks the wrong size after you change Settings > System > Display > Scale, run Setup again and it marks the size for the new scale.

Looking for VLC's extensions (Lua add-ons, subtitle generators among them)? With a skin, VLC lists them only at the bottom of Tools > Full VLC Menu > Interface.

Nocturne doesn't add the Windows media overlay that the volume and media keys bring up. The separate [vlc-win10smtc](https://github.com/spmn/vlc-win10smtc) plugin adds it to VLC 3. It's under the GPL 3 and needs the Microsoft Visual C++ runtime.

## Building from source

You need Python 3.11 or newer.

```
git clone https://github.com/SysAdminDoc/NocturneVLC
cd NocturneVLC
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m nocturne install            # build every size, install them and switch VLC to this display's
.venv\Scripts\python -m nocturne build              # every scale and color, into dist\
.venv\Scripts\python -m nocturne build --scale 1.5 --variant light  # just one
.venv\Scripts\python tools\build_engine.py          # the engine DLL, into build\engine\out
.venv\Scripts\python tools\release.py --no-arm64    # skins, engine, installer and SHA256SUMS.txt
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

Close VLC before you run `install`, since VLC saves its settings when it exits and would switch the skin back. `install` sets up the skin only, not the engine. `tools\release.py` needs [Inno Setup](https://jrsoftware.org/isinfo.php) 7 for the installer (6.7 or newer works too), plus git and [MSYS2](https://www.msys2.org)'s gcc, CMake and Ninja for the engine ([engine/README.md](engine/README.md) lists the packages). To build the engine with llvm-mingw instead, pass its folder as `tools\release.py --toolchain <folder>`. The ARM64 engine needs llvm-mingw's ucrt release, passed as `--arm64-toolchain <folder>` (or `--no-arm64` to leave it out).

All of the artwork is drawn by code in `nocturne/`, with Pillow for shapes and resvg for icons. fontTools makes the two adjusted copies of Inter. `tools/capture.py` runs VLC (or the installer) on a hidden desktop and screenshots it, which is where the pictures above came from. `tools/icons.py` rebuilds the icon set from `design/logo/emblem.png`. The installer script is `installer/Nocturne.iss`, and the concept art the design was matched against lives in `design/concepts`.

## Credits

- [Inter](https://github.com/rsms/inter) by Rasmus Andersson, under the SIL Open Font License 1.1. The adjusted copies are renamed Nocturne Row and Nocturne Time, as the license asks.
- [Lucide](https://lucide.dev) icons, under the ISC license.
- The engine is VLC's skins2 module by the VideoLAN team, under the GNU GPL 2 or later, linked with [FreeType](https://freetype.org) and [GNU FriBidi](https://github.com/fribidi/fribidi).

Nocturne isn't affiliated with VideoLAN. VLC and the VLC cone are trademarks of VideoLAN. The code is MIT licensed, except the engine, which is GPL like the VLC code it comes from. The fonts and icons keep their own licenses (see [NOTICE](NOTICE)).
