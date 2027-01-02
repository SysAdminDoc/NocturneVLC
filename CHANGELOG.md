# Changelog

## v0.0.6 - 2027-01-02

- The VLC that Setup starts from its last page can open files through junctions and links right away (OneDrive Personal Vault is one). Inno Setup 6.7 turns on a protection for installers, and Setup passed it on to that VLC, which then couldn't reach those files until you restarted it.
- Setup and uninstall stop with a message when they're started with Run as administrator. They'd have changed the administrator's VLC settings instead of yours. On an account with UAC turned off they run as before.
- `tools/release.py --toolchain <folder>` builds the release's engine with llvm-mingw (or another msvcrt mingw-w64 toolchain), and `--jobs` sets how many compilers it runs. MSYS2 has started dropping its MINGW64 packages, so a release doesn't have to depend on them.
- Building the installer needs Inno Setup 6.7 or newer. `tools/release.py` checks the version and prints it before it builds the engine or clears `dist`.
- With the engine, Tools > Messages names the engine and VLC versions in a line like "Nocturne engine 0.0.6 on VLC 3.0.24", a moment after the skin opens the window. The engine DLL's Properties > Details show the Nocturne version too, so a bug report can say which build it came from.
- With the engine, a skin file has to be a zip, a tar or plain XML before it reaches libarchive, the library VLC unpacks skins with. VLC's own check let RAR, 7-Zip, XAR, LHA, CPIO and CAB files through, and a zip with an ISO image or a uuencoded block inside went to readers no skin needs. Those are refused now, with a line in Tools > Messages.
- With the engine, tooltips use Inter at the skin's text size, like the rest of the skin. VLC's skin engine looks up a skin's tooltip font before it loads the skin's fonts, so they fell back to VLC's built-in one. Other skins that name their own tooltip font get tooltips under the engine too, where VLC's engine showed none.
- `tools/capture.py` takes `delete`, letters and digits in `key:` steps, sends the app's output to a file with `DESK_STDERR`, and says when the app had already exited and with what code.
- `tools/capture.py` leaves windows that sit off every monitor out of the composite image. A tooltip parked far below the screen made the composite run out of memory.
- Setup is built with Inno Setup 7 now. `tools/release.py` looks for Inno Setup 7 before 6 when the `ISCC` variable and `PATH` don't name one.
- Setup can install just the engine, for people who use another skin. Its first page asks, and "Just the engine" leaves VLC's skin and dark mode as they are. Switching a full install to engine-only puts back the interface, skin and dark mode VLC had before Nocturne, an upgrade keeps the choice, and `/MODE=engine` picks it from the command line. When the VLC it finds can't load the engine, a `/MODE=engine` or silent engine-only run stops with a message and changes nothing.
- With the engine, most of the skin's menu items and tooltips follow VLC's language (Tools > Preferences > Interface > Language). Media, Tools, View and Subtitle now use VLC's own wording where VLC has it, so its translations cover them, and typing an underlined letter in an open menu picks that item. The menu bar and the button names are drawn into the skin, so they stay English.
- The engine no longer logs a "no XML found" error before it loads a skin picked as a plain `theme.xml`.
- With the engine, the playlist shows only what's in it. The "Media Library" row at the end and the "Playlist" row in an empty playlist are gone, as in VLC's standard playlist.
- `tools/capture.py` takes `dclick:x,y` steps. Windows only turns real input into a double-click, so the step posts the second click as one.
- Each playlist row shows the item's length at the right under the engine, like VLC's standard playlist. Files VLC hasn't read yet get theirs once it reads them.
- With the engine, Winamp 2 skins (.wsz) load when their files are named in capitals, as most are. VLC's skin engine looked for `main.bmp` exactly and gave up on `MAIN.BMP`. Loading one no longer crashes VLC either, which VLC's own skin engine does as soon as it gets that far.
- Setup now carries an ARM64 build of the engine and installs it for VideoLAN's ARM64 VLC, which used to run the skin without the engine's fixes. It's built with llvm-mingw's UCRT toolchain, since ARM64 VLC uses the UCRT where the x64 build uses msvcrt. It hasn't been run on an ARM64 PC yet.
- With the engine, Open File asks for files in a Windows file dialog, adds them in name order and plays the first, like Open File in VLC's standard interface. VLC 3 answered a skin's Open File with its whole Open Media window, the same one Open Multiple Files opens.
- Running Setup again starts its size page on the size VLC uses now, and a silent upgrade keeps that size. Setup used to go back to the one that matches the display's scale.

