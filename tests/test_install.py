from pathlib import Path

from nocturne.install import set_skin


def test_set_skin_edits_vlcrc_and_keeps_a_backup(tmp_path):
    rc = tmp_path / "vlcrc"
    original = b"[core]\r\n#intf=\r\n#media-library=0\r\n[skins2]\r\n#skins2-last=\r\n"
    rc.write_bytes(original)
    skin = Path(r"C:\Users\x\AppData\Roaming\vlc\skins\Nocturne.vlt")
    set_skin(rc, skin)
    lines = rc.read_bytes().split(b"\r\n")
    assert b"intf=skins2,any" in lines
    assert b"skins2-last=" + str(skin).encode() in lines
    assert b"#media-library=0" in lines  # nothing else changes
    assert (tmp_path / "vlcrc.before-nocturne").read_bytes() == original
    set_skin(rc, skin)  # a second run keeps the first backup
    assert (tmp_path / "vlcrc.before-nocturne").read_bytes() == original


def test_set_skin_adds_missing_keys_on_whole_lines(tmp_path):
    # VLC drops the last character of each line as its newline, so added keys must end with one
    rc = tmp_path / "vlcrc"
    rc.write_bytes(b"\xef\xbb\xbf###\n[core]\n#volume=256\n")
    set_skin(rc, Path(r"C:\vlc\skins\Nocturne.vlt"))
    data = rc.read_bytes()
    assert data == b"\xef\xbb\xbf###\n[core]\n#volume=256\nintf=skins2,any\nskins2-last=C:\\vlc\\skins\\Nocturne.vlt\n"


def test_set_skin_edits_the_assignment_vlc_reads(tmp_path):
    # VLC keeps the last active line of a key and ignores comments; the last line has no newline
    rc = tmp_path / "vlcrc"
    rc.write_bytes(b"#intf=\nintf=qt\n#skins2-last=\nskins2-last=C:\\Skins\\Other.vlt")
    set_skin(rc, Path(r"C:\vlc\skins\Nocturne.vlt"))
    assert rc.read_bytes() == (b"#intf=\nintf=skins2,any\n#skins2-last=\n"
                               b"skins2-last=C:\\vlc\\skins\\Nocturne.vlt\n")


def test_set_skin_keeps_lines_in_a_mixed_line_ending_file(tmp_path):
    # one CRLF line made the old code split on CRLF, so the last intf line swallowed the next setting
    rc = tmp_path / "vlcrc"
    rc.write_bytes(b"#intf=\r\nskins2-last=C:\\Other.vlt\r\nintf=qt\nshort-jump-size=37\n")
    set_skin(rc, Path(r"C:\vlc\skins\Nocturne.vlt"))
    assert rc.read_bytes() == (b"#intf=\r\nskins2-last=C:\\vlc\\skins\\Nocturne.vlt\r\nintf=skins2,any\n"
                               b"short-jump-size=37\n")


def test_install_puts_every_size_in_the_nocturne_folder_and_picks_one(tmp_path, monkeypatch):
    # the engine loads Nocturne-<percent>.vlt next to the current file when VLC moves to another monitor
    import nocturne.install as inst
    monkeypatch.setattr(inst, "vlc_dir", lambda: tmp_path)
    monkeypatch.setattr(inst, "vlc_running", lambda: False)
    (tmp_path / "skins").mkdir()
    (tmp_path / "skins" / "Nocturne.vlt").write_bytes(b"old single size")
    builds = {}
    for s in (1.0, 1.25, 1.5):
        builds[s] = tmp_path / f"Nocturne-Light-{round(s * 100)}.vlt"
        builds[s].write_bytes(f"build {s}".encode())
    target = inst.install(builds, 1.25)
    folder = tmp_path / "skins" / "Nocturne"
    assert target == folder / "Nocturne-125.vlt"
    assert sorted(p.name for p in folder.iterdir()) == ["Nocturne-100.vlt", "Nocturne-125.vlt", "Nocturne-150.vlt"]
    assert (folder / "Nocturne-150.vlt").read_bytes() == b"build 1.5"
    assert b"skins2-last=" + str(target).encode() in (tmp_path / "vlcrc").read_bytes()
    assert not (tmp_path / "skins" / "Nocturne.vlt").exists()
