"""Build the Nocturne engine: VLC 3.0.24's skins2 interface with the fixes in engine/nocturne-engine.patch,
as libnocturne_plugin.dll for 64-bit VLC 3.0 on Windows.

    py tools/build_engine.py [--jobs N] [--toolchain DIR]

Needs git and MSYS2 (https://www.msys2.org) with its mingw64 toolchain:

    pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake mingw-w64-x86_64-ninja mingw-w64-x86_64-fribidi

MSYS2 is looked up in the MSYS2_ROOT environment variable, then C:\\msys64. The VLC, FreeType and FriBidi
source tarballs are downloaded once into build/engine/downloads and checked against the SHA-256 sums below.

--toolchain takes another msvcrt mingw-w64 toolchain folder (llvm-mingw's msvcrt build works) for the
compilers; cmake, ninja and FriBidi still come from MSYS2. It builds into build/engine-<folder name>, so the
release build in build/engine stays as it is.

Output in build/engine/out:
    libnocturne_plugin.dll   the plugin
    licenses/                the license texts that ship beside it
    engine-source.tar.xz     the complete source it was built from, with TOOLCHAIN.txt naming the compilers
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import os
import shutil
import struct
import subprocess
import sys
import tarfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
WORK = ROOT / "build" / "engine"
DOWNLOADS = WORK / "downloads"
DLL_NAME = "libnocturne_plugin.dll"

VLC_VERSION = "3.0.24"
SOURCES = {
    "vlc": (f"https://download.videolan.org/pub/videolan/vlc/{VLC_VERSION}/vlc-{VLC_VERSION}.tar.xz",
            "e7cab503d1d7d5849b89d2cf0e1ee60d0ef6d012407791b644b9cfc0cc225fdf"),
    # signed by Werner Lemberg's key E306 7470 7856 409F F194 8010 BE6C 3AAC 63AD 8E3F, like 2.14.1 before it
    "freetype": ("https://download.savannah.gnu.org/releases/freetype/freetype-2.15.0.tar.xz",
                 "93cd47eb719c325107f2d3cf087d06299e944c3b48a40b55537302304dea1dd5"),
    # the static library is MSYS2's mingw-w64-x86_64-fribidi 1.0.18 (built from this tarball, unpatched);
    # the tarball goes into the source archive
    "fribidi": ("https://github.com/fribidi/fribidi/releases/download/v1.0.18/fribidi-1.0.18.tar.xz",
                "1de5e8073d035388b71d0b2d452b1da1f8caeea8a7702997b401fe1b6250727f"),
}
VLC_FILES = {"COPYING", "compat/realpath.c", "src/libvlccore.sym"}
VLC_TREES = ("include/", "modules/gui/skins2/")
SYSTEM_LIBS = ["oleaut32", "winspool", "winmm", "shell32", "advapi32", "gdi32", "comdlg32", "ole32", "uuid",
               "comctl32", "msimg32", "user32", "kernel32"]
# every DLL the plugin may import: the Windows libraries it links, msvcrt and libvlccore. VLC ships no
# compiler runtime, so anything else (libstdc++, libgcc, libwinpthread) would fail to load
ALLOWED_IMPORTS = ({"libvlccore.dll", "msvcrt.dll", "winspool.drv"}
                   | {f"{n}.dll" for n in SYSTEM_LIBS if n not in ("winspool", "uuid")})
# the MSYS2 package the static FriBidi comes from, which must match the tarball in the source archive
FRIBIDI_PACKAGE = "mingw-w64-x86_64-fribidi-1.0.18-1"
# the MSYS2 packages a build uses, listed in TOOLCHAIN.txt the way pacman -Q prints them
TOOLCHAIN_PACKAGES = [f"mingw-w64-x86_64-{n}" for n in ("gcc", "gcc-libs", "binutils", "crt", "headers",
                                                         "winpthreads", "libwinpthread", "fribidi", "cmake", "ninja")]
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


@dataclass(frozen=True)
class Toolchain:
    """The compilers: MSYS2's mingw64 gcc, or another msvcrt mingw-w64 toolchain given with --toolchain."""
    bin: Path
    prefix: str  # llvm-mingw names its drivers x86_64-w64-mingw32-gcc.exe and so on
    work: Path   # its own build folder, so a second toolchain never replaces the release build

    def tool(self, name: str) -> Path:
        return self.bin / f"{self.prefix}{name}.exe"

    @property
    def out(self) -> Path:
        return self.work / "out"


