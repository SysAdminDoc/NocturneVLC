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
- Skin options that stay set across restarts. `option.<name>` works in a control's `visible` or `state` like any of VLC's own names, `option.toggle(<name>)` flips it, and the engine keeps the names that are on in the private `nocturne-options` setting. `engine.isLoaded` is always true. VLC's own skin engine resolves none of these names and shows every control that uses one, so a skin can give it a fallback by drawing an opaque control over it later in the layout, visible on `not engine.isLoaded`. Nocturne uses `option.remaining` for the time left.
- Continue playback. VLC's Qt module still saves where each recent file stopped while a skin is in use, but its prompt belongs to the standard window. The engine reads those saved times, keeps them up to date for the session with the same rules, and follows the Continue playback setting: Always jumps there, Ask sets `engine.canResume` for six seconds and the `vlc.resume()` action jumps.
- Moving the main window to a monitor with another scale loads the build of the skin made for that scale, once the drag ends. The engine looks next to the current skin file for one named the same with the new scale's percentage (`Nocturne-125.vlt` next to `Nocturne-100.vlt`), keeps the window's place and scales its size to match. A skin without such files stays as it is, so any skin can opt in by naming its builds that way.
- A skin change keeps every window where it is. skins2 put the windows back where they were when VLC last closed, because the new skin reads their places from vlcrc and only an exit saved them there.
- The fullscreen controls keep working after a skin change, and they move over the video on whichever monitor it's playing on. skins2 unhooked them until VLC restarted.

Any skins2 skin works with it, not just Nocturne.

## How it fits in

The engine answers to the same names as skins2 (`skins2` and `skins`) with a priority one higher, so it takes over whenever VLC asks for the skins interface. That includes after you save VLC's Preferences, which always writes `intf=skins2,any`. It reads skins2's own settings for the skin file, system tray, taskbar, transparency, playlist and video, so those keep working from Preferences. Window positions are the one thing it keeps separately (`nocturne-config` in vlcrc), because they carry the extra maximized field.

If the plugin can't load, VLC falls back to its own skins2 and the skin still works, just without these fixes. A 32-bit VLC or VLC 4 can't load it, so the installer leaves it out for them.

## Files

- `nocturne-engine.patch` holds the changes, against `modules/gui/skins2` in VLC 3.0.24's source tarball.
- `config.h` is the build configuration for compiling skins2 outside VLC's tree for 64-bit VLC 3.0 (mingw-w64, msvcrt, 64-bit file offsets).
- `COPYING` is the GNU GPL version 2.

## Building

```
py tools/build_engine.py
```

The script downloads the VLC 3.0.24, FreeType 2.15.0 and GNU FriBidi 1.0.18 source tarballs and checks them against pinned SHA-256 sums. Then it applies the patch, builds FreeType, and links everything into one DLL that imports only Windows' own DLLs, msvcrt and libvlccore. It needs git and [MSYS2](https://www.msys2.org) with these packages:

```
pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake mingw-w64-x86_64-ninja mingw-w64-x86_64-fribidi
```

Output goes to `build/engine/out`. `tools/release.py` runs this build and puts the DLL in the installer.

Every build prints the compiler it used and the MSYS2 package versions, and puts the same list in `TOOLCHAIN.txt` inside the source archive. On 2026-12-30 that was gcc 16.2.0 with:

```
mingw-w64-x86_64-binutils 2.47-5
mingw-w64-x86_64-cmake 4.5.2-1
mingw-w64-x86_64-crt 14.0.0.r777.g38da246f8-2
mingw-w64-x86_64-fribidi 1.0.18-1
mingw-w64-x86_64-gcc 16.2.0-8
mingw-w64-x86_64-headers 14.0.0.r777.g38da246f8-2
mingw-w64-x86_64-libwinpthread 14.0.0.r777.g38da246f8-2
mingw-w64-x86_64-ninja 1.13.2-1
mingw-w64-x86_64-winpthreads 14.0.0.r777.g38da246f8-2
```

### If MSYS2's mingw64 gcc goes away

MSYS2 has started dropping packages from its MINGW64 environment. VLC 3 for Windows is built against msvcrt, so the engine has to be too: a UCRT build would put two C runtimes in one process. [llvm-mingw](https://github.com/mstorsjo/llvm-mingw/releases)'s msvcrt build works in gcc's place. Unpack `llvm-mingw-<date>-msvcrt-x86_64.zip` and point the build at it:

```
py tools/build_engine.py --toolchain C:\tools\llvm-mingw-20261215-msvcrt-x86_64
```

cmake, ninja and FriBidi still come from MSYS2. That build goes to `build/engine-<folder name>/out`, so it never replaces the release build. With llvm-mingw 20261215 (clang 23.1.8) the DLL passed the build's import and entry point check, loaded in VLC 3.0.24 and drew the skin the same as the gcc build. It links LLVM's libc++, libunwind and compiler-rt where the gcc build links libstdc++ and libgcc. Those are Apache 2.0 with the LLVM exception, which was written so they can be linked into GPL 2 programs like this one.

## License

The engine is VideoLAN's skins2 code with changes, so it's under the GNU GPL version 2 or later, like VLC itself. FreeType offers two licenses, and the engine takes its GPL version 2 option, since the FreeType License doesn't mix with GPL 2. GNU FriBidi is under the LGPL 2.1. The rest of Nocturne stays MIT. Every release attaches `engine-source.tar.xz` with the complete source the DLL was built from: the patched VLC files, this folder, the build script and the FreeType and FriBidi tarballs.
