# Ruleaza toate fisierele laboratorului pe rand si salveaza tot rezultatul in rezultate.txt
import subprocess
import sys

URL = "https://cybercor.org"
COMENZI = [
    ["part1_imports.py"],
    ["part2_methods.py"],
    ["part3_functions.py"],
    ["part4_modules.py"],
    ["webtools.py"],
    ["main.py", URL],
]

with open("rezultate.txt", "w", encoding="utf-8") as out:
    for cmd in COMENZI:
        titlu = "=" * 20 + " python " + " ".join(cmd) + " " + "=" * 20
        print(titlu)
        out.write(titlu + "\n")
        proc = subprocess.run([sys.executable, "-X", "utf8"] + cmd,
                              capture_output=True, text=True, encoding="utf-8")
        print(proc.stdout)
        out.write(proc.stdout + "\n")
        if proc.stderr:
            print(proc.stderr)
            out.write("[ERORI]\n" + proc.stderr + "\n")
print("Gata. Rezultatele sunt si in rezultate.txt")
