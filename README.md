<p align="center">
  <img src="assets/icons/icon-128.png" width="96" alt="Nocturne logo">
</p>

<h1 align="center">Nocturne</h1>

<p align="center">A dark skin for VLC media player 3 that keeps VLC's own layout.</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-0.0.4-FF8800" alt="Version 0.0.4">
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
- Slower and faster buttons around the playback speed. Clicking the speed puts it back to normal (that part needs the engine).
- Click the total time to see the time left instead, and VLC remembers which one you picked (with the engine).
- View > Advanced Controls adds record, snapshot and next-frame buttons to the control row (with the engine).
- VLC's Continue playback setting (Tools > Preferences > Interface) works with the skin. On Ask, the default, a "Continue where you left off" button shows at the right of the menu bar for six seconds when a file opens that you stopped partway through. On Always it picks up there right away (with the engine).
- Resizing from the right edge, the bottom edge or the corner grip.
- Dark drop-down and right-click menus, and dark VLC dialogs like Preferences and Media Information.
- Builds for 100%, 125%, 150%, 175% and 200% display scaling, each drawn at its own size, so text and icons stay sharp. Drag VLC to a monitor with another scale and it switches to that monitor's size on its own, in the same spot and without stopping what's playing (with the engine).
- Dark by default, plus a light version and a true-black one for OLED screens. Setup asks which you want.

| Now playing | Video with the playlist open |
|---|---|
| ![Now-playing view](docs/screenshots/now-playing.png) | ![Video in the art box next to the playlist](docs/screenshots/video-with-playlist.png) |
| **Equalizer** | **Fullscreen controls** |
| ![Equalizer window](docs/screenshots/equalizer.png) | ![Fullscreen control bar](docs/screenshots/fullscreen-controls.png) |

## Install

You need VLC 3.0 for Windows, and 3.0.24 or newer if you can, since older versions have skin file bugs that 3.0.24 fixed. Setup's last page tells you if yours is older. Download `NocturneVLC-0.0.4-Setup.exe` from the [latest release](https://github.com/SysAdminDoc/NocturneVLC/releases/latest), close VLC and run it. It doesn't need admin rights. Setup marks the skin size that fits your display (one size down if that one wouldn't fit the screen), so in most cases you just click Next, pick the colors and click Install. The next time VLC starts, it's in Nocturne.

The installer isn't code signed yet, so Windows SmartScreen may say it protected your PC. Click "More info" and then "Run anyway". The release also has a `SHA256SUMS.txt` if you'd like to check the download first.

Setup copies all five sizes in the colors you picked to `%APPDATA%\vlc\skins\Nocturne`, points VLC at the one for your display and saves your old VLC settings as `%APPDATA%\vlc\vlcrc.before-nocturne`. It works silently too: `/VERYSILENT` installs with no window, `/SIZE=150` picks a size, `/COLORS=light` (or `dark`, or `black` for true black) picks the colors, and `/VLCDIR=<folder>` points it at a portable VLC's settings folder.

Setup also adds the [Nocturne engine](engine/README.md), a copy of VLC's skin engine with its Windows window bugs fixed. With it, maximize stops at the taskbar instead of covering it, and dragging a maximized window restores it. VLC also reopens maximized at the size you had before. Tools gets VLC's Effects and Filters and Bookmarks windows. Titles in scripts the skin's font doesn't cover (Chinese, Japanese, Korean, Arabic, Hebrew, Thai and more) show up in Windows' own fonts instead of as boxes. The wheel over the seek bar jumps VLC's short jump, 10 seconds unless you change it, where VLC's stock engine moves 5% of the file. VLC's own files stay as they are. The engine loads from Nocturne's folder through the `VLC_PLUGIN_PATH` user environment variable, and if it ever can't load, VLC uses its own skin engine with the same skin. Other 64-bit programs built on VLC 3 (python-vlc scripts, players that use libVLC) see that variable too. The engine stays idle in them, since it only works inside VLC's skin interface, and Setup writes VLC's plugin cache for its folder so they don't have to open the DLL just to list it.

With the dark and true-black colors it turns on VLC's own dark mode as well (Fusion style with VLC's dark palette), so the menus VLC draws and its dialogs go dark. Light leaves dark mode off, and turns it back off if an earlier Nocturne install turned it on. The engine draws the skin's Media, Tools and View menus to match. Windows' own file dialogs follow the Windows app mode (Settings > Personalization > Colors), so they're dark only when that's set to Dark. With a Windows contrast theme on, the skin's menus switch to the theme's colors, but the window itself stays dark, so VLC's Native style (Tools > Preferences) is the better fit there.

