# Blocked roadmap items

Items that need something from outside the code: a release that hasn't happened, an account, a decision, or a check on the real desktop. Each keeps its roadmap text plus what blocks it.

- Sign the installer through SignPath Foundation's free open source program once the project has the downloads and history it asks for, so SmartScreen stops warning on first run. (Research 2026-12-30: SignPath's terms ask modified upstream code like the engine to come from a visible fork of the upstream source and a CI build, so plan one hand-started release workflow. Sign the engine DLL and the uninstaller too, since Inno Setup 7 leaves Uninstall unsigned when you sign Setup yourself. Fallback is Azure Artifact Signing, which takes individuals in the US or Canada on a paid Azure subscription. Research 2026-12-31: Microsoft says Smart App Control can now be turned on without a clean install and blocks unknown, unsigned code by default, so on those PCs Setup won't run and the engine DLL may not load either. Not tested here.)
  Blocked: SignPath Foundation's program needs a project with downloads and history, and the application is made by the maintainer.
  Recommendation: apply once the releases show a few hundred downloads, and keep the README's SmartScreen note until then.

- [ ] P2: Taskbar thumbnail buttons and playback progress
  Why: VLC's standard window puts previous, play/pause and next buttons in its taskbar thumbnail, and skins have none. VLC's tracker also asks for playback progress on the taskbar button.
  Evidence: VLC issue #12136 (taskbar commands for skins) and #30596 (2026-12-10, taskbar progress); VLC 3.0.x `modules/gui/qt/main_interface_win32.cpp` (the thumb button code to port); Microsoft Learn `ITaskbarList3::ThumbBarAddButtons` and the taskbar extensions page (wait for "TaskbarButtonCreated").
  Touches: `engine/nocturne-engine.patch` (`win32/win32_factory.cpp`: the hidden parent window owns the taskbar button; a new `win32/win32_taskbar.cpp`).
  Acceptance: hovering VLC's taskbar button shows three working buttons whose play/pause icon follows the state, and the button's progress fills as a track plays and shows paused when paused. Checked on a real desktop, since the hidden-desktop captures have no taskbar.
  Complexity: M
  Blocked: the acceptance check needs VLC's taskbar button on the real desktop; the hidden desktop used for every test here has no taskbar, so the TaskbarButtonCreated message never arrives.
  Recommendation: build it in a session where a one-minute visible check on the real desktop is fine, since the port from Qt's main_interface_win32.cpp is small and the risk sits in the shell behavior.

- [ ] P2: Snap Layouts and Win+Arrow for the skin's window
  Why: the skin draws its own maximize button, so Windows 11's Snap Layouts flyout never appears and Win+Arrow snapping misbehaves with skins.
  Evidence: VLC issue #20646 (snap with skins); Microsoft Learn "Support snap layouts for desktop apps" (`HTMAXBUTTON` from `WM_NCHITTEST`); EpicGames/raddebugger PR #1057 (turning non-client clicks back into client presses); melak47/BorderlessWindow (`WS_THICKFRAME` is needed for Aero Snap).
  Touches: `engine/nocturne-engine.patch` (`win32/win32_window.cpp`, `win32/win32_factory.cpp`: hit-test the control whose action is `main.maximize()`; add `WS_MAXIMIZEBOX` and `WS_THICKFRAME` with `WM_NCCALCSIZE` returning 0; send snap results through the existing work-area maximize).
  Acceptance: hovering the maximize button on Windows 11 shows the Snap Layouts flyout and picking a zone places the window. Win+Left and Win+Right snap, Win+Up maximizes to the work area, and dragging a maximized window still restores it under the pointer.
  Complexity: L
  Research 2026-12-31: materia-plus-vlc 1.0.0 (2026-12-16) ships Snap and snap layouts in its own skins2 patch through `WM_NCCALCSIZE` and `WM_NCHITTEST`, so the approach holds on VLC 3. Its code is GPL 3.0, so read it for the approach instead of copying it into the GPL 2.0 or later engine.
  Blocked: the Snap Layouts flyout and Win+Arrow only happen on the interactive desktop with real input, so neither can be shown on the hidden desktop the tests use.
  Recommendation: do it together with the taskbar item in one visible-desktop session; the WS_THICKFRAME change touches maximize and drag-restore, which need the same hands-on check.

