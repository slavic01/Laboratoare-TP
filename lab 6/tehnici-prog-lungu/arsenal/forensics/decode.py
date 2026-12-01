"""Decoder universal (Lucrarea A): recunoaste si desface straturi de codare,
sparge XOR cu cheie de un octet si hash-uri de parole prin dictionar.

Exemple (din radacina depozitului):
  python arsenal/forensics/decode.py "U2FsdXQ="
  python arsenal/forensics/decode.py probe/mesaj.txt --fisier
  python arsenal/forensics/decode.py probe/xor.bin --fisier --xor
  python arsenal/forensics/decode.py probe/hashuri.txt --fisier --hash
"""
import argparse
import base64
import binascii
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

FISA = Path(__file__).resolve().parent / "fisa.json"
HASH_DUPA_LUNGIME = {32: "md5", 40: "sha1", 56: "sha224", 64: "sha256", 128: "sha512"}


# ---------- A1: text si octeti ----------
def text_si_octeti(s="Salut"):
    b = s.encode()
    return b, b[0], b.hex(), bytes.fromhex(b.hex())


# ---------- A2: recunoasterea stratului ----------
def ghici_strat(s):
    s = s.strip()
    if re.search(r"%[0-9A-Fa-f]{2}", s):
        return "url"
    if re.fullmatch(r"[0-9a-fA-F]+", s) and len(s) % 2 == 0:
        return "hex"
    if re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s) and len(s) % 4 == 0:
        return "base64"
    return "necunoscut"


# ---------- A3: desfacerea unui strat ----------
def desfa(s):
    s = s.strip()
    strat = ghici_strat(s)
    try:
        if strat == "base64":
            return strat, base64.b64decode(s, validate=True)
        if strat == "hex":
            return strat, bytes.fromhex(s)
        if strat == "url":
            return strat, unquote(s).encode()
    except (binascii.Error, ValueError):
        pass
    return "necunoscut", s.encode()


# ---------- A4: straturi multiple ----------
def citibil(b):
    return len(b) > 0 and all(32 <= c < 127 for c in b)


def desfa_straturi(val, maxim=8):
    """Desface straturi pana cand nu mai recunoaste nimic. Intoarce (lista_straturi, octeti).

    Un sir imprimabil care se 'decodeaza' in zgomot binar dupa ce a fost deja desfacut
    cel putin un strat este considerat fals pozitiv (ex. 'SYWY' arata ca base64) si ne oprim.
    """
    if isinstance(val, bytes):
        val = val.decode("latin1")
    straturi, curent = [], val.strip().encode()
    for _ in range(maxim):
        text = curent.decode("latin1")
        strat, nou = desfa(text)
        if strat == "necunoscut":
            break
        if straturi and citibil(curent) and not citibil(nou):
            break
        straturi.append(strat)
        curent = nou
        if not citibil(curent):
            break  # payload binar: nu mai e text de desfacut
    return straturi, curent


# ---------- A5: XOR cu cheie de un octet ----------
def scor_text(t):
    """Cat de 'natural' e un text: litere si spatii conteaza intreg, cifrele si punctuatia
    uzuala jumatate, simbolurile ciudate zero. Textul corect iese in frunte."""
    if not t:
        return 0.0
    total = 0.0
    for c in t:
        if c.isalpha() or c == " ":
            total += 1
        elif c.isdigit() or c in "_{}-.,:;!?'()":
            total += 0.5
    return total / len(t)


def xor_brut(date):
    """Incearca toate cele 256 de chei. Pastreaza rezultatele imprimabile (citibil) si le
    ordoneaza dupa scor: multe chei vecine dau tot caractere imprimabile, dar doar cheia
    corecta da text natural. Intoarce lista (cheie, text, scor), cea mai buna prima."""
    gasite = []
    for k in range(256):
        clar = bytes(b ^ k for b in date)
        if citibil(clar):
            t = clar.decode()
            gasite.append((k, t, scor_text(t)))
    gasite.sort(key=lambda x: x[2], reverse=True)
    return gasite


# ---------- A6: hash prin dictionar ----------
def algoritm_hash(h):
    return HASH_DUPA_LUNGIME.get(len(h.strip()))


def sparge_hash(tinta, wordlist="probe/wordlist.txt"):
    tinta = tinta.strip().lower()
    alg = algoritm_hash(tinta)
    if alg is None:
        return None, None
    with open(wordlist, encoding="latin1") as f:
        for cuv in f:
            cuv = cuv.strip()
            if hashlib.new(alg, cuv.encode()).hexdigest() == tinta:
                return alg, cuv
    return alg, None


# ---------- A7: linia de comanda + fisa JSON ----------
def main():
    p = argparse.ArgumentParser(description="Decoder universal pentru forensics")
    p.add_argument("intrare")                          # sir sau cale
    p.add_argument("--fisier", action="store_true")    # intrarea e o cale
    p.add_argument("--xor", action="store_true", help="sparge XOR cu cheie de un octet")
    p.add_argument("--hash", action="store_true", help="sparge hash-urile (cate unul pe linie)")
    p.add_argument("--wordlist", default="probe/wordlist.txt")
    a = p.parse_args()

    if a.xor:
        date = Path(a.intrare).read_bytes() if a.fisier else a.intrare.encode()
        rez = xor_brut(date)
        print(f"{len(rez)} chei dau text imprimabil; cea mai probabila:")
        for k, t, sc in rez[:3]:
            print(f"cheie: {k} (0x{k:02x})  scor {sc:.2f}  ->  {t}")
        fisa = {"strat": "xor", "rezultat": rez[0][1] if rez else None,
                "cheie": rez[0][0] if rez else None}
    elif a.hash:
        linii = Path(a.intrare).read_text().split() if a.fisier else [a.intrare]
        rezultate = []
        for h in linii:
            alg, parola = sparge_hash(h, a.wordlist)
            print(f"{h}  [{alg}]  ->  {parola if parola else 'negasit'}")
            rezultate.append({"hash": h, "algoritm": alg, "parola": parola})
        fisa = {"strat": "hash", "rezultat": rezultate}
    else:
        val = Path(a.intrare).read_bytes().decode("latin1") if a.fisier else a.intrare
        straturi, b = desfa_straturi(val)
        text = b.decode() if citibil(b) else b.hex()
        print("straturi:", " -> ".join(straturi) if straturi else "(niciunul)")
        print("rezultat:", text)
        fisa = {"strat": " -> ".join(straturi) or "necunoscut", "straturi": straturi,
                "rezultat": text}

    FISA.write_text(json.dumps(fisa, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("fisa salvata in", Path("arsenal/forensics/fisa.json"))


if __name__ == "__main__":
    main()
