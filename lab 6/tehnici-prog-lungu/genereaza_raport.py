"""Genereaza raport.md SI raport.docx din codul si output-ul REAL al lucrarii.
Rulezi dupa  python probe/pregateste.py  (sau cu fisierele tale din probe/):

    pip install pillow python-docx pytest
    python genereaza_raport.py

Datele din pagina de titlu se schimba aici, in dictionarul TITLU.
"""
import inspect
import json
import os
import subprocess
import sys

from arsenal.forensics import decode, forensics, stego

TITLU = {
    "disciplina": "Tehnici de programare",
    "lucrare": "6",
    "tema": "Informații invizibile: forensics și steganografie",
    "student": "st.gr.SI – 262 Lungu Veaceslav",
    "profesor": "asistent universitar Marius Dumitrașcu",
    "an": "2026",
}


def rul(*cmd):
    """Ruleaza o comanda din radacina depozitului si intoarce output-ul (stdout+stderr)."""
    env = dict(os.environ, PYTHONPATH=".", PYTHONWARNINGS="ignore")
    r = subprocess.run([sys.executable, *cmd], capture_output=True, text=True, env=env)
    return (r.stdout + r.stderr).rstrip()


def src(*fns):
    return "\n\n".join(inspect.getsource(f).rstrip() for f in fns)


def sectiune_b(tit, desc, cod, out):
    return {"titlu": tit, "desc": desc, "cod": cod, "out": out}


# ---------- date reale ----------
tip_out = "\n".join(f"{f:14} -> {forensics.tip_real('probe/' + f)}"
                    for f in ["foto.jpg", "ascuns.png"])
meta, gps, coord = forensics.exif_gps("probe/foto.jpg")
exif_out = "\n".join(f"{k} = {v}" for k, v in meta.items())
exif_out += "\n" + "\n".join(f"GPS {k} = {v}" for k, v in gps.items())
if coord:
    exif_out += f"\ncoordonate zecimale: {coord[0]:.6f}, {coord[1]:.6f}"
strings_out = "\n".join(s for s in forensics.strings("probe/ascuns.png")
                        if len(s) >= 8 and any(w in s for w in ("secret", "Comment", "cauta", ".txt")))
b_all = rul("arsenal/forensics/forensics.py")
carve_out = b_all[b_all.index("== B4"):]
text_b, oct0, hex_b, refacut = decode.text_si_octeti("Salut")
mesaj_out = rul("arsenal/forensics/decode.py", "probe/mesaj.txt", "--fisier")
xor_out = rul("arsenal/forensics/decode.py", "probe/xor.bin", "--fisier", "--xor")
hash_out = rul("arsenal/forensics/decode.py", "probe/hashuri.txt", "--fisier", "--hash")
rul("arsenal/forensics/decode.py", "probe/mesaj.txt", "--fisier")          # fisa.json = mesajul cu straturi
fisa = open("arsenal/forensics/fisa.json", encoding="utf-8").read().strip()
test_out = rul("-m", "pytest", "-q")
stego_out = rul("arsenal/forensics/stego.py")
chal_out = rul("arsenal/forensics/challenge.py")

fisa_j = json.loads(fisa)
xor_cheie = [l for l in xor_out.splitlines() if l.startswith("cheie")][0]
parole = [l for l in hash_out.splitlines() if "[" in l]
gps_txt = f"{coord[0]:.6f} N, {coord[1]:.6f} E" if coord else "negăsite"
arhiva = [l for l in carve_out.splitlines() if "continut" in l]
flag_arh = arhiva[0].split(":", 1)[1].strip() if arhiva else "-"
flag_lsb = [l for l in stego_out.splitlines() if l.startswith("mesaj dezvaluit")][0].split(":", 1)[1].strip()