- [ ] P2: Bump Pillow to 13.1.0
  Why: Pillow 13.0.0 is hit by GHSA-rr9w-vmjp-9cg9 (ImageMath divide crash). Nocturne never calls ImageMath and Pillow is only used at build time, but the pin keeps two Dependabot alerts open.
  Evidence: Pillow's repo advisory GHSA-rr9w-vmjp-9cg9 (patched in 13.1.0); Pillow RELEASING.md (releases on January 2).
  Touches: `requirements.txt`.
  Acceptance: `pip install -r requirements-dev.txt` gets Pillow 13.1.0, the tests pass, every scale builds, and both alerts close.
  Complexity: S
  Blocked: Pillow 13.1.0 isn't on PyPI yet (still 13.0.0 on 2026-12-31); Pillow releases on January 2.
  Recommendation: bump the pin the day it's published. GitHub's global advisory lists no patched version (checked 2026-12-31) while Pillow's own advisory names 13.1.0, so if the alerts stay open after the bump, dismiss them as fixed in 13.1.0.

- [ ] P3: Follow a Windows contrast theme switch without restarting VLC
  Why: the engine picks dark or system menus when the skin loads, so turning a contrast theme on or off while VLC runs leaves the menus as they were until the skin reloads.
  Evidence: `engine/nocturne-engine.patch` (`Win32Popup` reads `SPI_GETHIGHCONTRAST` in its constructor); Microsoft Learn high-contrast guidance (`WM_SYSCOLORCHANGE`, `WM_SETTINGCHANGE`).
  Touches: `engine/nocturne-engine.patch` (`win32/win32_popup.cpp`: rebuild the items as owner-drawn or plain when the setting flips, `win32/win32_factory.cpp` for the message).
  Acceptance: with VLC open, turning a contrast theme on makes the next Media menu use system colors, and turning it off brings the dark menu back.
  Complexity: S
  Blocked: proving it means turning a Windows contrast theme on and off, which changes the whole screen for whoever is using the PC.
  Recommendation: build it in the same visible-desktop session as the taskbar item; the code is a WM_SETTINGCHANGE handler that rebuilds the popup items.

- [ ] P3: Colors that follow the Windows app mode
  Why: Windows documents its light and dark app mode along with a change event, and players like Screenbox follow it. Setup makes people pick one color set for good.
  Evidence: Microsoft Learn's "Reference for Windows 11 and Windows 10 settings" (`AppsUseLightTheme`, "Signifies light/dark color mode for an app") and "Support Dark and Light themes in Win32 apps" (`UISettings` `ColorValuesChanged`); `matchMonitorScale` already swaps sibling builds at run time.
  Touches: `installer/Nocturne.iss` (a "Match Windows" choice, offered only when the engine goes in, that installs the dark and light builds side by side; Uninstall counts either `qt-dark-palette` value as Nocturne's when it was picked), `engine/nocturne-engine.patch` (`win32/win32_loop.cpp`: read `AppsUseLightTheme` when the skin loads and again on `WM_SETTINGCHANGE` with "ImmersiveColorSet", push `CmdChangeSkin` to the other color's build at the same scale, and write `qt-dark-palette` for the next start; one handler shared with the contrast theme item above, since both arrive as `WM_SETTINGCHANGE`), build names `matchMonitorScale` can parse for both colors (`nocturne/`, `tools/release.py`, and Setup removing the old names on upgrade).
  Acceptance: with Match Windows picked, switching Windows between light and dark swaps the skin within a second while playback carries on, a switch made while VLC was closed shows at the next start, VLC's own menus and dialogs follow at the next VLC start (Qt reads its palette only when it starts), and the other color choices behave as they do now.
  Complexity: L
  Blocked: proving it means switching the Windows app mode, which recolors every app on the screen for whoever is using the PC (added 2026-12-31 from research; it was on ROADMAP.md first).
  Recommendation: build it with the contrast theme item in one visible-desktop session, on one shared `WM_SETTINGCHANGE` handler. Fallback: keep the fixed color pick, which already covers people who set one mode and leave it.