## v0.0.5 - 2026-12-31

- With the engine, the skin's menus open after a skin change or a switch to another size. VLC's skin engine could tie them to a window of the old skin, and then clicking Media or Tools did nothing. It also never freed the old skin's menus.
- With the engine, tooltips stay on the monitor VLC is on. VLC's skin engine measured them against the main monitor, so on a monitor to its right every tooltip jumped back to the main monitor's edge.
- With the engine, Subtitle on the menu bar opens a menu of its own, like VLC's standard Subtitle menu. Add Subtitle File picks a subtitle file and shows it on what's playing right away, and below it are Disable and every subtitle track, with a dot on the one showing. With nothing playing, Add Subtitle File and Disable are grayed out. Without the engine, Subtitle still opens VLC's full menu.
- With the engine, a title that FriBidi fails to reorder is drawn as it is. VLC's skin engine drew whatever was in FriBidi's output buffer instead.
- With the engine, Media has Open Capture Device and Open Recent Media where VLC's standard Media menu has them. Open Recent Media lists the last ten files VLC played, newest first, follows the privacy settings in Preferences (its filter and turning the list off) and is grayed out while the list is empty. A filter the engine can't read hides the whole list, so it never shows a file you meant to hide. Tools has Effects and Filters and Bookmarks in their usual places now. Without the engine, Media and Tools hold only what VLC's own skin engine can run, so Tools no longer ends with a stray divider.
- With the engine, the seek bar shows a small gap where each chapter starts, and hovering it shows the time under the pointer, as VLC's standard seek bar does. The marks follow title and edition changes, MKV editions included, and a file without chapters gets none.
- Skin builds for 225%, 250% and 300% display scaling, in all three colors. Setup picks the one nearest your display's scale and drops to the next size down when the window wouldn't fit the screen. Its size page lists all eight sizes, and `/SIZE=` takes any of them but ignores a size there's no build for, like 275. With the engine, dragging VLC to a monitor at one of these scales switches to its build, as it does for the smaller ones.
- An A-B loop button in Advanced Controls, between snapshot and next frame like VLC's own row. The first click marks A, the second marks B and playback loops between them, and the third clears it. A lights up orange once it's marked and the whole button once it loops, and a new file starts with no loop. The window's smallest width is now 1016 pixels (at 100%) to fit it.
- Setup tells you when your VLC is older than 3.0.24, which fixed skin file bugs in VLC's own skin engine. The last page asks you to update and links videolan.org, for 32-bit VLC too, and a silent install writes it to the log.
- With VLC 4, Setup copies the skin but leaves VLC on its own interface, and the last page says why. VLC 4's test builds draw Nocturne but play video in a separate window. If VLC 3 had Nocturne set up in the same settings folder, Setup puts VLC's own interface back, so a VLC that updated to 4 opens normally again.
- The engine build compiles GNU FriBidi from its pinned 1.0.18 tarball with the chosen compiler, and finds CMake and Ninja on `PATH` too, so `--toolchain` with llvm-mingw builds the whole engine without MSYS2. The DLL now links the exact FriBidi source the release ships. FriBidi's license comes from that tarball, and the runtime licenses come from the toolchain in use. `TOOLCHAIN.txt` names the C and C++ compilers, CMake and Ninja.
- After a VLC update, the engine rewrites the plugin cache in its own folder the first time VLC starts with the skin. VLC throws out a cache made for another version, so until Setup ran again, every 64-bit program built on VLC 3 went back to opening the engine just to list it. The engine runs VLC's own `vlc-cache-gen` for its folder in the background, with no window, and Tools > Messages says whether the cache was current, rewritten or missing.
- The engine refuses skin files whose DOCTYPE could pull local files into the skin. It accepts only VLC's own skin DTD. It also refuses an internal subset that declares entities, and any file in an encoding that could spell its DOCTYPE differently, like UTF-16. Files a skin pulls in with `<Include>` get the same check. VLC's skin engine reads skins with their DTD on, and VideoLAN's fix for that only lands in VLC 4. Nocturne, VLC's default skin, its Winamp 2 adapter and skins like eDark use VLC's DTD and load as before. A refused skin is logged in Tools > Messages and handled like any broken skin.
- The light colors meet WCAG contrast now. The orange is a deeper burnt orange, and the empty seek and volume tracks and the dimmer labels are darker. The playing playlist row (selected or not), "Continue where you left off", the EQ switch when it's off and "Nothing playing" were all too faint before. Dark and true black don't change.
- With the engine, quitting VLC unhooks the right-click menu before it closes VLC's dialogs, as VLC's master branch now does (commit da7f89c). A menu request from the video while VLC was closing could reach dialogs that were already gone.
- With the engine, dragging VLC to a monitor with another display scale switches to the skin size drawn for it once you let go. On a monitor too small for that size, it takes the largest one that fits, as Setup does. The window stays in the same spot, scaled to match, and playback carries on. Setup now installs every size in the colors you pick into `%APPDATA%\vlc\skins\Nocturne` so the engine has them at hand, and uninstall still recognizes whichever size VLC was using last.
- With the engine, changing skins keeps every window where it is. Before, the new skin put the windows back where they were the last time VLC closed.
- Continue playback works with the engine. Set to Ask (VLC's default), a "Continue where you left off" button appears in the menu bar for six seconds when a half-watched file opens. Set to Always, playback starts where it stopped. Files the Recent Media filter hides aren't offered. VLC's skin engine never showed this, though VLC kept saving the positions.
- View > Minimal View, like VLC's Minimal Interface, shows only the title bar, the seek bar and the controls, at a fixed height. The middle caption button, the playlist button or a double click on the title bar goes back to the full window. A video keeps playing in the minimal view but only shows in fullscreen.
- With the engine, a maximized window switched to the minimal view is restored first. Before, dragging the minimal bar and going back to the full window left it at the maximized size, partly off the screen.
- Light and true-black versions of the skin, at every size. Setup has a new Colors page and a `/COLORS=` switch. Light leaves VLC's dark mode off so its menus and dialogs match, and true black (pure black panels for OLED screens) keeps it on. The release adds `Nocturne-Light-125.vlt` and `Nocturne-Black-125.vlt` style files next to the dark ones.
- Skin files are uncompressed now, so Setup's own compression stores the fonts they share once. That keeps Setup near 9 MB with all 24 builds, where 0.0.4's took 7.6 MB for five.
- Skin files no longer hold folders. VLC 4's skin engine can't unpack a skin with folders (its own default skin fails the same way), and without them its test builds draw Nocturne.
- View > Advanced Controls shows record, snapshot and next-frame buttons beside the speed controls, as in VLC's standard window. The record button lights up while recording, and the choice is kept across restarts. The window's smallest width grew from 760 pixels (at 100%) so these, the speed controls and the chapter buttons all fit.
- Clicking the total time switches it to the time left, and the choice is kept across restarts. The engine stores skin options like this one in a new `nocturne-options` setting, with `option.<name>` and `option.toggle(<name>)` for skins. VLC's own skin engine keeps showing the total time.
- The minus sign in times keeps its own width, so the time left reads "-01:22" without a gap.
- After a skin change made while a video plays fullscreen, the engine moves the fullscreen controls over the video. Before, the new skin left them placed for the main monitor.
- The engine's maximize code now uses the same method name as VLC's master branch (commit 17aa8336), and window edge snapping uses the work area of the monitor the window is on, as upstream does.
- The volume wedge has a gap at its middle that marks 100%. VLC's skin volume runs to 200%, so a half-full wedge used to look like half volume.
- The control row shows the playback speed between slower and faster buttons, and clicking the speed goes back to normal speed. The engine has a new `vlc.normalSpeed()` action for that. VLC's own skin engine leaves that one click out and keeps the rest.
- Previous and next chapter buttons appear in the control row and the fullscreen controls for DVDs and files with chapters, and stay hidden for everything else.
- Setup writes VLC's plugin cache for the engine folder, so 64-bit programs built on VLC 3 no longer load the engine DLL at startup just to read what it is. Uninstall removes the cache with the rest of the folder.
- The engine build lists the compiler and MSYS2 package versions it used, in its output and in `TOOLCHAIN.txt` inside the source archive. `--toolchain` builds with another msvcrt mingw-w64 toolchain such as llvm-mingw, and the DLL check reads the PE tables itself, so it works with either.
- The hidden-desktop capture tool can press key chords like Ctrl+O, and it closes its private desktop when it's done.

## v0.0.4 - 2026-12-30

- Tools opens VLC's real Effects and Filters window and the Bookmarks window. It used to open VLC's whole right-click menu, which is still there as Full VLC Menu.
- Titles in Chinese, Japanese, Korean, Arabic, Hebrew, Thai, Hindi and other scripts the skin's font doesn't have are drawn with Windows' own fonts instead of as empty boxes.
- The mouse wheel over the seek bar jumps VLC's short jump, 10 seconds unless you've changed it in Preferences, and follows the reversed wheel setting. It used to move 5% of the file, six minutes on a two-hour film.
- Show Playlist and Hide Playlist work on the first click while a video plays and after it stops. Before, the button or the View menu could switch views without showing or hiding anything.
- Showing or hiding the playlist keeps the window's size, so a maximized window stays maximized. It used to shrink back while still acting maximized.
- On a first run the window fits the screen, and Setup picks one skin size smaller when the one for your display scale wouldn't fit (1366 x 768 at 125%, say). With 32-bit VLC, which runs without the engine, Setup checks the whole window where it first opens. The controls used to open below the taskbar on smaller screens.
- A window saved with its title bar above or beside the screen comes back where you can grab it. Any sliver of the window on screen used to count.
- A window brought back from a monitor that's gone, or one the new minimum size makes taller, shrinks and moves to fit the screen so its controls don't end up under the taskbar.
- No resize grip or resizable edges on a maximized window.
- The now-playing view no longer piles the title onto the cover art at its smallest size, and the sidebar's artwork no longer covers Open Disc. All three views share one minimum size now.
- The empty part of the seek, volume and equalizer sliders is easier to see against the dark background.
- The skin's dark menus keep highlighted text readable on a light Windows accent color and size themselves for the monitor they open on. With a Windows contrast theme on, they go back to standard Windows menus.
- The dark border meant for the skin's menus no longer lands on other menus the window opens, such as Windows' own window menu.
- Fullscreen controls keep working after you switch skins with Change Skin. Switching used to unhook them until VLC restarted.
- The engine is built on FreeType 2.15.0, which fixes security problems in font handling. FreeType is now credited under its GPL 2 option, the one that fits the engine's license.
- A silent uninstall with VLC open stops instead of leaving VLC set to a skin that's gone.
- Setup reads Windows' process list to see whether VLC is running, so it still notices VLC when the WMI service can't answer.
- Installing again against another VLC settings folder (`/VLCDIR`) puts the first folder's settings back first, so uninstalling restores each one properly.
- Setup and `python -m nocturne install` change the line VLC actually reads when `vlcrc` has the same setting twice, and an edited `vlcrc` always ends with a line break, so the skin path no longer loses its last letter. Uninstalling also comments out the copy an earlier version edited, so VLC doesn't fall back to a skin that's gone.
- A `vlcrc` that mixes Windows and Unix line endings keeps all of its other lines when Setup or `python -m nocturne install` edits it.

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
