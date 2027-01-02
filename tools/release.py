"""Build what a release ships into dist/: the skins (every size in every color), the Windows installer
(with the Nocturne engine), the engine's source archive and SHA256SUMS.txt.

    .venv\\Scripts\\python tools\\release.py --arm64-toolchain <llvm-mingw ucrt folder> [--toolchain <llvm-mingw
        msvcrt folder>] [--jobs N]

The installer carries an x64 engine and an ARM64 one, and picks by the found VLC's machine type. The ARM64
engine needs llvm-mingw's ucrt build (--arm64-toolchain). --no-arm64 builds a Setup without it, which leaves
ARM64 VLC on its own skin engine.

Needs Inno Setup 7, or 6.7 or newer (the dark wizard style and the RedirectionGuard setting), and what
tools/build_engine.py needs (git, CMake and Ninja, plus MSYS2's mingw64 gcc unless --toolchain names
another msvcrt mingw-w64 toolchain, which build_engine.py passes on). ISCC.exe is
looked up in the ISCC environment variable, then on PATH, then in Inno Setup 7's default install folders and then 6's,
and its version is checked before the engine is built or dist/ is wiped.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import build_engine  # noqa: E402

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from nocturne import SCALES, __version__  # noqa: E402
from nocturne import palette as C  # noqa: E402
from nocturne.__main__ import _build  # noqa: E402
from nocturne.palette import VARIANTS  # noqa: E402

DIST = ROOT / "dist"
ART = DIST / "installer-art"
FONTS = ROOT / "nocturne" / "fonts"
# image areas Inno Setup 6.6+ uses at 100% to 200% (its WizardImageFile and WizardSmallImageFile docs)
WIZARD_SIZES = [(202, 386), (269, 515), (336, 643), (403, 772), (430, 824)]
SMALL_SIZES = [58, 77, 97, 116, 124]


def find_iscc() -> Path:
    """The ISCC variable, then PATH, then Inno Setup 7's install folders, then Inno Setup 6's."""
    candidates = [os.environ.get("ISCC", ""), shutil.which("ISCC") or ""]
    bases = [b for b in (os.environ.get("LOCALAPPDATA", ""), os.environ.get("ProgramFiles(x86)", ""),
                         os.environ.get("ProgramFiles", "")) if b]
    for major in ("7", "6"):
        for base in bases:
            candidates += [str(Path(base) / "Programs" / f"Inno Setup {major}" / "ISCC.exe"),
                           str(Path(base) / f"Inno Setup {major}" / "ISCC.exe")]
    for c in candidates:
        if c and Path(c).is_file():
            return Path(c)
    raise SystemExit("ISCC.exe not found. Install Inno Setup 6.7 or newer, or set ISCC to its path.")


MIN_INNO = (6, 7, 0)
# ISCC.exe and its DLLs carry no version resource (they read 0.0.0.0) and the banner names only the
# major version, so a probe compile prints the one line that has all three parts
PROBE = "[Setup]\nAppName=probe\nAppVersion=1\nDefaultDirName={tmp}\\probe\nUninstallable=no\n"
ENGINE_LINE = re.compile(r"^Compiler engine version: Inno Setup (\d+)\.(\d+)\.(\d+)", re.M)


def iscc_version(iscc: Path) -> tuple[int, int, int] | None:
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "probe.iss"
        probe.write_bytes(PROBE.encode("ascii"))
        proc = subprocess.run([str(iscc), "/O-", str(probe)], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, errors="replace",
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    m = ENGINE_LINE.search(proc.stdout or "")
    return (int(m[1]), int(m[2]), int(m[3])) if m else None


def checked_iscc() -> Path:
    """Find ISCC and make sure it's new enough before anything is built or dist/ is wiped."""
    iscc = find_iscc()
    version = iscc_version(iscc)
    if version is None:
        raise SystemExit(f"{iscc} didn't say which Inno Setup it is. Install Inno Setup 6.7 or newer.")
    shown = ".".join(map(str, version))
    if version < MIN_INNO:
        raise SystemExit(f"{iscc} is Inno Setup {shown}. Nocturne's installer needs 6.7 or newer.")
    print(f"using Inno Setup {shown} at {iscc}")
    return iscc


