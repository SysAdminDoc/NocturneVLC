"""Build the Nocturne engine: VLC 3.0.24's skins2 interface with the fixes in engine/nocturne-engine.patch,
as libnocturne_plugin.dll for 64-bit VLC 3.0 on Windows (x64, or ARM64 with --arch arm64).

    py tools/build_engine.py [--jobs N] [--toolchain DIR] [--arch x64|arm64]

Needs git and, by default, MSYS2 (https://www.msys2.org) with its mingw64 toolchain:

    pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake mingw-w64-x86_64-ninja

MSYS2 is looked up in the MSYS2_ROOT environment variable, then C:\\msys64. The VLC, FreeType and FriBidi
source tarballs are downloaded once into build/engine/downloads and checked against the SHA-256 sums below.

--toolchain takes another msvcrt mingw-w64 toolchain folder, such as llvm-mingw's msvcrt build.
With CMake and Ninja on PATH it needs no MSYS2. Output goes to build/engine-<folder name>/out.

--arch arm64 builds for VideoLAN's ARM64 VLC, which uses the UCRT rather than msvcrt, so it needs
--toolchain with llvm-mingw's ucrt build (its aarch64-w64-mingw32- tools). Output goes to
build/engine-<folder name>-arm64/out.

Output in build/engine/out:
    libnocturne_plugin.dll   the plugin
    licenses/                the license texts that ship beside it
    engine-source.tar.xz     the complete source it was built from, with TOOLCHAIN.txt naming the compilers
    TOOLCHAIN.txt            that record on its own, which a release passes from the ARM64 build to the x64 one
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import io
import os
import re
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
VERSION_FILE = ROOT / "nocturne" / "__init__.py"  # Nocturne's version, which the engine carries too

VLC_VERSION = "3.0.24"
SOURCES = {
    "vlc": (f"https://download.videolan.org/pub/videolan/vlc/{VLC_VERSION}/vlc-{VLC_VERSION}.tar.xz",
            "e7cab503d1d7d5849b89d2cf0e1ee60d0ef6d012407791b644b9cfc0cc225fdf"),
    # signed by Werner Lemberg's key E306 7470 7856 409F F194 8010 BE6C 3AAC 63AD 8E3F, like 2.14.1 before it
    "freetype": ("https://download.savannah.gnu.org/releases/freetype/freetype-2.15.0.tar.xz",
                 "93cd47eb719c325107f2d3cf087d06299e944c3b48a40b55537302304dea1dd5"),
    "fribidi": ("https://github.com/fribidi/fribidi/releases/download/v1.0.18/fribidi-1.0.18.tar.xz",
                "1de5e8073d035388b71d0b2d452b1da1f8caeea8a7702997b401fe1b6250727f"),
}
VLC_FILES = {"COPYING", "compat/realpath.c", "src/libvlccore.sym"}
VLC_TREES = ("include/", "modules/gui/skins2/")
SYSTEM_LIBS = ["oleaut32", "winspool", "winmm", "shell32", "advapi32", "gdi32", "comdlg32", "ole32", "uuid",
               "comctl32", "msimg32", "user32", "kernel32"]
# every DLL the plugin may import besides its C runtime: the Windows libraries it links and libvlccore. VLC
# ships no compiler runtime, so anything else (libstdc++, libgcc, libwinpthread) would fail to load
ALLOWED_IMPORTS = ({"libvlccore.dll", "winspool.drv"}
                   | {f"{n}.dll" for n in SYSTEM_LIBS if n not in ("winspool", "uuid")})
# target triple and PE machine type of each VLC build the engine is made for
ARCHES = {"x64": ("x86_64-w64-mingw32", 0x8664), "arm64": ("aarch64-w64-mingw32", 0xAA64)}


def crt_import(name: str, arch: str) -> bool:
    """The plugin has to use its VLC's C runtime, since it frees strings libvlccore allocates. VideoLAN's x64
    VLC 3 uses msvcrt; its ARM64 build uses the UCRT (libvlccore imports the api-ms-win-crt-* sets)."""
    return name == "msvcrt.dll" if arch == "x64" else name.startswith("api-ms-win-crt-")
# the MSYS2 packages a build uses, listed in TOOLCHAIN.txt the way pacman -Q prints them
TOOLCHAIN_PACKAGES = [f"mingw-w64-x86_64-{n}" for n in ("gcc", "gcc-libs", "binutils", "crt", "headers",
                                                         "winpthreads", "libwinpthread")]
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


@dataclass(frozen=True)
class Toolchain:
    """The compilers: MSYS2's mingw64 gcc, or another msvcrt mingw-w64 toolchain given with --toolchain."""
    bin: Path
    prefix: str  # some toolchains only provide x86_64-w64-mingw32-gcc.exe and so on
    work: Path   # its own build folder, so a second toolchain never replaces the release build
    cmake: Path
    ninja: Path
    arch: str = "x64"
    host_prefix: str = ""  # the compiler for programs the build runs (FriBidi's table generators)

    def tool(self, name: str) -> Path:
        return self.bin / f"{self.prefix}{name}.exe"

    def host_tool(self, name: str) -> Path:
        return self.bin / f"{self.host_prefix}{name}.exe"

    @property
    def triple(self) -> str:
        return ARCHES[self.arch][0]

    @property
    def out(self) -> Path:
        return self.work / "out"


