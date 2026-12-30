"""Write a skin as a .vlt: an uncompressed tar with theme.xml first. VLC 3 reads it through libarchive, and
Setup's solid compression then stores the fonts the fifteen builds share only once (6 MB instead of 13 MB)."""
from __future__ import annotations

import io
import tarfile
import time
from pathlib import Path


def write_vlt(files: dict[str, bytes], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    stamp = int(time.time())
    with tarfile.open(out, "w", format=tarfile.USTAR_FORMAT) as tf:
        for path in sorted(files, key=lambda p: (p != "theme.xml", p)):
            data = files[path]
            info = tarfile.TarInfo(path)
            info.size = len(data)
            info.mtime = stamp
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(data))
    return out


def vlt_name(scale: float, variant: str = "dark") -> str:
    """Nocturne-125.vlt for the dark colors, Nocturne-Light-125.vlt and Nocturne-Black-125.vlt for the others."""
    part = "" if variant == "dark" else f"-{variant.capitalize()}"
    return f"Nocturne{part}-{round(scale * 100)}.vlt"
