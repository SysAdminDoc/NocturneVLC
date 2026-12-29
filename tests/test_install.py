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
