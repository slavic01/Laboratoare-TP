import zipfile

from arsenal.forensics.forensics import carve_zip, exif_gps, strings, tip_real
from arsenal.forensics.stego import ascunde, dezvaluie, diferenta_maxima

# Aceste teste folosesc fisierele generate de: python probe/pregateste.py


def test_tip_real():
    assert tip_real("probe/foto.jpg") == "jpeg"
    assert tip_real("probe/ascuns.png") == "png"


def test_strings_gaseste_indiciu():
    assert any("secret.txt" in s for s in strings("probe/ascuns.png"))


def test_exif_gps():
    meta, gps, coord = exif_gps("probe/foto.jpg")
    assert coord is not None
    lat, lon = coord
    assert 46 < lat < 48 and 28 < lon < 29


def test_carving(tmp_path):
    out = tmp_path / "gasit.zip"
    assert carve_zip("probe/ascuns.png", str(out)) > 0
    with zipfile.ZipFile(out) as z:
        assert z.namelist() == ["secret.txt"]


def test_lsb_dus_intors(tmp_path):
    out = tmp_path / "stego.png"
    ascunde("probe/foto.jpg", b"FLAG{test}", str(out))
    assert dezvaluie(str(out)) == b"FLAG{test}"
    assert diferenta_maxima("probe/foto.jpg", str(out)) <= 1
