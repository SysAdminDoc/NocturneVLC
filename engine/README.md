# Nocturne engine

VLC 3 draws skins with its skins2 engine, and on Windows that engine has a few window bugs. The worst one: maximize covers the whole monitor, taskbar included, so Windows treats VLC as a fullscreen app. The Nocturne engine is skins2 from VLC 3.0.24 with those bugs fixed, built as its own VLC plugin, `libnocturne_plugin.dll`.

The installer copies it to `%LOCALAPPDATA%\Programs\NocturneVLC\plugins` and adds that folder to the `VLC_PLUGIN_PATH` user environment variable, which VLC reads at startup. VLC's own files aren't touched, no admin rights are needed, and uninstalling takes both back out.

## What it fixes

- Maximize fills the monitor's work area, so the taskbar stays visible.
- Dragging a maximized window by its title bar restores it under the pointer, like any other Windows window.
- Switching a maximized window to a layout of another size (Nocturne's minimal view) restores it first. skins2 kept it flagged as maximized, so moving it and switching back brought the other layouts back at the maximized size, off the screen.
- A maximized window is saved with its normal size and opens maximized next time. skins2 saved the maximized size as the window size, so VLC came back unmaximized and still covering the taskbar.
- A window saved on a monitor that's since been unplugged opens on the main screen. One whose title bar ended up above or beside the screen comes back where you can grab it.
- On a first run, and whenever a saved window would no longer fit (a bigger skin, a smaller screen), the window shrinks as far as its layout allows and moves inside the work area.
- With VLC's dark mode on (Preferences > Interface > Enable Dark Mode, which the installer turns on), the skin's own popup menus are drawn dark in VLC's dark palette, matching the menus VLC draws. skins2 always left them light. On Windows 11 the engine also asks Windows to draw the menu border dark. The menus size themselves for the monitor they open on, keep highlighted text readable on a light accent color, and go back to standard menus under a Windows contrast theme.
- Text the skin's font can't show (Chinese, Japanese, Korean, Arabic, Hebrew, Thai, Hindi and more) is drawn with Windows' own fonts instead of empty boxes.
- The mouse wheel over the seek bar jumps by VLC's short jump setting (10 seconds unless changed) and follows its reversed wheel option. skins2 moved 5% of the file per notch.
- Three more actions for skins: `dialogs.extended()` opens Effects and Filters, `dialogs.bookmarks()` opens Bookmarks and `vlc.normalSpeed()` puts playback back at normal speed.
- `vlc.abLoop()` steps through VLC's A-B loop. The first call marks A, the second marks B and starts looping, and the third clears it. `engine.abA` and `engine.abLoop` say where it stands, and a new file starts with no loop.
- A slider on the stream time shows the time under the pointer as its tooltip. At each chapter start of the current title, the engine draws the skin's `seek_tick` bitmap centered on the slider's curve, so a skin without that bitmap gets no marks.
- `dialogs.capture()` opens Open Media on its Capture Device tab. `engine.popup(<id>)` opens one of the skin's PopupMenus, so a skin can give the engine its own copy of a menu while VLC's own skin engine, which drops that action, keeps the stock one under it. In a PopupMenu, an item with `vlc.recentMedia()` becomes Open Recent Media, a submenu of the last ten files VLC played that follows the privacy settings in Preferences.
- `dialogs.subtitle()` picks subtitle files and adds them to what's playing, like Qt's Add Subtitle File. In a PopupMenu, an item with `vlc.subtitleTracks()` turns subtitles off, and each time the menu opens the engine lists the subtitle tracks of what's playing right after it, with the current one marked. Both items are grayed while nothing plays.
- A title FriBidi fails to reorder is drawn as it is. skins2 drew whatever was in FriBidi's output buffer.
- Skin options that stay set across restarts. `option.<name>` works in a control's `visible` or `state` like any of VLC's own names, `option.toggle(<name>)` flips it, and the engine keeps the names that are on in the private `nocturne-options` setting. `engine.isLoaded` is always true. VLC's own skin engine resolves none of these names. It shows every control whose `visible` uses one and leaves out a Checkbox whose `state` does, so a skin can give it a fallback by drawing an opaque control over it later in the layout, visible on `not engine.isLoaded`. Nocturne uses `option.remaining` for the time left.
- Continue playback. VLC's Qt module still saves where each recent file stopped while a skin is in use, but its prompt belongs to the standard window. The engine reads those saved times, keeps them up to date for the session with the same rules, and follows the Continue playback setting: Always jumps there, Ask sets `engine.canResume` for six seconds and the `vlc.resume()` action jumps.
- Moving the main window to a monitor with another scale loads the build of the skin made for that scale, once the drag ends. The engine looks next to the current skin file for one named the same with the new scale's percentage (`Nocturne-125.vlt` next to `Nocturne-100.vlt`), keeps the window's place and scales its size to match. A skin without such files stays as it is, so any skin whose main window has the id `main` can opt in by naming its builds that way. The engine picks the nearest of the scales Windows offers up to 300%: 100, 125, 150, 175, 200, 225, 250 and 300. When the window's smallest size wouldn't fit that monitor's work area at that scale, it takes the next size down, as Setup does.
- A skin change keeps every window where it is. skins2 put the windows back where they were when VLC last closed, because the new skin reads their places from vlcrc and only an exit saved them there.
- The fullscreen controls keep working after a skin change, and they move over the video on whichever monitor it's playing on. skins2 unhooked them until VLC restarted.
- Quitting VLC unhooks the right-click menu before VLC's dialogs close, as VLC's master branch does (commit da7f89c). A menu request while VLC was closing could reach dialogs that were already gone.
- Skin files whose DOCTYPE could pull local files into the skin are refused. The engine accepts only VLC's own skin DTD. It also refuses an internal subset that declares entities, and any file in an encoding that could spell its DOCTYPE differently (UTF-16, UTF-7 or EBCDIC). Files a skin pulls in with `<Include>` get the same check, and a refused one refuses the skin. skins2 reads skins with their DTD on, and VideoLAN's fix only lands in VLC 4. A refused skin is logged in Tools > Messages and handled like any broken skin.
- The engine logs its version and VLC's when it starts ("Nocturne engine 0.0.6 on VLC 3.0.24") and again a moment after the skin's Messages command opens Tools > Messages, since that window only shows what's logged while it's open. Messages opened any other way misses that second line. The DLL has a version resource too, so its Properties > Details show the Nocturne version and the GPL notice either way.
- A skin file has to be a zip, a tar or plain XML before libarchive sees it. VLC opens skins with every format and filter libarchive has, and most of the fixes in libarchive's recent releases sit in readers no skin needs (RAR, 7-Zip, ISO 9660, CAB, LHA). The engine reads the file's first bytes and refuses anything else, along with a zip that holds an ISO 9660 volume at 32 KB or a uuencoded block in its first 128 KB, which libarchive would hand to another reader. A gzipped tar arrives already inflated, so it counts as a tar. A refused file is logged in Tools > Messages and handled like any broken skin.
- Tooltips can use the skin's own fonts. skins2 looked up the Theme's `tooltipfont` before it had loaded any of the skin's fonts, so a skin that named one got no tooltips at all ("invalid tooltip font"). The engine makes the tooltip once the fonts exist, and a Font with the id `engine.tooltipfont` wins, so a skin can pick its tooltip font for the engine while VLC's own skin engine keeps its default. Nocturne uses it for Inter.
- A skin can ask the engine for features through an `<IniFile id="engine">` file, whose `[skin]` section turns them on. VLC's own skin engine just keeps its keys as constants. With `translate=yes`, PopupMenu item labels and control tooltips go through VLC's translations, so a label spelled like one of VLC's (`Open &File...`) comes out in the language set in Preferences > Interface. Typing an item's underlined letter in one of the engine's menus picks it, as in Windows' own menus. Other skins' labels stay as they're written.
- A skin picked as a plain `theme.xml` loads without the "no XML found" error skins2 logged for it first.
- `playlist=only` in the engine.ini `[skin]` section makes the skin's Playtree list just the playlist's items, as VLC's standard playlist does. skins2 lists every top-level entry VLC keeps, so on Windows each skin playlist ended with a "Media Library" row and an empty one showed a "Playlist" row. Other skins keep those rows. The tree also copes with having no rows at all, and it forgets deleted rows when the playlist is rebuilt.
- `durations=yes` puts each playlist row's length at its right edge (m:ss, or h:mm:ss from an hour up) in the row's font and color, and shortens the title to make room. A length VLC learns once it has read the file shows up without reopening the playlist.
- Winamp 2 skins whose files are named in capitals (`MAIN.BMP`, as most are) load. skins2 matched file names with their case on Windows, so it found no skin in them. Each image that isn't a PNG also gets its own VLC image loader: a shared one hands the decoder's palette to its reused converter, so closing it freed an 8-bit BMP's palette twice and VLC crashed with heap corruption as soon as a Winamp 2 skin loaded (stock skins2 does it too, with a skin whose file names are lowercase).
- `dialogs.fileSimple()` (Open File) asks for files in a Windows file dialog, adds them in name order and plays the first, like Open File in VLC's standard interface. VLC 3's Qt module answers a skin's simple open with its whole Open Media window, the same one Open Multiple Files opens.

Any skins2 skin works with it, not just Nocturne. Setup's "Just the engine" choice installs it without the skin and leaves VLC's skin and dark mode alone. Picked over a full Nocturne install, it puts back the interface, skin and dark mode VLC had before.

## How it fits in

The engine answers to the same names as skins2 (`skins2` and `skins`) with a priority one higher, so it takes over whenever VLC asks for the skins interface. That includes after you save VLC's Preferences, which always writes `intf=skins2,any`. It reads skins2's own settings for the skin file, system tray, taskbar, transparency, playlist and video, so those keep working from Preferences. Window positions are the one thing it keeps separately (`nocturne-config` in vlcrc), because they carry the extra maximized field.

If the plugin can't load, VLC falls back to its own skins2 and the skin still works, just without these fixes. A 32-bit VLC or VLC 4 can't load it, so the installer leaves it out for them. ARM64 VLC gets its own build.

Other 64-bit programs built on VLC 3 (python-vlc scripts, players that use libVLC) see `VLC_PLUGIN_PATH` too. The engine stays idle in them, since it only works inside VLC's skin interface, and Setup writes VLC's plugin cache for its folder so they don't have to open the DLL just to list it. After a VLC update the engine rewrites that cache in the background the first time VLC starts with the skin. When VLC's own folder is writable (a portable VLC, say), VLC's cache tool refreshes VLC's own plugin cache in the same run, with what VLC would write there itself.

VLC 4's test builds (checked December 31, 2026) draw Nocturne but play the video in a window of their own, which is why Setup leaves VLC 4 on its own interface.

## Dark mode

With the dark and true-black colors, Setup turns on VLC's own dark mode as well (Fusion style with VLC's dark palette), so the menus VLC draws and its dialogs go dark. Light leaves dark mode off, and turns it back off if an earlier Nocturne install turned it on. The engine draws the skin's own menus to match.

