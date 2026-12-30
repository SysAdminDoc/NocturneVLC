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