def work_dir(folder: str | None, arch: str = "x64") -> Path:
    """The build folder: build/engine for MSYS2, build/engine-<toolchain folder> for another toolchain, with
    -arm64 added for an ARM64 build."""
    base = Path(folder).absolute() if folder else None
    if base is not None and base.name.lower() == "bin":
        base = base.parent
    work = ROOT / "build" / f"engine-{base.name}" if base is not None else WORK
    return work.with_name(work.name + "-arm64") if arch == "arm64" else work


def find_toolchain(root: Path, folder: str | None, arch: str = "x64") -> Toolchain:
    if arch == "arm64" and not folder:
        raise SystemExit("--arch arm64 needs --toolchain with llvm-mingw's ucrt build (see engine/README.md).")
    mingw = root / "mingw64" / "bin"
    base = Path(folder).absolute() if folder else root / "mingw64"
    if folder and base.name.lower() == "bin":
        base = base.parent  # the build folder and the license lookup go by the toolchain's own folder
    bin_ = base / "bin" if not folder or (base / "bin").is_dir() else base
    work = work_dir(folder, arch)

    def build_tool(name: str) -> Path:
        # Prefer the selected toolchain, then PATH, then the original MSYS2 tools.
        path = os.pathsep.join([str(bin_), os.environ.get("PATH", ""), str(mingw)])
        exe = shutil.which(f"{name}.exe", path=path)
        if not exe:
            raise SystemExit(f"{name}.exe not found. Put it on PATH or install mingw-w64-x86_64-{name}.")
        return Path(exe).absolute()

    def has(prefix: str, names: tuple[str, ...]) -> bool:
        return all((bin_ / f"{prefix}{n}.exe").is_file() for n in names)

    hosts = [p for p in ("x86_64-w64-mingw32-", "") if has(p, ("gcc",))]
    targets = ("", "x86_64-w64-mingw32-") if arch == "x64" else (f"{ARCHES[arch][0]}-",)
    for prefix in targets:
        if has(prefix, ("gcc", "g++", "dlltool", "ar", "windres")) and hosts:
            return Toolchain(bin_, prefix, work, build_tool("cmake"), build_tool("ninja"), arch,
                             prefix if arch == "x64" else hosts[0])
    if arch != "x64":
        raise SystemExit(f"Need {targets[0]}gcc, g++, dlltool, ar and windres plus an x86_64 gcc in {bin_}. "
                         "Use llvm-mingw's ucrt build (see engine/README.md).")
    raise SystemExit(f"Need gcc, g++, dlltool, ar and windres in {bin_}. Install mingw-w64-x86_64-gcc or use "
                     "--toolchain with an msvcrt mingw-w64 toolchain (see engine/README.md).")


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


def tool_env(tc: Toolchain) -> dict:
    return dict(os.environ, PATH=os.pathsep.join([str(tc.bin), os.environ.get("PATH", "")]))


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


