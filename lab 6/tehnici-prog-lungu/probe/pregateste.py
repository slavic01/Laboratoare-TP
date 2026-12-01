"""Pregateste fisierele de laborator in probe/ (versiune locala, repetabila).

Produce: mesaj.txt, xor.bin, hashuri.txt, wordlist.txt, foto.jpg, ascuns.png, challenge.bin
Rulare (din radacina depozitului):  python probe/pregateste.py
"""
import base64
import hashlib
import io
import random
import zipfile
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageDraw, PngImagePlugin
from PIL.TiffImagePlugin import IFDRational

PROBE = Path(__file__).resolve().parent

CUVINTE = """password 123456 qwerty letmein welcome admin login monkey dragon master sunshine
princess football baseball shadow superman michael jennifer hunter ranger buster soccer
hockey batman trustno1 iloveyou starwars computer freedom whatever cheese banana ginger
summer winter autumn spring chisinau moldova student parola secret python cyber forensic
stego arsenal laborator utm fcim universitate informatica securitate inginer cod linux
parola123 qwerty123 admin123 test1234 marius veaceslav diploma examen sesiune""".split()


def mesaj_straturi():
    clar = "FLAG{trei straturi desfacute}"
    s = quote(clar)                              # strat 1: URL
    s = base64.b64encode(s.encode()).decode()    # strat 2: base64
    s = s.encode().hex()                         # strat 3: hex
    (PROBE / "mesaj.txt").write_text(s + "\n")


def xor_bin():
    clar = b"FLAG{xor_cu_un_octet} - mesaj secret de laborator"
    cheie = 0x5A
    (PROBE / "xor.bin").write_bytes(bytes(b ^ cheie for b in clar))


def hashuri():
    (PROBE / "wordlist.txt").write_text("\n".join(CUVINTE) + "\n")
    linii = [
        hashlib.md5(b"dragon").hexdigest(),
        hashlib.sha1(b"iloveyou").hexdigest(),
        hashlib.sha256(b"parola123").hexdigest(),
    ]
    (PROBE / "hashuri.txt").write_text("\n".join(linii) + "\n")


def _imagine(w=320, h=240):
    rnd = random.Random(7)
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = ((x * 255) // w, (y * 255) // h, ((x + y) * 255) // (w + h))
    d = ImageDraw.Draw(img)
    for _ in range(12):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.ellipse([x, y, x + 40, y + 40], outline=(255, 255, 255))
    d.text((10, 10), "FOTO DE LABORATOR", fill=(255, 255, 255))
    return img


def _r(x):
    return IFDRational(x, 1)


def foto_exif():
    img = _imagine()
    exif = Image.Exif()
    exif[0x010F] = "LabCam"                 # Make
    exif[0x0110] = "ForensicsPhone 1"       # Model
    exif[0x0131] = "pregateste.py"          # Software
    exif[0x0132] = "2026:11:20 10:15:00"    # DateTime
    exif[0x013B] = "student-lab"            # Artist
    gps = {
        1: "N", 2: (_r(47), _r(3), _r(41)),
        3: "E", 4: (_r(28), _r(51), _r(49)),
    }
    exif[0x8825] = gps
    img.save(PROBE / "foto.jpg", "JPEG", quality=95, exif=exif)


def ascuns_png():
    img = _imagine(200, 150)
    info = PngImagePlugin.PngInfo()
    info.add_text("Comment", "nu tot ce e in poza se vede - cauta dupa sfarsitul PNG")
    buf = io.BytesIO()
    img.save(buf, "PNG", pnginfo=info)
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_STORED) as z:
        z.writestr("secret.txt", "FLAG{fisier_lipit_la_coada_png}\n")
    (PROBE / "ascuns.png").write_bytes(buf.getvalue() + zbuf.getvalue())


def challenge():
    clar = b"FLAG{challenge_rezolvat_xor_si_base64}"
    cheie = 0x37
    xored = bytes(b ^ cheie for b in clar)
    linie1 = base64.b64encode(xored).decode()
    linie2 = hashlib.sha256(clar).hexdigest()
    (PROBE / "challenge.bin").write_text(linie1 + "\n" + linie2 + "\n")


if __name__ == "__main__":
    mesaj_straturi(); xor_bin(); hashuri(); foto_exif(); ascuns_png(); challenge()
    print("Fisiere create in", PROBE)
    for p in sorted(PROBE.iterdir()):
        if p.name != "pregateste.py":
            print(" -", p.name, p.stat().st_size, "octeti")