Windows' own file dialogs follow the Windows app mode (Settings > Personalization > Colors), so they're dark only when that's set to Dark. With a Windows contrast theme on, the skin's menus switch to the theme's colors, but the window itself stays dark, so VLC's Native style (Tools > Preferences) is the better fit there.

## Files

- `nocturne-engine.patch` holds the changes, against `modules/gui/skins2` in VLC 3.0.24's source tarball.
- `config.h` is the build configuration for compiling skins2 outside VLC's tree for 64-bit VLC 3.0 (x64 or ARM64, mingw-w64, 64-bit file offsets). The C runtime comes from the toolchain, msvcrt for x64 and the UCRT for ARM64.
- `COPYING` is the GNU GPL version 2.

## Building

You'll need Python 3.13 or 3.14 and Git on `PATH`. For x64, use a 64-bit mingw-w64 toolchain built for msvcrt, the C runtime VideoLAN's x64 VLC 3 uses. A UCRT build would put two C runtimes in one process. Their ARM64 VLC is built against the UCRT instead, so its engine needs a UCRT toolchain (see ARM64 below).

### Default build with MSYS2

Install the MINGW64 packages in [MSYS2](https://www.msys2.org). If you already have CMake and Ninja on `PATH`, you can skip those two packages.

```
pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake mingw-w64-x86_64-ninja
```

The script looks in `C:\msys64` unless you set `MSYS2_ROOT`. From the repo root, run

```
py -3.14 tools/build_engine.py
```

Output goes to `build/engine/out`. `tools/release.py` runs this build and puts the DLL in the installer.

### Building without MSYS2

Put CMake and Ninja on `PATH`. Unpack `llvm-mingw-<date>-msvcrt-x86_64.zip` from the [llvm-mingw releases](https://github.com/mstorsjo/llvm-mingw/releases) and point the script at that folder.

```
py -3.14 tools/build_engine.py --toolchain C:\tools\llvm-mingw-20261215-msvcrt-x86_64
```

This puts the output in `build/engine-<folder name>/out`, keeping the default build separate. `tools/release.py` takes the same `--toolchain` (and `--jobs`) and puts that DLL in the installer, with clang named in the source archive's `TOOLCHAIN.txt`. With llvm-mingw 20261215 (clang 23.1.8) and no MSYS2 on the PC, the DLL passed the import check and drew a Hebrew and Arabic title the same as the gcc build. The LLVM build links libc++, libunwind and compiler-rt where the gcc build links libstdc++ and libgcc. They're Apache 2.0 with the LLVM exception, which was written so they can be linked into GPL 2 programs like this one, and it doesn't ask for their license next to a program they're compiled into.

### ARM64

VideoLAN's ARM64 VLC 3.0.24 imports the UCRT (`api-ms-win-crt-*`) where the x64 one imports msvcrt, and the engine has to use the same C runtime as VLC, since it frees strings VLC allocates. So this build takes llvm-mingw's ucrt release (`llvm-mingw-<date>-ucrt-x86_64.zip`), with CMake and Ninja on `PATH`:

```
py -3.14 tools/build_engine.py --arch arm64 --toolchain C:\tools\llvm-mingw-20261215-ucrt-x86_64
```

Output goes to `build/engine-<folder name>-arm64/out`. FriBidi's table generators are built with the same toolchain's x86_64 compiler, since they run on the build PC. The script checks that the DLL is an ARM64 file and imports nothing VLC doesn't have. `tools/release.py --arm64-toolchain <folder>` builds it before the x64 engine, names both toolchains in the source archive's `TOOLCHAIN.txt` and puts both DLLs in the installer, which picks one by the machine type of the `vlc.exe` it finds.

### What the script builds

Every build caches the VLC 3.0.24, FreeType 2.15.0 and GNU FriBidi 1.0.18 tarballs in `build/engine/downloads` and checks their SHA-256 sums. The selected compiler builds FreeType and FriBidi from source. FriBidi's generators, which run on the build PC to turn the bundled Unicode data into lookup tables, come from its x86_64 compiler. You don't need Meson or a FriBidi package.

The script links both libraries into the patched skins2 DLL and checks its VLC entry point and imports. A version resource compiled with the toolchain's `windres` carries the version from `nocturne/__init__.py`. Only Windows system DLLs, the C runtime VLC uses (msvcrt, or the UCRT on ARM64) and libvlccore are allowed. The output includes FriBidi's license from its tarball and the mingw-w64 runtime and winpthreads licenses from the selected toolchain. The source archive's `TOOLCHAIN.txt` lists the C and C++ compilers, CMake and Ninja versions, plus any MSYS2 packages used.

## License

The engine is VideoLAN's skins2 code with changes, so it's under the GNU GPL version 2 or later, like VLC itself. FreeType offers two licenses, and the engine takes its GPL version 2 option, since the FreeType License doesn't mix with GPL 2. GNU FriBidi is under the LGPL 2.1. The rest of Nocturne stays MIT. Every release attaches `engine-source.tar.xz` with the complete source the DLL was built from: the patched VLC files, this folder, the build script and the FreeType and FriBidi tarballs.