def build_freetype(tar_path: Path, tc: Toolchain, jobs: int) -> Path:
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
    env = tool_env(tc)
    print("building FreeType")
    # a cross build names the target, so CMake doesn't try to run what it compiles
    cross = [] if tc.arch == "x64" else [
        "-DCMAKE_SYSTEM_NAME=Windows", "-DCMAKE_SYSTEM_PROCESSOR=ARM64", f"-DCMAKE_AR={tc.tool('ar').as_posix()}",
        f"-DCMAKE_RC_COMPILER={tc.tool('windres').as_posix()}"]
    run([tc.cmake, "-S", src.as_posix(), "-B", build.as_posix(), "-G", "Ninja", *cross,
         f"-DCMAKE_MAKE_PROGRAM={tc.ninja.as_posix()}",
         "-DCMAKE_BUILD_TYPE=Release", "-DBUILD_SHARED_LIBS=OFF", f"-DCMAKE_C_COMPILER={tc.tool('gcc').as_posix()}",
         f"-DCMAKE_INSTALL_PREFIX={prefix.as_posix()}", "-DFT_DISABLE_HARFBUZZ=ON", "-DFT_DISABLE_PNG=ON",
         "-DFT_DISABLE_BZIP2=ON", "-DFT_DISABLE_BROTLI=ON", "-DFT_DISABLE_ZLIB=ON"], env=env)
    run([tc.ninja, "-C", build.as_posix(), "-j", str(jobs), "install"], env=env)
    return prefix


def build_fribidi(tar_path: Path, tc: Toolchain) -> Path:
    """Build FriBidi in its own source tree. The table generators are built for and run on this x64 host."""
    name = tar_path.name.removesuffix(".tar.xz")
    src = tc.work / name
    lib, gen = src / "lib", src / "gen.tab"
    if (lib / "libfribidi.a").is_file():
        return src
    print("building FriBidi")
    if src.exists():
        shutil.rmtree(src)
    with tarfile.open(tar_path, "r|xz") as tf:
        tf.extractall(tc.work, filter="data")

    # Configure the public header as lib/meson.build does for mingw-w64.
    version = name.removeprefix("fribidi-")
    major, minor, micro = version.split(".")
    config = (lib / "fribidi-config.h.in").read_text(encoding="utf-8")
    for key, value in {
        "configure_input": "Generated from fribidi-config.h.in", "PACKAGE": "fribidi",
        "PACKAGE_NAME": "GNU FriBidi", "PACKAGE_BUGREPORT": "https://github.com/fribidi/fribidi/issues/new",
        "FRIBIDI_VERSION": version, "FRIBIDI_MAJOR_VERSION": major, "FRIBIDI_MINOR_VERSION": minor,
        "FRIBIDI_MICRO_VERSION": micro, "FRIBIDI_INTERFACE_VERSION": "4", "SIZEOF_INT": "4",
        "FRIBIDI_MSVC_BUILD_PLACEHOLDER": "#undef FRIBIDI_BUILT_WITH_MSVC",
    }.items():
        config = config.replace(f"@{key}@", value)
    (lib / "fribidi-config.h").write_text(config, encoding="utf-8")

    env = tool_env(tc)
    cc = [tc.tool("gcc"), "-std=gnu11", "-O2", f"-I{lib}", "-DHAVE_STRINGIZE", "-DSTDC_HEADERS",
          "-DHAVE_STDLIB_H", "-DHAVE_STRING_H", "-DHAVE_STRINGS_H", "-DFRIBIDI_LIB_STATIC"]

    # gen.tab/meson.build generates the Unicode version header before compiling the six table tools.
    gen_cc = [tc.host_tool("gcc"), *cc[1:], "-I.", "-DDONT_HAVE_FRIBIDI_CONFIG_H"]

    def generate(program: str, output: str, args: list[str], *objects: str) -> None:
        exe = gen / f"{program}.exe"
        run([*gen_cc, f"{program}.c", *objects, "-o", exe], cwd=gen, env=env)
        result = run([exe, *args, program], cwd=gen, env=env)
        (lib / output).write_text(result.stdout, encoding="utf-8", newline="\n")

    generate("gen-unicode-version", "fribidi-unicode-version.h", ["unidata/ReadMe.txt", "unidata/BidiMirroring.txt"])
    run([*gen_cc, "-c", "packtab.c"], cwd=gen, env=env)
    for table, inputs in {
        "bidi-type": ["UnicodeData"],
        "joining-type": ["UnicodeData", "ArabicShaping"],
        "arabic-shaping": ["UnicodeData"],
        "mirroring": ["BidiMirroring"],
        "brackets": ["BidiBrackets", "UnicodeData"],
        "brackets-type": ["BidiBrackets"],
    }.items():
        args = ["2"] + [f"unidata/{f}.txt" for f in inputs]  # upstream table compression level
        generate(f"gen-{table}-tab", f"{table}.tab.i", args, "packtab.o")

    sources = sorted(lib.glob("fribidi*.c"))
    run([*cc, "-DFRIBIDI_BUILD", "-c", *sources], cwd=lib, env=env)
    objects = [src_file.with_suffix(".o").name for src_file in sources]
    run([tc.tool("ar"), "rcs", "libfribidi.a.part", *objects], cwd=lib, env=env)
    (lib / "libfribidi.a.part").replace(lib / "libfribidi.a")
    return src


