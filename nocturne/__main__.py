"""Command line: build the skin, or build and install it.

    python -m nocturne build [--scale 1.25 ...] [--out dist]
    python -m nocturne install [--scale auto|1.25] [--no-activate]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import SCALES, __version__
from .install import install, system_scale
from .package import vlt_name, write_vlt
from .theme import build

ROOT = Path(__file__).resolve().parent.parent


def _build(scales, out: Path) -> list[Path]:
    made = []
    for s in scales:
        t = time.perf_counter()
        files = build(s)
        path = write_vlt(files, out / vlt_name(s))
        print(f"built {path.name}: {len(files)} files, {path.stat().st_size // 1024} KB, {time.perf_counter() - t:.1f} s")
        made.append(path)
    return made


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="nocturne", description=f"Nocturne {__version__} skin builder for VLC 3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build .vlt files")
    b.add_argument("--scale", type=float, action="append", help="display scale, e.g. 1.25 (default: all)")
    b.add_argument("--out", type=Path, default=ROOT / "dist")
    i = sub.add_parser("install", help="build for this display and install into VLC")
    i.add_argument("--scale", default="auto", help="auto, or a scale such as 1.25")
    i.add_argument("--no-activate", action="store_true", help="copy the skin but leave VLC's settings alone")
    i.add_argument("--out", type=Path, default=ROOT / "dist")
    args = ap.parse_args(argv)

    if args.cmd == "build":
        _build(args.scale or SCALES, args.out)
        return 0
    scale = system_scale() if args.scale == "auto" else float(args.scale)
    (vlt,) = _build([scale], args.out)
    try:
        target = install(vlt, activate=not args.no_activate)
    except (RuntimeError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"installed {target}" + ("" if args.no_activate else "; VLC will use it the next time it starts"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