- [ ] P3: Move the installer to Inno Setup 7
  Why: Inno Setup 6.7.0 added RedirectionGuard, on by default, against junction and symlink redirection attacks on Setup and Uninstall, and Inno 7 is the recommended download now. Recommend: stay on 6.6 until Inno lets the post-install launch opt out, which it plans for a later 7.x. The guard mainly protects elevated installers while this one runs per user, Nocturne doesn't use `extractarchive` (the 7.1.1 fix), and a VLC started from Setup's last page would inherit the guard and stop following junctions a normal user made, so media in such folders wouldn't open. Fallback: move sooner if a 6.x security advisory lands.
  Evidence: jrsoftware.org is7-whatsnew and is6-whatsnew (6.7.4 notes, 2026-10-28), isdl.php; `installer/Nocturne.iss` is built with 6.6.
  Touches: `installer/Nocturne.iss`, `tools/release.py` (`find_iscc` looks in an "Inno Setup 7" folder), the build line in `README.md`.
  Acceptance: `tools/release.py` builds Setup with ISCC 7, the dark wizard still renders, an install, upgrade and uninstall round trip leaves `vlcrc` and `vlc-qt-interface.ini` identical apart from the managed keys, and "Start VLC" plays a file from a normal folder and one reached through a junction.
  Complexity: S
  Research 2026-12-31: Inno Setup's main branch merged the fix on 2026-12-20 (PR #653, for 7.2). A program started from the last page now comes from a second Setup process and never inherits RedirectionGuard. The same change means "If you were using the [Code] section to pass environment variables to a process started as the original user, then this no longer works", and `AddPluginPath` relies on exactly that so "Start VLC" loads the engine. 7.2.0-preview-1 (2026-11-23) predates the merge.
  Research 2027-01-01: the build PC's "Inno Setup 6" folder holds 6.7.4 (with 7.1.1 installed beside it), and the 0.0.5 Setup carries "Inno Setup Setup Data (6.7.0)", so RedirectionGuard already ships and the "stay on 6.6" premise no longer holds. The new P1 item in ROADMAP.md turns it off for this per-user Setup. With `RedirectionGuard=no`, 7.2 never starts the second Setup process either (it does that only when RedirectionGuard is on), so once that item lands neither problem above stands in the way of moving to 7.1.1 now. 7.2.0 is still a preview (2026-11-23) on 2027-01-01.
  Blocked: a held decision with the recommendation in the item, and 7.2.0 isn't final.
  Recommendation: move to 7.2.0 once it's final, and in the same change start VLC from the last page through a route that sees the new `VLC_PLUGIN_PATH` (Explorer after the environment broadcast, for one), then check for `nocturne` log lines after a first install. Stay on 6.6 until then.

- [ ] P3: Rebase the engine on VLC 3.0.25 when it's tagged
  Why: keep the engine on VLC's current 3.0 code. The unreleased 3.0.25 section of NEWS only updates bundled libraries, and no skins2 commits are pending.
  Evidence: VLC 3.0.x NEWS; skins2 commit history on the 3.0.x branch (newest 2026-09-17).
  Touches: `tools/build_engine.py` (`VLC_VERSION` and SHA-256), `engine/README.md`, `NOTICE`.
  Acceptance: the patch applies cleanly to 3.0.25, the DLL loads in VLC 3.0.25, and the source archive carries the new tarball.
  Complexity: S
  Research 2027-01-01: still no tag, and the branch head (2026-12-27) touches no skins2 file. The branch updated its bundled libarchive from 3.8.9 to 3.8.11 on 2026-11-30 ("Includes some security fixes"), and VLC unpacks skins with it, so when 3.0.25 ships, raise Setup's old-VLC warning to 3.0.25 in the same change.
  Blocked: VLC hasn't tagged 3.0.25 (tags still end at 3.0.24 on 2026-12-31; the 3.0.x head from 2026-12-26 has no skins2 change).
  Recommendation: rebase the day the tag appears; the patch touches no file 3.0.25 is expected to change.

- [ ] P3: List the skin where VLC users look
  Why: VideoLAN's skins page sends new skins to VLC Addons, and awesome-vlc is the most watched VLC list. Recommend: upload the `.vlt` files to VLC Addons now, since the skin works without the engine, and wait on awesome-vlc until signing lands so new users don't meet SmartScreen first.
  Evidence: videolan.org/vlc/skins.html ("Please use VLC Addons website to upload and share them"); mfkl/awesome-vlc README.
  Touches: `README.md` (link to the Addons page once it exists).
  Acceptance: the skin has a VLC Addons page linked from the README, and an awesome-vlc entry is proposed after the installer is signed.
  Complexity: S
  Blocked: uploading to VLC Addons needs the maintainer's account there and a yes to publishing.
  Recommendation: upload the .vlt files to VLC Addons now (they work without the engine) and hold the awesome-vlc entry until the installer is signed.

