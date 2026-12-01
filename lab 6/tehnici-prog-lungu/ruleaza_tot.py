"""Ruleaza toata lucrarea si strange output-ul in rezultate.txt (il folosesti la raport).
Rulare din radacina depozitului:  python ruleaza_tot.py
"""
import os
import subprocess
import sys

PASI = [
    ("A1-A4  desfacere straturi (hex/base64/url)", ["python", "arsenal/forensics/decode.py", "probe/mesaj.txt", "--fisier"]),
    ("A5     XOR cu cheie de un octet", ["python", "arsenal/forensics/decode.py", "probe/xor.bin", "--fisier", "--xor"]),
    ("A6     hash-uri sparte prin dictionar", ["python", "arsenal/forensics/decode.py", "probe/hashuri.txt", "--fisier", "--hash"]),
    ("A7     fisa finala (mesajul cu straturi)", ["python", "arsenal/forensics/decode.py", "probe/mesaj.txt", "--fisier"]),
    ("B1-B4  forensics pe fisiere", ["python", "arsenal/forensics/forensics.py"]),
    ("B5-B6  steganografie LSB", ["python", "arsenal/forensics/stego.py"]),
    ("Optional  challenge.bin", ["python", "arsenal/forensics/challenge.py"]),
    ("Teste", ["python", "-m", "pytest", "-v"]),
]


def main():
    env = dict(os.environ, PYTHONPATH=".")
    iesire = []
    for titlu, cmd in PASI:
        cmd = [sys.executable] + cmd[1:]
        r = subprocess.run(cmd, capture_output=True, text=True, env=env)
        bloc = f"##### {titlu}\n$ {' '.join(['python'] + cmd[1:])}\n{r.stdout}{r.stderr if r.returncode else ''}"
        print(bloc)
        iesire.append(bloc)
    with open("rezultate.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(iesire))
    print("Output salvat in rezultate.txt")


if __name__ == "__main__":
    main()
