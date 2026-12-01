"""Lucrarea B (B1-B4): magic bytes, strings, EXIF/GPS, file carving.
Rulare din radacina depozitului:  python arsenal/forensics/forensics.py
"""
import re
import zipfile
from pathlib import Path

from PIL import Image
from PIL.ExifTags import GPSTAGS, TAGS

SEMNATURI = [
    (b"%PDF", "pdf"),
    (b"\x89PNG", "png"),
    (b"\xff\xd8", "jpeg"),
    (b"PK\x03\x04", "zip/docx"),
    (b"GIF8", "gif"),
]


# ---------- B1: tipul real, nu extensia ----------
def tip_real(cale):
    with open(cale, "rb") as f:
        cap = f.read(8)
    for semnatura, nume in SEMNATURI:
        if cap.startswith(semnatura):
            return nume
    return cap.hex()


# ---------- B2: strings ----------
def strings(cale, minim=4):
    date = Path(cale).read_bytes()
    return [m.decode() for m in re.findall(rb"[ -~]{%d,}" % minim, date)]


# ---------- B3: EXIF si GPS ----------
def _zecimal(dms, ref):
    grade, minute, secunde = (float(x) for x in dms)
    val = grade + minute / 60 + secunde / 3600
    return -val if ref in ("S", "W") else val


def exif_gps(cale):
    """Intoarce (metadate: dict nume->valoare, gps: (lat, lon) sau None)."""
    exif = Image.open(cale).getexif()
    meta = {}
    for tag_id, val in exif.items():
        if tag_id == 34853:      # GPSInfo: il tratam separat
            continue
        meta[TAGS.get(tag_id, tag_id)] = val
    meta.update({TAGS.get(i, i): v for i, v in exif.get_ifd(0x8769).items()})  # Exif IFD
    gps_raw = exif.get_ifd(34853)
    gps = {GPSTAGS.get(i, i): v for i, v in gps_raw.items()}
    if "GPSLatitude" in gps and "GPSLongitude" in gps:
        lat = _zecimal(gps["GPSLatitude"], gps.get("GPSLatitudeRef", "N"))
        lon = _zecimal(gps["GPSLongitude"], gps.get("GPSLongitudeRef", "E"))
        return meta, gps, (lat, lon)
    return meta, gps, None


# ---------- B4: file carving ----------
def carve_zip(cale, iesire="gasit.zip"):
    """Cauta semnatura ZIP DUPA sfarsitul PNG-ului (IEND), ca sa evitam o potrivire
    intamplatoare in datele comprimate. Intoarce pozitia sau -1."""
    date = Path(cale).read_bytes()
    start = date.find(b"IEND")
    i = date.find(b"PK\x03\x04", start if start != -1 else 0)
    if i != -1:
        Path(iesire).write_bytes(date[i:])
    return i


def main():
    print("== B1: magic bytes ==")
    for f in ["foto.jpg", "ascuns.png", "mesaj.txt", "xor.bin", "challenge.bin"]:
        print(f"{f:15} -> {tip_real('probe/' + f)}")

    print("\n== B2: strings din ascuns.png (indicii) ==")
    for s in strings("probe/ascuns.png"):
        if len(s) >= 8 and ("secret" in s or "Comment" in s or "cauta" in s or ".txt" in s):
            print(" ", s)

    print("\n== B3: EXIF si GPS din foto.jpg ==")
    meta, gps, coord = exif_gps("probe/foto.jpg")
    for k, v in meta.items():
        print(f"  {k} = {v}")
    for k, v in gps.items():
        print(f"  GPS {k} = {v}")
    if coord:
        print(f"  coordonate zecimale: {coord[0]:.6f}, {coord[1]:.6f}")
        print(f"  harta: https://www.openstreetmap.org/?mlat={coord[0]:.6f}&mlon={coord[1]:.6f}")

    print("\n== B4: file carving din ascuns.png ==")
    i = carve_zip("probe/ascuns.png", "gasit.zip")
    if i != -1:
        print("arhiva extrasa de la octetul", i)
        with zipfile.ZipFile("gasit.zip") as z:
            for nume in z.namelist():
                print(" fisier in arhiva:", nume)
                print(" continut:", z.read(nume).decode().strip())
    else:
        print("nu s-a gasit nicio arhiva")


if __name__ == "__main__":
    main()