VLC 4 isn't ready for the skin yet. Its test builds (checked December 31, 2026) draw Nocturne but play the video in a window of its own, so with VLC 4 Setup copies the skin and leaves VLC on its own interface.

To install by hand, take the skin file for your scaling (`Nocturne-100.vlt` up to `Nocturne-200.vlt`, see Settings > System > Display > Scale) from the same release. The light ones are named `Nocturne-Light-125.vlt` and so on, and the true-black ones `Nocturne-Black-125.vlt`. In VLC, open Tools > Preferences, pick "Use custom skin", browse to the file, save and restart VLC. A hand install gets the skin without the engine's fixes.

## Going back

Uninstall "Nocturne for VLC" in Settings > Apps. It removes the skin and the engine and puts back the skin and dark mode settings VLC had before, or VLC's own look if you weren't using a skin. If you'd rather keep Nocturne installed, open Tools > Preferences in VLC, choose "Native style", save and restart.

## Troubleshooting

If maximize still covers the taskbar or Tools has no Effects and Filters, the engine isn't loaded. Open Tools > Messages, set the verbosity to 2 and look for lines that start with `nocturne`. No such lines usually means VLC was started by a program that was already running when Setup finished (a file manager, a launcher, a terminal). Windows only hands the engine's `VLC_PLUGIN_PATH` setting to programs started after Setup, so restart that program, or sign out and back in. The engine is 64-bit only, so 32-bit VLC always runs the skin on VLC's own engine.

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
.venv\Scripts\python tools\release.py               # skins, engine, installer and SHA256SUMS.txt
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

Close VLC before you run `install`, since VLC saves its settings when it exits and would switch the skin back. `install` sets up the skin only, not the engine. `tools\release.py` needs [Inno Setup](https://jrsoftware.org/isinfo.php) 6.6 or newer for the installer, plus git and [MSYS2](https://www.msys2.org)'s gcc, CMake and Ninja for the engine ([engine/README.md](engine/README.md) lists the packages, and how to build it with llvm-mingw instead).

All of the artwork is drawn by code in `nocturne/`, with Pillow for shapes and resvg for icons. fontTools makes the two adjusted copies of Inter. `tools/capture.py` runs VLC (or the installer) on a hidden desktop and screenshots it, which is where the pictures above came from. `tools/icons.py` rebuilds the icon set from `design/logo/emblem.png`. The installer script is `installer/Nocturne.iss`, and the concept art the design was matched against lives in `design/concepts`.

## Credits

- [Inter](https://github.com/rsms/inter) by Rasmus Andersson, under the SIL Open Font License 1.1. The adjusted copies are renamed Nocturne Row and Nocturne Time, as the license asks.
- [Lucide](https://lucide.dev) icons, under the ISC license.
- The engine is VLC's skins2 module by the VideoLAN team, under the GNU GPL 2 or later, linked with [FreeType](https://freetype.org) and [GNU FriBidi](https://github.com/fribidi/fribidi).

Nocturne isn't affiliated with VideoLAN. VLC and the VLC cone are trademarks of VideoLAN. The code is MIT licensed, except the engine, which is GPL like the VLC code it comes from. The fonts and icons keep their own licenses (see [NOTICE](NOTICE)).
