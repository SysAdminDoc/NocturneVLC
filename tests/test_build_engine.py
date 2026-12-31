import sys
from pathlib import Path

import pytest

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


def test_alternate_toolchain_finds_build_tools_without_msys2(tmp_path, monkeypatch):
    folder = tmp_path / "llvm-mingw"
    tools = tmp_path / "build tools"
    for directory, names in ((folder / "bin", ("gcc", "g++", "dlltool", "ar")), (tools, ("cmake", "ninja"))):
        directory.mkdir(parents=True)
        for name in names:
            (directory / f"{name}.exe").touch(mode=0o755)
    monkeypatch.setenv("PATH", str(tools))
    tc = build_engine.find_toolchain(tmp_path / "missing", str(folder))
    assert tc.tool("ar") == folder / "bin" / "ar.exe"
    assert (tc.cmake, tc.ninja) == (tools / "cmake.exe", tools / "ninja.exe")
    # pointed at the bin folder itself, it still builds into the toolchain's own folder
    assert build_engine.find_toolchain(tmp_path / "missing", str(folder / "bin")).work == tc.work
