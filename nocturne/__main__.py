"""Command line: build the skin, or build and install it.

    python -m nocturne build [--scale 1.25 ...] [--variant dark|light|black ...] [--out dist]
    python -m nocturne install [--scale auto|1.25] [--variant dark|light|black] [--no-activate]
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import SCALES, __version__
from .palette import VARIANTS
from .install import install, system_scale
from .package import vlt_name, write_vlt
from .theme import build

ROOT = Path(__file__).resolve().parent.parent


def _build(scales, out: Path, variants=("dark",)) -> list[Path]:
    made = []
    for v in variants:
        for s in scales:
            t = time.perf_counter()
            files = build(s, v)
            path = write_vlt(files, out / vlt_name(s, v))
            print(f"built {path.name}: {len(files)} files, {path.stat().st_size // 1024} KB, "
                  f"{time.perf_counter() - t:.1f} s")
            made.append(path)
    return made


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="nocturne", description=f"Nocturne {__version__} skin builder for VLC 3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build .vlt files")
    b.add_argument("--scale", type=float, action="append", help="display scale, e.g. 1.25 (default: all)")
    b.add_argument("--variant", choices=list(VARIANTS), action="append", help="colors (default: all)")
    b.add_argument("--out", type=Path, default=ROOT / "dist")
    i = sub.add_parser("install", help="build every size, install them into VLC and pick this display's")
    i.add_argument("--scale", default="auto", help="auto, or a scale such as 1.25")
    i.add_argument("--variant", choices=list(VARIANTS), default="dark", help="colors (default: dark)")
    i.add_argument("--no-activate", action="store_true", help="copy the skin but leave VLC's settings alone")
    i.add_argument("--out", type=Path, default=ROOT / "dist")
    args = ap.parse_args(argv)

    if args.cmd == "build":
        _build(args.scale or SCALES, args.out, args.variant or list(VARIANTS))
        return 0
    scale = system_scale() if args.scale == "auto" else float(args.scale)
    scales = sorted(set(SCALES) | {scale})
    vlts = _build(scales, args.out, [args.variant])
    try:
        target = install(dict(zip(scales, vlts)), scale, activate=not args.no_activate)
    except RuntimeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"installed {target}" + ("" if args.no_activate else "; VLC will use it the next time it starts"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
