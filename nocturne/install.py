"""Install a built skin into VLC for the current Windows user and switch VLC to it."""
from __future__ import annotations

import ctypes
import os
import re
import shutil
import subprocess
from pathlib import Path

from . import SCALES


def vlc_dir() -> Path:
    return Path(os.environ["APPDATA"]) / "vlc"


def system_scale() -> float:
    """The primary display's scale (96 dpi = 100%), snapped to the nearest build.

    VLC's skin windows are per-monitor DPI aware, so this asks as a per-monitor aware thread too; an
    unaware caller is always told 96."""
    dpi = 96
    try:
        user32, shcore = ctypes.windll.user32, ctypes.windll.shcore
        user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4))  # per-monitor aware v2
        user32.MonitorFromPoint.restype = ctypes.c_void_p
        monitor = user32.MonitorFromPoint(ctypes.c_longlong(0), 1)  # MONITOR_DEFAULTTOPRIMARY
        x, y = ctypes.c_uint(), ctypes.c_uint()
        if shcore.GetDpiForMonitor(ctypes.c_void_p(monitor), 0, ctypes.byref(x), ctypes.byref(y)) == 0:
            dpi = x.value
    except (AttributeError, OSError):
        pass
    want = dpi / 96
    return min(SCALES, key=lambda s: abs(s - want))


def set_skin(vlcrc: Path, skin: Path) -> None:
    """Point VLC at the skins interface and this skin; keeps a one-time backup next to vlcrc."""
    data = vlcrc.read_bytes()
    backup = vlcrc.with_name("vlcrc.before-nocturne")
    if not backup.exists():
        backup.write_bytes(data)
    # lines end at LF and a CR before it stays with its line, so mixed line endings keep every line;
    # lines added here get the file's own ending
    cr = b"\r" if b"\r\n" in data else b""
    lines = data.split(b"\n")
    want = {b"intf": b"intf=skins2,any", b"skins2-last": b"skins2-last=" + str(skin).encode("utf-8")}
    # VLC keeps the last active assignment of a key; a commented-out default counts only when it's unset
    found: dict[bytes, tuple[int, bool]] = {}
    for i, line in enumerate(lines):
        m = re.match(rb"^(#?)(intf|skins2-last)=", line)
        if m and (not m.group(1) or m.group(2) not in found):
            found[m.group(2)] = (i, not m.group(1))
    for key, (i, _) in found.items():
        lines[i] = want[key] + (b"\r" if lines[i].endswith(b"\r") else b"")
    missing = [want[key] + cr for key in want if key not in found]
    if lines[-1] == b"":
        lines.pop()
    elif not lines[-1].endswith(b"\r"):
        lines[-1] += cr
    # VLC trims the last character of every line as its newline, so the file must end with one
    lines += missing + [b""]
    vlcrc.write_bytes(b"\n".join(lines))


def vlc_running() -> bool:
    """VLC rewrites vlcrc when it exits, which would undo the switch made while it was open."""
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq vlc.exe", "/NH", "/FO", "CSV"],
                             capture_output=True, text=True, timeout=15,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return '"vlc.exe"' in out.lower()


def install(builds: dict[float, Path], scale: float, activate: bool = True) -> Path:
    """Copy each scale's build to skins\\Nocturne\\Nocturne-<percent>.vlt and point VLC at `scale`'s.

    The engine loads the file next to the current one that matches the monitor the main window moves
    to, so every size goes in the same folder under the same names Setup uses."""
    if activate and vlc_running():
        raise RuntimeError("VLC is open. Close it first, because VLC saves its settings when it exits and "
                           "would switch the skin back.")
    folder = vlc_dir() / "skins" / "Nocturne"
    folder.mkdir(parents=True, exist_ok=True)
    for s, vlt in builds.items():
        shutil.copyfile(vlt, folder / f"Nocturne-{round(s * 100)}.vlt")
    target = folder / f"Nocturne-{round(scale * 100)}.vlt"
    rc = vlc_dir() / "vlcrc"
    if activate:
        if not rc.exists():
            rc.write_bytes(b"")  # VLC hasn't run yet; it fills in everything else when it first saves
        set_skin(rc, target)
        # 0.0.4 and earlier copied a single size here
        (vlc_dir() / "skins" / "Nocturne.vlt").unlink(missing_ok=True)
    return target
