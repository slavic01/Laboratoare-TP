"""Optional: probe/challenge.bin = base64 peste un XOR cu cheie de un octet + un SHA-256 de verificat.
Rulare:  python arsenal/forensics/challenge.py
"""
import base64
import hashlib

from arsenal.forensics.decode import xor_brut


def rezolva(cale="probe/challenge.bin"):
    linie_date, hash_asteptat = open(cale).read().split()
    octeti = base64.b64decode(linie_date)                     # pasul 1: scoatem encodingul
    for k, text, _ in xor_brut(octeti):                       # pasul 2: spargem XOR-ul
        if hashlib.sha256(text.encode()).hexdigest() == hash_asteptat:   # pasul 3: verificam hash-ul
            return k, text
    return None, None


if __name__ == "__main__":
    k, text = rezolva()
    print("cheie XOR:", k, f"(0x{k:02x})" if k is not None else "")
    print("text:", text)
    print("hash SHA-256 verificat: DA" if text else "hash SHA-256 verificat: NU")