SECTIUNI = [
    sectiune_b("A1. Text și octeți – încălzirea",
               "Diferența dintre text (str) și octeți (bytes); conversia în și din hexazecimal.",
               src(decode.text_si_octeti),
               f"{text_b} {oct0}\n{hex_b}\n{refacut}"),
    sectiune_b("A2. Recunoașterea stratului după formă",
               "Funcție care clasifică un șir (url / hex / base64) fără a-l decoda. Ordinea verificărilor: "
               "întâi „%”, apoi hexul (alfabet mai strict), apoi base64 (alfabetul cel mai larg).",
               src(decode.ghici_strat),
               "\n".join(f"ghici_strat({s!r}) = {decode.ghici_strat(s)}" for s in ["%2Fetc", "48656c6c6f", "U2FsdXQ=", "FLAG{x}"])),
    sectiune_b("A3. Desfacerea stratului recunoscut",
               "Decodarea în funcție de stratul recunoscut; funcția întoarce tipul și octeții rezultați.",
               src(decode.desfa),
               "\n".join(f"desfa({s!r}) = {decode.desfa(s)}" for s in ["U2FsdXQ=", "48656c6c6f", "%2Fetc"])),
    sectiune_b("A4. Straturi multiple, într-o buclă",
               "Decodare repetată (maxim 8 pași, ca să nu intru în buclă infinită) până nu mai este recunoscut niciun strat.",
               src(decode.citibil, decode.desfa_straturi),
               "$ python arsenal/forensics/decode.py probe/mesaj.txt --fisier\n" + mesaj_out),
    sectiune_b("A5. Spargerea unui XOR cu cheie de un octet",
               "Se încearcă toate cele 256 de chei; rezultatele imprimabile sunt ordonate după un scor de „naturalețe”, "
               "pentru că mai multe chei vecine dau tot caractere imprimabile.",
               src(decode.scor_text, decode.xor_brut),
               "$ python arsenal/forensics/decode.py probe/xor.bin --fisier --xor\n" + xor_out),
    sectiune_b("A6. Spargerea unui hash prin dicționar",
               "Algoritmul se alege după lungimea hash-ului (32 md5, 40 sha1, 64 sha256); fiecare cuvânt din wordlist "
               "este hash-uit și comparat cu ținta.",
               src(decode.algoritm_hash, decode.sparge_hash),
               "$ python arsenal/forensics/decode.py probe/hashuri.txt --fisier --hash\n" + hash_out),
    sectiune_b("A7. argparse, fișa JSON și un test",
               "Unealta primește intrarea din linia de comandă (șir sau fișier), salvează fișa în arsenal/forensics/fisa.json "
               "și are teste automate (teste/test_decode.py, teste/test_forensics.py).",
               src(decode.main),
               "fisa.json:\n" + fisa + "\n\n$ python -m pytest -q\n" + test_out),
    sectiune_b("B1. Magic bytes: tipul real, nu extensia",
               "Primii octeți ai fișierului, citiți în modul binar „rb”, comparați cu semnăturile cunoscute.",
               "SEMNATURI = " + repr(forensics.SEMNATURI) + "\n\n" + src(forensics.tip_real),
               tip_out),
    sectiune_b("B2. strings: textul citibil dintr-un binar",
               "Secvențe de cel puțin 4 caractere imprimabile, extrase cu un regex pe octeți.",
               src(forensics.strings),
               "(indiciile din probe/ascuns.png)\n" + strings_out),
    sectiune_b("B3. Metadate EXIF și GPS din poză",
               "Citirea blocului EXIF și conversia coordonatelor din (grade, minute, secunde) în grade zecimale.",
               src(forensics._zecimal, forensics.exif_gps),
               exif_out),
    sectiune_b("B4. File carving: scoaterea fișierului ascuns",
               "Arhiva ZIP este lipită la coada PNG-ului; îi caut semnătura PK\\x03\\x04 după marcajul IEND, o salvez separat și o deschid.",
               src(forensics.carve_zip),
               carve_out),
    sectiune_b("B5. Ascunderea unui mesaj prin LSB",
               "Mesajul (plus un octet 0 de final) este scris în bitul cel mai puțin semnificativ al canalelor R, G, B. "
               "Rezultatul se salvează în PNG (fără pierdere), nu în JPG.",
               src(stego.ascunde),
               stego_out.split("mesaj dezvaluit")[0].rstrip()),
    sectiune_b("B6. Dezvăluirea mesajului",
               "Exact inversul pasului anterior: se adună ultimii biți, se grupează câte 8 și se oprește la primul octet 0.",
               src(stego.dezvaluie),
               "mesaj dezvaluit: " + flag_lsb),
    sectiune_b("Opțional. challenge.bin",
               "Fișierul combină un strat base64 peste un XOR cu cheie de un octet și un hash SHA-256 de verificat. "
               "Pașii: (1) base64 → octeți, (2) XOR brut, (3) verific SHA-256 al textului găsit.",
               open("arsenal/forensics/challenge.py", encoding="utf-8").read().split('"""', 2)[2].strip(),
               chal_out),
]

