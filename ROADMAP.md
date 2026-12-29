# Roadmap

## Open

- Mark 100% on the volume wedge. VLC skins scale volume to 200%, so 100% sits in the middle and reads like half volume. A small tick at the midpoint of the wedge frames would fix that.
- Minimal layout to match VLC's View > Minimal Interface: controls and seek bar only, no playlist.
- Light variant built from the same code with a second palette.
- Sign the installer through SignPath Foundation's free open source program once the project has the downloads and history it asks for, so SmartScreen stops warning on first run.

## Limits of VLC skins

These come from VLC itself. A skin can't change them, so they're listed here instead of in the README.

- Drop-down menus and dialogs (Open File, Preferences, Media Information) are VLC's own Windows windows and keep VLC's light style. VLC 4 has a dark interface of its own once it ships.
- The mouse wheel changes the volume over the video, the artwork, the sidebar, the title and menu bars and the controls. Over the playlist it scrolls the list, and over the seek bar it seeks, as in VLC's standard interface. The skins playlist takes every wheel event, and anything laid over it would also block clicks on the rows.
- The playlist shows titles in one column. The column view belongs to VLC's standard interface.
- Tooltips use VLC's built-in font, because a skin's fonts load after the setting that picks the tooltip font.
- Playing items get the accent color, but the row can't get its own background or icon. skins2 only offers that for selected rows.
- The playlist ends with a "Media Library" row, and an empty playlist also shows a "Playlist" row. The skins playlist lists every top-level entry VLC keeps, and an empty one counts as an item. The Windows `vlc.exe` always starts with its media library on (it adds `--media-library` to its own command line, so the setting in Preferences doesn't stick). VLC's bundled skin shows the same rows.