def find_toolchain(root: Path, folder: str | None) -> Toolchain:
    if not folder:
        tc = Toolchain(root / "mingw64" / "bin", "", WORK)
        missing = [n for n in ("gcc", "g++", "dlltool") if not tc.tool(n).is_file()]
        if missing:
            raise SystemExit(f"Missing {', '.join(missing)} in {tc.bin}. Install mingw-w64-x86_64-gcc, or build "
                             "with --toolchain and another msvcrt mingw-w64 toolchain (see engine/README.md).")
        return tc
    base = Path(folder)
    bin_ = base / "bin" if (base / "bin").is_dir() else base
    for prefix in ("", "x86_64-w64-mingw32-"):
        if all((bin_ / f"{prefix}{n}.exe").is_file() for n in ("gcc", "g++", "dlltool")):
            return Toolchain(bin_, prefix, ROOT / "build" / f"engine-{base.name}")
    raise SystemExit(f"No gcc.exe, g++.exe and dlltool.exe (or x86_64-w64-mingw32-gcc.exe and the rest) in {bin_}")


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    """Run a build tool without a console window; stop with its output if it fails."""
    proc = subprocess.run([str(c) for c in cmd], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", creationflags=NO_WINDOW, **kw)
    if proc.returncode:
        sys.stderr.write(proc.stdout[-4000:] + proc.stderr[-6000:])
        raise SystemExit(f"{Path(str(cmd[0])).name} failed with exit code {proc.returncode}")
    return proc


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def msys_root() -> Path:
    root = Path(os.environ.get("MSYS2_ROOT") or "C:/msys64")
    need = [root / "mingw64" / "bin" / exe for exe in ("cmake.exe", "ninja.exe")]
    need.append(root / "mingw64" / "lib" / "libfribidi.a")
    missing = [p for p in need if not p.is_file()]
    if missing:
        raise SystemExit(f"Missing {', '.join(p.name for p in missing)} under {root}. Install MSYS2 and the "
                         "packages listed at the top of tools/build_engine.py, or set MSYS2_ROOT.")
    if not (root / "var" / "lib" / "pacman" / "local" / FRIBIDI_PACKAGE).is_dir():
        have = sorted(p.name for p in (root / "var" / "lib" / "pacman" / "local").glob("mingw-w64-x86_64-fribidi-*"))
        raise SystemExit(f"The engine links MSYS2's FriBidi and ships the fribidi-1.0.18 tarball as its source, "
                         f"so it needs {FRIBIDI_PACKAGE}; this MSYS2 has {', '.join(have) or 'none'}. Install that "
                         "package, or move the fribidi pin in SOURCES and FRIBIDI_PACKAGE to the installed version.")
    if not shutil.which("git"):
        raise SystemExit("git not found on PATH (the build applies the engine patch with git apply).")
    return root


def tool_env(root: Path, tc: Toolchain) -> dict:
    dirs = dict.fromkeys([str(tc.bin), str(root / "mingw64" / "bin")])  # the compilers first, then cmake and ninja
    return dict(os.environ, PATH=os.pathsep.join([*dirs, os.environ.get("PATH", "")]))


def fetch(name: str) -> Path:
    url, want = SOURCES[name]
    dest = DOWNLOADS / url.rsplit("/", 1)[1]
    if dest.is_file() and sha256(dest) == want:
        return dest
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    print(f"downloading {url}")
    part = dest.with_name(dest.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "NocturneVLC-build"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(part, "wb") as f:
        shutil.copyfileobj(resp, f)
    got = sha256(part)
    if got != want:
        part.unlink()
        raise SystemExit(f"{dest.name}: SHA-256 {got} does not match the pinned {want}")
    part.replace(dest)
    return dest


def extract_vlc(tar_path: Path, work: Path) -> Path:
    """A fresh copy of the VLC files the engine needs, so the patch always lands on pristine sources."""
    dest = work / f"vlc-{VLC_VERSION}"
    if dest.exists():
        shutil.rmtree(dest)
    prefix = f"vlc-{VLC_VERSION}/"
    with tarfile.open(tar_path, "r|xz") as tf:
        for m in tf:
            rel = m.name[len(prefix):] if m.name.startswith(prefix) else ""
            if rel in VLC_FILES or rel.startswith(VLC_TREES):
                m.name = rel
                tf.extract(m, dest, filter="data")
    return dest


def apply_patch(skins2: Path, work: Path) -> None:
    patch = work / "nocturne-engine.patch"
    # the sources are LF, whatever a checkout did to the patch file
    patch.write_bytes((ENGINE / "nocturne-engine.patch").read_bytes().replace(b"\r\n", b"\n"))
    # outside a repository, git apply patches paths relative to the current folder; build/ sits inside this
    # repository, so keep git from finding it
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(skins2.parent))
    run(["git", "apply", "--whitespace=nowarn", patch], cwd=skins2, env=env)


def read_member(tar_path: Path, suffix: str) -> bytes:
    with tarfile.open(tar_path, "r|xz") as tf:
        for m in tf:
            if m.isfile() and m.name.endswith(suffix):
                return tf.extractfile(m).read()
    raise SystemExit(f"{suffix} not found in {tar_path.name}")


def build_freetype(tar_path: Path, root: Path, tc: Toolchain, jobs: int) -> Path:
    # named after the tarball, so a new FreeType pin never reuses the last one's library
    name = tar_path.name.removesuffix(".tar.xz")
    prefix = tc.work / f"{name}-install"
    if (prefix / "lib" / "libfreetype.a").is_file():
        return prefix
    src_root, build = tc.work / f"{name}-src", tc.work / f"{name}-build"
    for d in (src_root, build):
        if d.exists():
            shutil.rmtree(d)
    with tarfile.open(tar_path, "r|xz") as tf:
        tf.extractall(src_root, filter="data")
    src = next(src_root.iterdir())
    bin_ = root / "mingw64" / "bin"
    env = tool_env(root, tc)
    print("building FreeType")
    run([bin_ / "cmake.exe", "-S", src.as_posix(), "-B", build.as_posix(), "-G", "Ninja",
         "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=OFF", f"-DCMAKE_C_COMPILER={tc.tool('gcc').as_posix()}",
         f"-DCMAKE_INSTALL_PREFIX={prefix.as_posix()}", "-DFT_DISABLE_HARFBUZZ=ON", "-DFT_DISABLE_PNG=ON",
         "-DFT_DISABLE_BZIP2=ON", "-DFT_DISABLE_BROTLI=ON", "-DFT_DISABLE_ZLIB=ON"], env=env)
    run([bin_ / "ninja.exe", "-C", build.as_posix(), "-j", str(jobs), "install"], env=env)
    return prefix


def import_library(vlc: Path, root: Path, tc: Toolchain) -> Path:
    """libvlccore's import library, from the export list in VLC's source."""
    names = [s.strip() for s in (vlc / "src" / "libvlccore.sym").read_text(encoding="utf-8").splitlines()
             if s.strip()]
    deffile = tc.work / "libvlccore.def"
    deffile.write_text("LIBRARY libvlccore.dll\nEXPORTS\n" + "".join(f"  {n}\n" for n in names),
                       encoding="ascii", newline="\n")
    implib = tc.work / "libvlccore.dll.a"
    run([tc.tool("dlltool"), "-d", deffile, "-l", implib, "-D", "libvlccore.dll"], env=tool_env(root, tc))
    return implib


def skins2_sources(skins2: Path) -> list[Path]:
    """The sources skins2's Makefile.am lists for Windows."""
    found = set()
    for line in (skins2 / "Makefile.am").read_text(encoding="utf-8").splitlines():
        tok = line.strip().rstrip("\\").strip()
        if tok.startswith("gui/skins2/") and tok.endswith((".cpp", ".c")):
            rel = tok[len("gui/skins2/"):]
            if not rel.startswith(("x11/", "os2/")):
                found.add(skins2 / rel)
    return sorted(found)


def compile_and_link(vlc: Path, freetype: Path, implib: Path, root: Path, tc: Toolchain, jobs: int) -> Path:
    skins2 = vlc / "modules" / "gui" / "skins2"
    lib = root / "mingw64" / "lib"
    obj_dir = tc.work / "obj"
    if obj_dir.exists():
        shutil.rmtree(obj_dir)
    obj_dir.mkdir(parents=True)
    env = tool_env(root, tc)
    # realpath() comes from VLC's compat folder, which VLC links into every module that needs it
    srcs = skins2_sources(skins2) + [vlc / "compat" / "realpath.c"]
    flags = ["-O2", "-g0", "-mms-bitfields", "-fno-strict-aliasing", "-Wno-deprecated-declarations",
             "-DHAVE_CONFIG_H", "-D__PLUGIN__", '-DMODULE_STRING="nocturne"', "-DWIN32_SKINS",
             "-U_OFF_T_", "-U_off_t", f"-I{ENGINE}", f"-I{vlc / 'include'}",
             f"-I{freetype / 'include' / 'freetype2'}", f"-I{root / 'mingw64' / 'include' / 'fribidi'}"]
    print(f"compiling {len(srcs)} files")

    def compile_one(src: Path) -> Path:
        rel = src.relative_to(vlc).as_posix().replace("/", "__")
        obj = obj_dir / (rel + ".o")
        if src.suffix == ".c":
            cmd = [tc.tool("gcc"), "-std=gnu11"]
        else:
            cmd = [tc.tool("g++"), "-std=gnu++11", "-fno-rtti"]
        run(cmd + flags + ["-c", src, "-o", obj], env=env)
        return obj

    with cf.ThreadPoolExecutor(jobs) as ex:
        objs = list(ex.map(compile_one, srcs))

    dll = tc.out / DLL_NAME
    # -static keeps libstdc++, libgcc and winpthreads (llvm-mingw: libc++, libunwind and compiler-rt) inside
    # the DLL; the Windows libraries are import archives, so those still resolve to the system DLLs
    run([tc.tool("g++"), "-shared", "-static", "-s", "-o", dll, *objs, implib,
         freetype / "lib" / "libfreetype.a", lib / "libfribidi.a",
         "-Wl,--exclude-all-symbols", "-Wl,--enable-stdcall-fixup", *[f"-l{n}" for n in SYSTEM_LIBS]], env=env)
    return dll


def pe_imports_exports(path: Path) -> tuple[set[str], set[str]]:
    """The DLL names a PE file imports (lowercase) and the names it exports, from its import and export
    tables. Read here rather than through objdump, whose output differs between binutils and llvm-mingw."""
    data = path.read_bytes()
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[:2] != b"MZ" or data[pe:pe + 4] != b"PE\0\0":
        raise SystemExit(f"{path.name} is not a PE file")
    sections_count, optional_size = struct.unpack_from("<H", data, pe + 6)[0], struct.unpack_from("<H", data, pe + 20)[0]
    optional = pe + 24
    directories = optional + (112 if struct.unpack_from("<H", data, optional)[0] == 0x20B else 96)
    export_rva = struct.unpack_from("<I", data, directories)[0]
    import_rva = struct.unpack_from("<I", data, directories + 8)[0]
    # VirtualSize, VirtualAddress, SizeOfRawData, PointerToRawData of each section header
    sections = [struct.unpack_from("<IIII", data, optional + optional_size + 40 * i + 8) for i in range(sections_count)]

    def offset(rva: int) -> int:
        for vsize, va, rsize, raw in sections:
            if va <= rva < va + max(vsize, rsize):
                return rva - va + raw
        raise SystemExit(f"{path.name}: address {rva:#x} is outside every section")

    def name_at(rva: int) -> str:
        start = offset(rva)
        return data[start:data.index(b"\0", start)].decode("ascii", "replace")

    imports = set()
    if import_rva:
        desc = offset(import_rva)
        while (name_rva := struct.unpack_from("<I", data, desc + 12)[0]):  # an all-zero descriptor ends the table
            imports.add(name_at(name_rva).lower())
            desc += 20
    exports = set()
    if export_rva:
        exp = offset(export_rva)
        count, names_rva = struct.unpack_from("<I", data, exp + 24)[0], struct.unpack_from("<I", data, exp + 32)[0]
        names = offset(names_rva) if count else 0
        exports = {name_at(struct.unpack_from("<I", data, names + 4 * i)[0]) for i in range(count)}
    return imports, exports


def check_dll(dll: Path) -> None:
    """VLC loads only a plugin with its 3.0 entry point, and has no compiler runtime DLLs to lend."""
    imports, exports = pe_imports_exports(dll)
    stray = imports - ALLOWED_IMPORTS
    if stray:
        raise SystemExit(f"{dll.name} imports {', '.join(sorted(stray))}, which VLC and Windows don't provide")
    if "libvlccore.dll" not in imports or "vlc_entry__3_0_0f" not in exports:
        raise SystemExit(f"{dll.name} is not a VLC 3.0 plugin (no libvlccore import or vlc_entry__3_0_0f)")


def toolchain_versions(root: Path, tc: Toolchain) -> str:
    """The compiler that built the DLL and the MSYS2 package versions the build used, like pacman -Q."""
    banner = run([tc.tool("gcc"), "--version"], env=tool_env(root, tc)).stdout.splitlines()[0].strip()
    # the folder's last two names only, so the archive carries no user's path
    lines = [f"Built with {tc.tool('gcc').name}: {banner}", f"Compilers from {tc.bin.parent.name}/{tc.bin.name}", "",
             "MSYS2 packages (pacman -Q):"]
    for desc in sorted((root / "var" / "lib" / "pacman" / "local").glob("mingw-w64-x86_64-*/desc")):
        fields = desc.read_text(encoding="utf-8").splitlines()
        name, version = fields[fields.index("%NAME%") + 1], fields[fields.index("%VERSION%") + 1]
        if name in TOOLCHAIN_PACKAGES:
            lines.append(f"{name} {version}")
    return "\n".join(lines) + "\n"


def collect_licenses(vlc: Path, freetype_tar: Path, root: Path, out: Path) -> None:
    dest = out / "licenses"
    # the installer packs every file here, so one left by an older build would ship again
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    shares = root / "mingw64" / "share" / "licenses"
    shutil.copyfile(vlc / "COPYING", dest / "Nocturne-engine-GPL-2.0.txt")
    # FreeType is dual-licensed; the engine is GPL 2, so it takes FreeType's GPL 2 option (the FTL isn't
    # GPL 2 compatible). LICENSE.TXT states the choice; the GPL 2 text is the engine's own.
    (dest / "FreeType-LICENSE.txt").write_bytes(read_member(freetype_tar, "/LICENSE.TXT"))
    shutil.copyfile(shares / "fribidi" / "COPYING", dest / "GNU-FriBidi-LGPL-2.1.txt")
    shutil.copyfile(shares / "winpthreads" / "COPYING", dest / "winpthreads-COPYING.txt")
    shutil.copyfile(shares / "crt" / "COPYING.MinGW-w64-runtime.txt", dest / "mingw-w64-runtime-COPYING.txt")


def source_archive(vlc: Path, tarballs: list[Path], out_dir: Path, toolchain: str) -> Path:
    """The patched VLC files, the engine folder, this script, the FreeType and FriBidi tarballs, and the
    toolchain versions the DLL was built with."""
    def anonymous(info: tarfile.TarInfo) -> tarfile.TarInfo:
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        return info

    out = out_dir / "engine-source.tar.xz"
    base = "nocturne-engine-source"
    # GPL 2 section 2(a): say which files were changed and where the dated changes are
    patch = (ENGINE / "nocturne-engine.patch").read_text(encoding="utf-8")
    changed = sorted({line.split(" b/", 1)[1] for line in patch.splitlines() if line.startswith("diff --git a/")})
    notice = "\n".join(
        [f"The Nocturne project changed these files of VLC {VLC_VERSION}. Every change is in",
         "engine/nocturne-engine.patch, and CHANGELOG.md dates the releases that made them.", ""]
        + [f"vlc-{VLC_VERSION}/modules/gui/skins2/{f}" for f in changed]) + "\n"
    info = anonymous(tarfile.TarInfo(f"{base}/CHANGES.txt"))
    info.size, info.mtime = len(notice.encode("utf-8")), int((ENGINE / "nocturne-engine.patch").stat().st_mtime)

    tool_info = anonymous(tarfile.TarInfo(f"{base}/TOOLCHAIN.txt"))
    tool_info.size, tool_info.mtime = len(toolchain.encode("utf-8")), info.mtime

    with tarfile.open(out, "w:xz") as tf:
        tf.addfile(info, io.BytesIO(notice.encode("utf-8")))
        tf.addfile(tool_info, io.BytesIO(toolchain.encode("utf-8")))
        tf.add(ROOT / "CHANGELOG.md", f"{base}/CHANGELOG.md", filter=anonymous)
        tf.add(vlc, f"{base}/vlc-{VLC_VERSION}", filter=anonymous)
        tf.add(ENGINE, f"{base}/engine", filter=anonymous)
        tf.add(Path(__file__).resolve(), f"{base}/tools/build_engine.py", filter=anonymous)
        for t in tarballs:
            tf.add(t, f"{base}/downloads/{t.name}", filter=anonymous)
    return out


def build(jobs: int = 2, toolchain: str | None = None) -> Path:
    """Build everything into build/engine/out (or the --toolchain build's own folder) and return that folder."""
    root = msys_root()
    tc = find_toolchain(root, toolchain)
    vlc_tar, freetype_tar, fribidi_tar = fetch("vlc"), fetch("freetype"), fetch("fribidi")
    if tc.out.exists():
        shutil.rmtree(tc.out)
    tc.out.mkdir(parents=True)
    versions = toolchain_versions(root, tc)
    print(versions, end="")
    vlc = extract_vlc(vlc_tar, tc.work)
    apply_patch(vlc / "modules" / "gui" / "skins2", tc.work)
    freetype = build_freetype(freetype_tar, root, tc, jobs)
    implib = import_library(vlc, root, tc)
    dll = compile_and_link(vlc, freetype, implib, root, tc, jobs)
    check_dll(dll)
    collect_licenses(vlc, freetype_tar, root, tc.out)
    source_archive(vlc, [freetype_tar, fribidi_tar], tc.out, versions)
    print(f"built {dll} ({dll.stat().st_size // 1024} KB)")
    return tc.out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--jobs", type=int, default=2, help="parallel compiler processes (default 2)")
    ap.add_argument("--toolchain", help="another msvcrt mingw-w64 toolchain folder for the compilers")
    args = ap.parse_args()
    build(max(1, args.jobs), args.toolchain)
    return 0


if __name__ == "__main__":
    sys.exit(main())
