# Lab 6 – Informații invizibile: forensics și steganografie

Rulare, din rădăcina depozitului, cu mediul virtual activat:

    pip install pillow pytest python-docx
    python probe/pregateste.py        # (sau scriptul original al laboratorului) creează probe/
    python ruleaza_tot.py             # rulează tot și scrie rezultate.txt
    python genereaza_raport.py        # scrie raport.md și raport.docx din output-ul real

Comenzi separate:

    python arsenal/forensics/decode.py probe/mesaj.txt --fisier
    python arsenal/forensics/decode.py probe/xor.bin --fisier --xor
    python arsenal/forensics/decode.py probe/hashuri.txt --fisier --hash
    python arsenal/forensics/forensics.py                  # B1-B4
    python arsenal/forensics/stego.py                      # B5-B6 (creează stego.png)
    python arsenal/forensics/challenge.py                  # opțional
    python -m pytest -q
