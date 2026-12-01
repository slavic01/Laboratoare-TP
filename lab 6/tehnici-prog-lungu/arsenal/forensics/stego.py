"""Lucrarea B (B5-B6): steganografie LSB.
  python arsenal/forensics/stego.py ascunde  probe/foto.jpg "FLAG{ascuns_in_pixeli}" stego.png
  python arsenal/forensics/stego.py dezvaluie stego.png
Fara argumente face demonstratia completa (ascunde apoi dezvaluie).
"""
import sys

from PIL import Image


def ascunde(gazda, mesaj, iesire="stego.png"):
    """Scrie mesajul (bytes) + un octet 0 de final in bitul cel mai putin semnificativ
    al canalelor R, G, B, pixel dupa pixel."""
    img = Image.open(gazda).convert("RGB")
    canale = bytearray(img.tobytes())          # R,G,B,R,G,B,... (compatibil cu orice Pillow)
    biti = "".join(f"{x:08b}" for x in mesaj + b"\x00")
    if len(biti) > len(canale):
        raise ValueError("mesajul nu incape in imagine")
    for i, bit in enumerate(biti):
        canale[i] = (canale[i] & ~1) | int(bit)
    Image.frombytes("RGB", img.size, bytes(canale)).save(iesire, "PNG")        # PNG = fara pierdere; JPG ar distruge bitii ascunsi
    return len(biti)


def dezvaluie(cale):
    """Citeste LSB-urile, grupeaza cate 8 si se opreste la primul octet 0."""
    canale = Image.open(cale).convert("RGB").tobytes()
    biti = "".join(str(c & 1) for c in canale)
    mesaj = bytearray()
    for i in range(0, len(biti) - 7, 8):
        octet = int(biti[i:i + 8], 2)
        if octet == 0:
            break
        mesaj.append(octet)
    return bytes(mesaj)


def diferenta_maxima(a, b):
    """Dovada ca imaginile arata la fel: cea mai mare diferenta pe un canal (<= 1)."""
    pa, pb = Image.open(a).convert("RGB").tobytes(), Image.open(b).convert("RGB").tobytes()
    return max(abs(x - y) for x, y in zip(pa, pb))


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "ascunde":
        n = ascunde(sys.argv[2], sys.argv[3].encode(), sys.argv[4] if len(sys.argv) > 4 else "stego.png")
        print("biti scrisi:", n)
    elif len(sys.argv) == 3 and sys.argv[1] == "dezvaluie":
        print(dezvaluie(sys.argv[2]).decode(errors="replace"))
    else:
        mesaj = b"FLAG{ascuns_in_pixeli}"
        n = ascunde("probe/foto.jpg", mesaj, "stego.png")
        print("mesaj ascuns:", mesaj.decode(), f"({n} biti scrisi)")
        print("diferenta maxima fata de original pe un canal:", diferenta_maxima("probe/foto.jpg", "stego.png"))
        print("mesaj dezvaluit:", dezvaluie("stego.png").decode())