def hex_rgb(h: str) -> tuple[int, int, int]:
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def emblem() -> Image.Image:
    img = Image.open(ROOT / "design" / "logo" / "emblem.png").convert("RGBA")
    a = img.getchannel("A").point(lambda v: 0 if v < 12 else v)  # same cleanup as tools/icons.py
    img.putalpha(a)
    img = img.crop(img.getbbox())
    side = max(img.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
    return square


def centered_text(draw: ImageDraw.ImageDraw, w: int, y: int, text: str, font, fill) -> None:
    left, _, right, _ = draw.textbbox((0, 0), text, font=font)
    draw.text(((w - (right - left)) / 2 - left, y), text, font=font, fill=fill)


def wizard_image(mark: Image.Image, w: int, h: int) -> Image.Image:
    top, bottom = hex_rgb(C.MENU_BG), hex_rgb(C.STAGE_BG)
    img = Image.new("RGB", (w, h))
    px = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        px.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))

    size = round(w * 0.6)
    cx, cy = w // 2, round(h * 0.36)
    glow = Image.new("L", (w, h), 0)
    r = round(size * 0.62)
    ImageDraw.Draw(glow).ellipse([cx - r, cy - r, cx + r, cy + r], fill=46)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.22))
    img.paste(Image.new("RGB", (w, h), hex_rgb(C.ACCENT)), (0, 0), glow)

    m = mark.resize((size, size), Image.LANCZOS)
    img.paste(m, (cx - size // 2, cy - size // 2), m)

    d = ImageDraw.Draw(img)
    title = ImageFont.truetype(str(FONTS / "Inter-SemiBold.ttf"), round(w * 0.135))
    sub = ImageFont.truetype(str(FONTS / "Inter-Regular.ttf"), round(w * 0.062))
    y = cy + size // 2 + round(w * 0.11)
    centered_text(d, w, y, "Nocturne", title, hex_rgb(C.TEXT))
    centered_text(d, w, y + round(w * 0.19), "for VLC media player", sub, hex_rgb(C.TEXT_3))
    return img


def installer_art() -> None:
    ART.mkdir(parents=True, exist_ok=True)
    mark = emblem()
    for w, h in WIZARD_SIZES:
        wizard_image(mark, w, h).save(ART / f"wizard-{w}.png", optimize=True)
    for s in SMALL_SIZES:
        mark.resize((s, s), Image.LANCZOS).save(ART / f"small-{s}.png", optimize=True)


def compile_installer(iscc: Path, engine: Path, engine_arm64: Path | None = None) -> Path:
    arm = [f"/DEngineArm64={engine_arm64}"] if engine_arm64 else []
    cmd = [str(iscc), f"/DAppVersion={__version__}", f"/DDist={DIST}", f"/DArt={ART}",
           f"/DEngine={engine}", *arm, str(ROOT / "installer" / "Nocturne.iss")]
    proc = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout[-4000:] + proc.stderr[-2000:])
        raise SystemExit(f"ISCC failed with exit code {proc.returncode}")
    out = DIST / f"NocturneVLC-{__version__}-Setup.exe"
    if not out.is_file():
        raise SystemExit(f"ISCC finished but {out.name} is missing")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--jobs", type=int, default=2, help="parallel compiler processes for the engine (default 2)")
    ap.add_argument("--toolchain", help="build the engine with another msvcrt mingw-w64 toolchain folder, "
                                        "such as llvm-mingw, instead of MSYS2's mingw64")
    ap.add_argument("--arm64-toolchain", help="llvm-mingw's ucrt build, for the ARM64 engine")
    ap.add_argument("--no-arm64", action="store_true", help="build Setup without the ARM64 engine")
    args = ap.parse_args(argv)
    if not args.arm64_toolchain and not args.no_arm64:
        raise SystemExit("Pass --arm64-toolchain <llvm-mingw ucrt folder> for the ARM64 engine, or --no-arm64 "
                         "to leave it out.")
    if args.arm64_toolchain and args.no_arm64:
        raise SystemExit("Pass --arm64-toolchain or --no-arm64, not both.")
    if args.arm64_toolchain and (build_engine.work_dir(args.arm64_toolchain, "arm64")
                                 == build_engine.work_dir(args.toolchain, "x64")):
        raise SystemExit("The x64 and ARM64 toolchain folders would build in the same folder. Rename one of them.")
    iscc = checked_iscc()
    jobs = max(1, args.jobs)
    arm = build_engine.build(jobs, args.arm64_toolchain, "arm64") if args.arm64_toolchain else None
    # the x64 build's source archive ships, so its toolchain record names the ARM64 compilers too
    also = ("The ARM64 engine in the same Setup was built from this source with:\n"
            + (arm / "TOOLCHAIN.txt").read_text(encoding="utf-8")) if arm else ""
    engine = build_engine.build(jobs, args.toolchain, "x64", also)
    if DIST.exists():
        shutil.rmtree(DIST)  # a release starts from nothing, so no stale build ships
    vlts = _build(SCALES, DIST, list(VARIANTS))
    installer_art()
    setup = compile_installer(iscc, engine, arm)
    print(f"built {setup.name}: {setup.stat().st_size // 1024} KB")
    # the engine is GPL, so its complete source ships beside the installer that carries it
    source = DIST / f"NocturneVLC-{__version__}-engine-source.tar.xz"
    shutil.copyfile(engine / "engine-source.tar.xz", source)
    lines = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in [setup, source, *vlts]]
    (DIST / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("wrote SHA256SUMS.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
