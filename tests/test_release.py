import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import release  # noqa: E402


def _iscc():
    try:
        return release.find_iscc()
    except SystemExit:
        return None


@pytest.mark.skipif(_iscc() is None, reason="Inno Setup isn't installed")
def test_the_real_iscc_reports_a_three_part_version():
    version = release.iscc_version(_iscc())
    assert version is not None and len(version) == 3
    assert version >= release.MIN_INNO  # the installer itself refuses older compilers with #error


def test_iscc_lookup_prefers_the_variable_then_inno_7_over_6(monkeypatch, tmp_path):
    for major in ("6", "7"):
        (tmp_path / "Programs" / f"Inno Setup {major}").mkdir(parents=True)
        (tmp_path / "Programs" / f"Inno Setup {major}" / "ISCC.exe").write_bytes(b"")
    for var in ("ProgramFiles(x86)", "ProgramFiles", "ISCC"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(release.shutil, "which", lambda name: None)
    assert release.find_iscc() == tmp_path / "Programs" / "Inno Setup 7" / "ISCC.exe"
    mine = tmp_path / "mine" / "ISCC.exe"
    mine.parent.mkdir()
    mine.write_bytes(b"")
    monkeypatch.setenv("ISCC", str(mine))
    assert release.find_iscc() == mine


def test_an_old_inno_setup_is_refused_before_anything_is_built(monkeypatch, tmp_path):
    fake = tmp_path / "ISCC.exe"
    fake.write_bytes(b"")
    monkeypatch.setattr(release, "find_iscc", lambda: fake)
    monkeypatch.setattr(release, "iscc_version", lambda iscc: (6, 6, 0))
    monkeypatch.setattr(release.build_engine, "build", lambda *a: pytest.fail("built before the check"))
    with pytest.raises(SystemExit, match="6.6.0"):
        release.main([])


def test_toolchain_and_jobs_reach_the_engine_build(monkeypatch, tmp_path):
    monkeypatch.setattr(release, "checked_iscc", lambda: tmp_path / "ISCC.exe")
    seen = {}

    def fake_build(jobs, toolchain):
        seen.update(jobs=jobs, toolchain=toolchain)
        raise SystemExit("stop before dist is touched")

    monkeypatch.setattr(release.build_engine, "build", fake_build)
    with pytest.raises(SystemExit, match="stop"):
        release.main(["--toolchain", "C:/llvm-mingw", "--jobs", "4"])
    assert seen == {"jobs": 4, "toolchain": "C:/llvm-mingw"}
    with pytest.raises(SystemExit, match="stop"):
        release.main([])
    assert seen == {"jobs": 2, "toolchain": None}  # no arguments builds exactly as before