- [ ] P3: Report VLC 4's skin unpacking bug upstream
  Why: VLC 4 nightlies (checked 2026-12-30, build 0299ae9a) can't load any .vlt that holds a folder, VLC's own default.vlt included ("failed to create directory tree for ...\vlt2/default/subX/about.png"). `ThemeLoader::unarchive` joins member names onto the backslash temp path with "/", and `vlc_mkdir_parent` (src/misc/filesystem.c) splits on backslashes only, so when the folder entry comes first the temp folder itself is never made. A .vlt with no folders stalled in that build: VLC 4 ran with no window and no log for minutes (about 8 seconds of CPU in the first 40), even for a .vlt holding only an 80 KB theme.xml, gzip or plain tar, while the same theme.xml unpacked opened at once. The 2026-12-31 nightly (f39ad75c) no longer stalls: Nocturne's flat .vlt unpacks and draws, but default.vlt still fails with the same "failed to create directory tree" line. VLC 4 also plays video in a separate window under skins2, which is why Setup leaves VLC 4 on its own interface.
  Evidence: `modules/gui/skins2/src/theme_loader.cpp` (`unarchive`, `makedir`, the 1 KB `vlc_stream_Read` loop over each member's own archive stream) and `src/misc/filesystem.c` (`vlc_mkdir_parent`) on VLC master; hidden-desktop logs from the 2026-12-30 and 2026-12-31 nightlies.
  Touches: an issue on code.videolan.org/videolan/vlc.
  Acceptance: an upstream issue with the log lines, the code locations and the one-line fix for the folder case (create the temp folder before the loop, or join with the native separator), plus a separate one for the video window if it still holds then.
  Complexity: S
  Blocked: filing on VideoLAN's GitLab is public writing under the maintainer's name and needs his account there.
  Recommendation: file it, since it breaks VLC 4's own default skin and the fix is one line; fallback is waiting for VLC 4 to catch it before release, while Nocturne's flat .vlt already steps around it. The 4.0 milestone is due 2027-01-31 (GitLab, checked 2026-12-31), so filing soon still gives it a chance before release.

- [ ] P3: Offer the work-area maximize to VLC 3.0.x
  Why: VLC's master branch fixed skins2 maximize in commit 17aa8336, but 3.0.x still covers the taskbar. The engine now uses the same `getWorkArea(const GenericWindow&)` name, so its maximize hunk is a small backport.
  Evidence: VLC issue #30199; merge request 10536; `engine/nocturne-engine.patch` (`src/os_factory.hpp`, `src/window_manager.cpp`, `win32/win32_factory.*`).
  Touches: a merge request against VLC's 3.0.x branch on code.videolan.org.
  Acceptance: a 3.0.x merge request with the maximize and magnetism hunks, built and checked on Windows.
  Complexity: S
  Blocked: opening a merge request on VideoLAN's GitLab is public work under the maintainer's name and needs his account there.
  Recommendation: offer it after one or two releases of the engine have been out without maximize reports, so the merge request can point at real use; fallback is leaving 3.0.x alone, since VLC 4 already has the fix.

- [ ] P3: Rebuild the engine on FreeType 2.15.1 when it's tagged
  Why: FreeType's master has fixes after 2.15.0 that any skin's fonts can reach, "[base, sfnt] Avoid OOB pointer arithmetic." (2026-12-18) and an overflow check in the CFF index loader (2026-12-23).
  Evidence: FreeType commits since 2026-10-12 on its GitHub mirror; `docs/CHANGES` still reads "CHANGES BETWEEN 2.15.0 and 2.15.1 (YYYY-MMM-DD)".
  Touches: `tools/build_engine.py` (FreeType version, SHA-256 and signature), `NOTICE`, `engine/README.md`.
  Acceptance: the engine builds and loads on 2.15.1, glyph fallback still draws CJK titles, and the source archive carries the new tarball.
  Complexity: S
  Research 2027-01-01: still untagged, and master added "[cache] Avoid SIGSEGV under memory pressure." and a source buffer check in `FT_Bitmap_Convert` since.
  Blocked: FreeType hasn't tagged 2.15.1 (checked 2026-12-31).
  Recommendation: rebuild the day it's tagged; fallback is applying the two commits to the pinned 2.15.0 source if a CVE names either before then.