def import_library(vlc: Path, tc: Toolchain) -> Path:
    """libvlccore's import library, from the export list in VLC's source."""
    names = [s.strip() for s in (vlc / "src" / "libvlccore.sym").read_text(encoding="utf-8").splitlines()
             if s.strip()]
    deffile = tc.work / "libvlccore.def"
    deffile.write_text("LIBRARY libvlccore.dll\nEXPORTS\n" + "".join(f"  {n}\n" for n in names),
                       encoding="ascii", newline="\n")
    implib = tc.work / "libvlccore.dll.a"
    machine = [] if tc.arch == "x64" else ["-m", "arm64"]
    run([tc.tool("dlltool"), *machine, "-d", deffile, "-l", implib, "-D", "libvlccore.dll"], env=tool_env(tc))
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


def engine_version() -> str:
    """Nocturne's version from nocturne/__init__.py, read as text so the build imports none of the skin's code."""
    m = re.search(r'^__version__ = "(\d+\.\d+\.\d+)"', VERSION_FILE.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit(f'{VERSION_FILE} has no __version__ = "X.Y.Z" line')
    return m.group(1)


def version_resource(version: str) -> str:
    """A VERSIONINFO resource, so the DLL's Properties > Details name the build and its license."""
    numbers = ",".join(version.split(".") + ["0"])
    strings = {
        "CompanyName": "SysAdminDoc",
        "FileDescription": f"Nocturne engine for VLC {VLC_VERSION} (VLC's skins2 with Windows fixes)",
        "FileVersion": version,
        "InternalName": "nocturne",
        "LegalCopyright": "Copyright (C) the VideoLAN team and SysAdminDoc. Free software under the GNU General "
                          "Public License, version 2 or later.",
        "OriginalFilename": DLL_NAME,
        "ProductName": "Nocturne for VLC",
        "ProductVersion": version,
    }
    values = "\n".join(f'      VALUE "{k}", "{v}"' for k, v in strings.items())
    return (f"1 VERSIONINFO\nFILEVERSION {numbers}\nPRODUCTVERSION {numbers}\nFILEOS 0x40004\nFILETYPE 2\n"
            f'BEGIN\n  BLOCK "StringFileInfo"\n  BEGIN\n    BLOCK "040904B0"\n    BEGIN\n{values}\n    END\n  END\n'
            f'  BLOCK "VarFileInfo"\n  BEGIN\n    VALUE "Translation", 0x409, 1200\n  END\nEND\n')


def compile_and_link(vlc: Path, freetype: Path, fribidi: Path, implib: Path, tc: Toolchain, jobs: int) -> Path:
    skins2 = vlc / "modules" / "gui" / "skins2"
    obj_dir = tc.work / "obj"
    if obj_dir.exists():
        shutil.rmtree(obj_dir)
    obj_dir.mkdir(parents=True)
    env = tool_env(tc)
    # realpath() comes from VLC's compat folder, which VLC links into every module that needs it
    srcs = skins2_sources(skins2) + [vlc / "compat" / "realpath.c"]
    version = engine_version()
    flags = ["-O2", "-g0", "-mms-bitfields", "-fno-strict-aliasing", "-Wno-deprecated-declarations",
             "-DHAVE_CONFIG_H", "-D__PLUGIN__", '-DMODULE_STRING="nocturne"', f'-DNOCTURNE_VERSION="{version}"',
             "-DWIN32_SKINS",
             "-U_OFF_T_", "-U_off_t", f"-I{ENGINE}", f"-I{vlc / 'include'}",
             f"-I{freetype / 'include' / 'freetype2'}", f"-I{fribidi / 'lib'}"]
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
    rc = obj_dir / "version.rc"
    rc.write_bytes(version_resource(version).encode("ascii"))
    objs.append(obj_dir / "version.o")
    run([tc.tool("windres"), "-O", "coff", "-i", rc, "-o", objs[-1]], env=env)

    dll = tc.out / DLL_NAME
    # -static keeps libstdc++, libgcc and winpthreads (llvm-mingw: libc++, libunwind and compiler-rt) inside
    # the DLL; the Windows libraries are import archives, so those still resolve to the system DLLs
    run([tc.tool("g++"), "-shared", "-static", "-s", "-o", dll, *objs, implib,
         freetype / "lib" / "libfreetype.a", fribidi / "lib" / "libfribidi.a",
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


def pe_machine(path: Path) -> int:
    """The machine type in a PE file's header: 0x8664 for x64, 0xAA64 for ARM64."""
    with open(path, "rb") as f:
        head = f.read(4096)
    pe = struct.unpack_from("<I", head, 0x3C)[0]
    return struct.unpack_from("<H", head, pe + 4)[0]


def check_dll(dll: Path, arch: str = "x64") -> None:
    """VLC loads only a plugin built for its own machine type with its 3.0 entry point, and has no compiler
    runtime DLLs to lend."""
    machine = pe_machine(dll)
    if machine != ARCHES[arch][1]:
        raise SystemExit(f"{dll.name} is built for machine type {machine:#06x}, not {arch} ({ARCHES[arch][1]:#06x})")
    imports, exports = pe_imports_exports(dll)
    stray = {i for i in imports - ALLOWED_IMPORTS if not crt_import(i, arch)}
    if stray:
        hint = " (ARM64 VLC uses the UCRT: build with llvm-mingw's ucrt release)" if arch == "arm64" else ""
        raise SystemExit(f"{dll.name} imports {', '.join(sorted(stray))}, which VLC and Windows don't provide{hint}")
    if "libvlccore.dll" not in imports or "vlc_entry__3_0_0f" not in exports:
        raise SystemExit(f"{dll.name} is not a VLC 3.0 plugin (no libvlccore import or vlc_entry__3_0_0f)")


def toolchain_versions(root: Path, tc: Toolchain) -> str:
    """Record the tools in use, including pacman versions only for tools from MSYS2."""
    env = tool_env(tc)
    lines = []
    for exe in (tc.tool("gcc"), tc.tool("g++"), tc.cmake, tc.ninja):
        banner = run([exe, "--version"], env=env).stdout.splitlines()[0].strip()
        lines.append(f"Built with {exe.name}: {banner}")
    # the folder's last two names only, so the archive carries no user's path
    lines.append(f"Compilers from {tc.bin.parent.name}/{tc.bin.name}, target {tc.triple}")
    mingw = root / "mingw64" / "bin"
    packages = set(TOOLCHAIN_PACKAGES) if tc.bin == mingw else set()
    packages.update(f"mingw-w64-x86_64-{exe.stem}" for exe in (tc.cmake, tc.ninja) if exe.parent == mingw)
    if not packages:
        return "\n".join(lines) + "\n"
    lines.extend(["", "MSYS2 packages (pacman -Q):"])
    for desc in sorted((root / "var" / "lib" / "pacman" / "local").glob("mingw-w64-x86_64-*/desc")):
        fields = desc.read_text(encoding="utf-8").splitlines()
        name, version = fields[fields.index("%NAME%") + 1], fields[fields.index("%VERSION%") + 1]
        if name in packages:
            lines.append(f"{name} {version}")
    return "\n".join(lines) + "\n"


def collect_licenses(vlc: Path, freetype_tar: Path, fribidi: Path, tc: Toolchain) -> None:
    dest = tc.out / "licenses"
    # the installer packs every file here, so one left by an older build would ship again
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    shutil.copyfile(vlc / "COPYING", dest / "Nocturne-engine-GPL-2.0.txt")
    # FreeType is dual-licensed; the engine is GPL 2, so it takes FreeType's GPL 2 option (the FTL isn't
    # GPL 2 compatible). LICENSE.TXT states the choice; the GPL 2 text is the engine's own.
    (dest / "FreeType-LICENSE.txt").write_bytes(read_member(freetype_tar, "/LICENSE.TXT"))
    shutil.copyfile(fribidi / "COPYING", dest / "GNU-FriBidi-LGPL-2.1.txt")
    # llvm-mingw puts runtime licenses in each target's sysroot. MSYS2 groups them by package.
    share = tc.bin.parent / tc.triple / "share" / "mingw32"
    if (share / "COPYING.winpthreads.txt").is_file():
        pthreads, crt = share / "COPYING.winpthreads.txt", share / "COPYING.MinGW-w64-runtime.txt"
    else:
        licenses = tc.bin.parent / "share" / "licenses"
        pthreads = licenses / "winpthreads" / "COPYING"
        crt = licenses / "crt" / "COPYING.MinGW-w64-runtime.txt"
    shutil.copyfile(pthreads, dest / "winpthreads-COPYING.txt")
    shutil.copyfile(crt, dest / "mingw-w64-runtime-COPYING.txt")


def source_archive(vlc: Path, tarballs: list[Path], out_dir: Path, toolchain: str) -> Path:
    """The patched VLC files, the engine folder, this script and the version file it reads, the FreeType and
    FriBidi tarballs, and the toolchain versions the DLL was built with."""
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
        tf.add(VERSION_FILE, f"{base}/nocturne/__init__.py", filter=anonymous)  # the version the DLL carries
        for t in tarballs:
            tf.add(t, f"{base}/downloads/{t.name}", filter=anonymous)
    return out


def build(jobs: int = 2, toolchain: str | None = None, arch: str = "x64", also_built_with: str = "") -> Path:
    """Build everything into build/engine/out (or the --toolchain build's own folder) and return that folder.
    The toolchain record (TOOLCHAIN.txt, in the folder and the source archive) gets also_built_with appended,
    so one source archive can name the compilers of every DLL the installer ships."""
    if not shutil.which("git"):
        raise SystemExit("git not found on PATH (the build applies the engine patch with git apply).")
    root = Path(os.environ.get("MSYS2_ROOT") or "C:/msys64").absolute()
    tc = find_toolchain(root, toolchain, arch)
    vlc_tar, freetype_tar, fribidi_tar = fetch("vlc"), fetch("freetype"), fetch("fribidi")
    if tc.out.exists():
        shutil.rmtree(tc.out)
    tc.out.mkdir(parents=True)
    versions = toolchain_versions(root, tc) + (f"\n{also_built_with}" if also_built_with else "")
    print(versions, end="")
    (tc.out / "TOOLCHAIN.txt").write_bytes(versions.encode("utf-8"))
    vlc = extract_vlc(vlc_tar, tc.work)
    apply_patch(vlc / "modules" / "gui" / "skins2", tc.work)
    freetype = build_freetype(freetype_tar, tc, jobs)
    fribidi = build_fribidi(fribidi_tar, tc)
    implib = import_library(vlc, tc)
    dll = compile_and_link(vlc, freetype, fribidi, implib, tc, jobs)
    check_dll(dll, tc.arch)
    collect_licenses(vlc, freetype_tar, fribidi, tc)
    source_archive(vlc, [freetype_tar, fribidi_tar], tc.out, versions)
    print(f"built {dll} ({dll.stat().st_size // 1024} KB)")
    return tc.out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--jobs", type=int, default=2, help="parallel compiler processes (default 2)")
    ap.add_argument("--toolchain", help="another msvcrt mingw-w64 toolchain folder for the compilers "
                                        "(for --arch arm64, llvm-mingw's ucrt build)")
    ap.add_argument("--arch", choices=sorted(ARCHES), default="x64", help="the VLC build to make it for (default x64)")
    args = ap.parse_args()
    build(max(1, args.jobs), args.toolchain, args.arch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
