"""Write a skin as a .vlt (a gzip tar with theme.xml at the root)."""
from __future__ import annotations

import io
import tarfile
import time
from pathlib import Path


def write_vlt(files: dict[str, bytes], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    stamp = int(time.time())
    with tarfile.open(out, "w:gz", format=tarfile.USTAR_FORMAT) as tf:
        for path in sorted(files, key=lambda p: (p != "theme.xml", p)):
            data = files[path]
            info = tarfile.TarInfo(path)
            info.size = len(data)
            info.mtime = stamp
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(data))
    return out


def vlt_name(scale: float) -> str:
    return f"Nocturne-{round(scale * 100)}.vlt"