REZULTATE = [
    ("Mesajul cu straturi (probe/mesaj.txt)", f"straturi: {fisa_j['strat']}; text: {fisa_j['rezultat']}"),
    ("Cheia XOR (probe/xor.bin)", xor_cheie.replace("cheie:", "cheie").split("scor")[0].strip() + " – textul clar este citibil, restul cheilor dau zgomot"),
    ("Parolele sparte (probe/hashuri.txt)", "; ".join(f"{l.split()[1].strip('[]')}: {l.split('->')[1].strip()}" for l in parole)),
    ("Tipul real al fișierelor", "foto.jpg = jpeg; ascuns.png = png (cu o arhivă ZIP lipită la coadă)"),
    ("Metadate EXIF / GPS", f"Make={meta.get('Make')}, Model={meta.get('Model')}, DateTime={meta.get('DateTime')}; GPS = {gps_txt}"),
    ("Arhiva ascunsă (secret.txt)", flag_arh),
    ("Mesajul LSB din stego.png", flag_lsb),
]

CONCLUZII = (
    "În această lucrare am construit două unelte de forensics în Python. Decoderul universal recunoaște după formă "
    "stratul de codare (URL, hex, base64), îl desface în buclă, sparge un XOR cu cheie de un octet prin încercarea "
    "tuturor celor 256 de chei și găsește parola unui hash printr-un atac cu dicționar. Am văzut că hash-ul nu se "
    "„decriptează”: se hash-uiește fiecare cuvânt și se compară, iar lungimea hash-ului (32, 40 sau 64 de caractere) "
    "arată algoritmul. De aceea parolele slabe se sparg în câteva secunde, iar pentru stocarea parolelor se folosesc "
    "hash-uri lente cu sare.",
    "În a doua parte am citit tipul real al fișierelor după magic bytes (nu după extensie), am scos textul și metadatele "
    "EXIF cu coordonatele GPS dintr-o poză, am extras prin file carving o arhivă lipită la coada unui PNG și am ascuns, "
    "apoi am dezvăluit, un mesaj prin steganografie LSB. Modificarea bitului cel mai puțin semnificativ schimbă un canal "
    "de culoare cu cel mult 1, deci imaginea arată la fel, dar mesajul nu supraviețuiește unei recompresări JPG. "
    "Concluzia practică: înainte de a publica o poză se șterg metadatele EXIF, iar aceste tehnici se aplică numai pe "
    "fișierele proprii sau pregătite pentru laborator, fiindcă accesul neautorizat la datele altcuiva este infracțiune "
    "(Cod penal al Republicii Moldova, capitolul XI).",
)

BIBLIOGRAFIE = [
    "Documentația Python: base64, hashlib, argparse, re. https://docs.python.org/3/",
    "Documentația Pillow (PIL): Image, ExifTags. https://pillow.readthedocs.io/",
    "Lista semnăturilor de fișiere (magic bytes). https://en.wikipedia.org/wiki/List_of_file_signatures",
    "Documentația pytest. https://docs.pytest.org/",
    "Fișa de laborator „Laboratorul 6. Informații invizibile: forensics și steganografie”, UTM, FCIM.",
]


# ---------- raport.md ----------
def scrie_md():
    L = [f"# Raport – Lucrarea de laborator Nr. {TITLU['lucrare']}", "",
         f"**Disciplina:** {TITLU['disciplina']}  ", f"**Tema:** {TITLU['tema']}  ",
         f"**A efectuat:** {TITLU['student']}  ", f"**A verificat:** {TITLU['profesor']}  ",
         f"**Chișinău – {TITLU['an']}**", "", "## Sarcina lucrării", "",
         "Lucrarea A: decoder universal (arsenal/forensics/decode.py). Lucrarea B: forensics pe fișiere și "
         "steganografie LSB (forensics.py, stego.py). Toate rezultatele de mai jos sunt output real, "
         "obținut din codul din depozit.", ""]
    for s in SECTIUNI:
        L += [f"### {s['titlu']}", "", s["desc"], "", "```python", s["cod"], "```", "", "Output:", "", "```", s["out"], "```", ""]
    L += ["## Rezultate (rezumat)", "", "| Ce | Rezultat |", "|---|---|"]
    L += [f"| {a} | {b} |" for a, b in REZULTATE]
    L += ["", "## Concluzii", ""] + [c + "\n" for c in CONCLUZII]
    L += ["## Bibliografie", ""] + [f"{i}. {b}" for i, b in enumerate(BIBLIOGRAFIE, 1)]
    open("raport.md", "w", encoding="utf-8").write("\n".join(L) + "\n")


