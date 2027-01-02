import ctypes
import sys
from pathlib import Path

import pytest

from nocturne import __version__

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_engine  # noqa: E402

SYSTEM32 = Path(r"C:\Windows\System32")
BUILT = build_engine.WORK / "out" / build_engine.DLL_NAME


@pytest.mark.skipif(not (SYSTEM32 / "version.dll").is_file(), reason="needs Windows")
def test_pe_reader_reads_a_windows_dll_and_check_dll_rejects_it():
    imports, exports = build_engine.pe_imports_exports(SYSTEM32 / "version.dll")
    assert {"GetFileVersionInfoW", "VerQueryValueW"} <= exports
    assert imports and all(name == name.lower() and name.endswith(".dll") for name in imports)
    with pytest.raises(SystemExit):  # Windows' own DLLs are no VLC plugin
        build_engine.check_dll(SYSTEM32 / "version.dll")


@pytest.mark.skipif(not BUILT.is_file(), reason="the engine hasn't been built")
def test_check_dll_passes_the_built_engine():
    imports, exports = build_engine.pe_imports_exports(BUILT)
    assert "libvlccore.dll" in imports and "vlc_entry__3_0_0f" in exports
    build_engine.check_dll(BUILT)


@pytest.mark.skipif(not BUILT.is_file(), reason="the engine hasn't been built")
def test_built_engine_carries_the_nocturne_version_and_license():
    # what Windows shows in the DLL's Properties > Details
    ver = ctypes.WinDLL("version")
    size = ver.GetFileVersionInfoSizeW(str(BUILT), None)
    assert size, "no version resource"
    data = ctypes.create_string_buffer(size)
    assert ver.GetFileVersionInfoW(str(BUILT), 0, size, data)

    def value(name):
        ptr, length = ctypes.c_void_p(), ctypes.c_uint()
        assert ver.VerQueryValueW(data, rf"\StringFileInfo\040904B0\{name}", ctypes.byref(ptr), ctypes.byref(length))
        return ctypes.wstring_at(ptr.value, length.value).rstrip("\0")

    assert value("FileVersion") == value("ProductVersion") == __version__
    assert "GNU General Public License" in value("LegalCopyright")


def test_alternate_toolchain_finds_build_tools_without_msys2(tmp_path, monkeypatch):
    folder = tmp_path / "llvm-mingw"
    tools = tmp_path / "build tools"
    for directory, names in ((folder / "bin", ("gcc", "g++", "dlltool", "ar", "windres")),
                             (tools, ("cmake", "ninja"))):
        directory.mkdir(parents=True)
        for name in names:
            (directory / f"{name}.exe").touch(mode=0o755)
    monkeypatch.setenv("PATH", str(tools))
    tc = build_engine.find_toolchain(tmp_path / "missing", str(folder))
    assert tc.tool("ar") == folder / "bin" / "ar.exe"
    assert (tc.cmake, tc.ninja) == (tools / "cmake.exe", tools / "ninja.exe")
    # pointed at the bin folder itself, it still builds into the toolchain's own folder
    assert build_engine.find_toolchain(tmp_path / "missing", str(folder / "bin")).work == tc.work


def test_arm64_build_uses_the_aarch64_tools_its_own_folder_and_an_x64_host_compiler(tmp_path, monkeypatch):
    folder = tmp_path / "llvm-mingw-ucrt"
    (folder / "bin").mkdir(parents=True)
    names = [f"aarch64-w64-mingw32-{n}" for n in ("gcc", "g++", "dlltool", "ar", "windres")]
    for name in names + ["x86_64-w64-mingw32-gcc", "gcc", "cmake", "ninja"]:  # gcc.exe's target isn't fixed
        (folder / "bin" / f"{name}.exe").touch(mode=0o755)
    monkeypatch.setenv("PATH", str(folder / "bin"))
    tc = build_engine.find_toolchain(tmp_path / "missing", str(folder), "arm64")
    assert tc.tool("windres") == folder / "bin" / "aarch64-w64-mingw32-windres.exe"
    assert tc.host_tool("gcc") == folder / "bin" / "x86_64-w64-mingw32-gcc.exe"  # FriBidi's generators run here
    assert tc.work.name == "engine-llvm-mingw-ucrt-arm64" and tc.triple == "aarch64-w64-mingw32"
    with pytest.raises(SystemExit, match="ucrt"):  # MSYS2's mingw64 can't build for ARM64
        build_engine.find_toolchain(tmp_path / "missing", None, "arm64")


@pytest.mark.skipif(not BUILT.is_file(), reason="the engine hasn't been built")
def test_check_dll_refuses_the_x64_engine_as_an_arm64_one():
    assert build_engine.pe_machine(BUILT) == 0x8664
    with pytest.raises(SystemExit, match="machine type 0x8664"):
        build_engine.check_dll(BUILT, "arm64")