# ---------- raport.docx ----------
def scrie_docx():
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(2.5), Cm(2), Cm(2), Cm(2)
    sec.different_first_page_header_footer = True

    st = d.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", Pt(14)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_after = Pt(6)

    def par(text="", bold=False, align=None, size=None, italic=False, after=None, before=None, keep=False):
        p = d.add_paragraph()
        if align == "c":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "j":
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
        if after is not None:
            p.paragraph_format.space_after = Pt(after)
        if before is not None:
            p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.keep_with_next = keep
        return p

    def cod(text, size=8.5):
        """Bloc de cod: un paragraf cu fundal gri, font monospațiat, linii separate prin line break."""
        p = d.add_paragraph()
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.left_indent = Cm(0.1)
        pPr = p._p.get_or_add_pPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F2F2")
        pPr.append(shd)
        linii = text.split("\n")
        for i, l in enumerate(linii):
            r = p.add_run(l.replace("\t", "    "))
            r.font.name, r.font.size = "Courier New", Pt(size)
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
            if i < len(linii) - 1:
                r.add_break()
        return p

    # pagina de titlu
    par("Ministerul Educației și Cercetării al Republicii Moldova", True, "c", after=0)
    par("Universitatea Tehnică a Moldovei", True, "c", after=0)
    par("Facultatea Calculatoare, Informatică și Microelectronică", True, "c", after=150)
    par("Raport", True, "c", 20, after=0)
    par("la", False, "c", after=0)
    par(f"Lucrarea de laborator Nr. {TITLU['lucrare']}", True, "c", after=12)
    par(f"Disciplina: {TITLU['disciplina']}", False, "c", after=0)
    par(f"Tema: „{TITLU['tema']}”", False, "c", after=130)
    par(f"A efectuat: {TITLU['student']}", False, None, after=0).paragraph_format.left_indent = Cm(4)
    par(f"A verificat: {TITLU['profesor']}", False, None, after=130).paragraph_format.left_indent = Cm(4)
    par(f"Chișinău – {TITLU['an']}", False, "c")
    d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # cuprins-sarcina
    par("SARCINA LUCRĂRII", True, "c", after=10, keep=True)
    par("Lucrarea A (nucleu): decoder universal – recunoaște și desface straturi de codare (URL, hex, base64), "
        "sparge un XOR cu cheie de un octet și un hash de parolă. Lucrarea B (extindere): forensics pe fișiere "
        "(magic bytes, strings, EXIF/GPS, file carving) și steganografie LSB. Fișierele analizate sunt cele pregătite "
        "pentru laborator (probe/); codul și output-ul real sunt prezentate mai jos, fără capturi de ecran.",
        align="j")
    for s in SECTIUNI:
        par(s["titlu"], True, "c", 14, before=14, after=4, keep=True)
        par(s["desc"], align="j", size=12, after=4, keep=True)
        par("Cod:", italic=True, size=11, after=2, keep=True)
        cod(s["cod"])
        par("Output:", italic=True, size=11, after=2, keep=True)
        cod(s["out"], 9)

    par("REZULTATE", True, "c", before=16, keep=True)
    t = d.add_table(rows=1, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, txt in zip(t.rows[0].cells, ("Ce am găsit", "Rezultat")):
        c.text = ""
        r = c.paragraphs[0].add_run(txt); r.bold = True; r.font.size = Pt(11)
    for a, b in REZULTATE:
        cells = t.add_row().cells
        for c, txt in zip(cells, (a, b)):
            c.text = ""
            r = c.paragraphs[0].add_run(txt); r.font.size = Pt(11)
            c.paragraphs[0].paragraph_format.space_after = Pt(2)
    for row in t.rows:
        row.cells[0].width, row.cells[1].width = Cm(5.2), Cm(10.8)

    par("CONCLUZII", True, "c", before=18, keep=True)
    for c in CONCLUZII:
        par(c, align="j")
    par("BIBLIOGRAFIE", True, "c", before=14, keep=True)
    for i, b in enumerate(BIBLIOGRAFIE, 1):
        par(f"{i}. {b}", size=12, after=2)

    # numerotare pagini (fara numar pe pagina de titlu)
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tip, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tip:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tip)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        run._r.append(e)
    d.save("raport.docx")


if __name__ == "__main__":
    scrie_md()
    scrie_docx()
    print("Create: raport.md, raport.docx")
