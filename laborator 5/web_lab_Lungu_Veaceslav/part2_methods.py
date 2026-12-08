# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10
import requests
import time

response = requests.get(BASE_URL, timeout=TIMEOUT)
print("Ex9 - status_code:", response.status_code)  # atribut
print("Ex9 - ok:", response.ok)                    # atribut
print("Ex9 - url:", response.url)                  # atribut
print("Ex9 - encoding:", response.encoding)        # atribut

time.sleep(1)
response.raise_for_status()  # metoda: nu face nimic daca status-ul este 200
print("Ex10 - Pagina principala: raise_for_status() fara erori")

time.sleep(1)
try:
    bad = requests.get(BASE_URL + "/this-page-does-not-exist", timeout=TIMEOUT)
    bad.raise_for_status()
    print("Ex10 - Serverul a raspuns fara eroare, cod:", bad.status_code)
except requests.HTTPError as e:
    print("Ex10 - Pagina nu exista. Eroare prinsa:", e)

print("Ex11 - Toate antetele:")
for name, value in response.headers.items():
    print(f"{name}: {value}")

print("Ex12 - Server:", response.headers.get("Server", "lipseste"))
print("Ex12 - Content-Type:", response.headers.get("Content-Type", "lipseste"))
print("Ex12 - content-type (litere mici):", response.headers.get("content-type", "lipseste"))

count = response.text.lower().count("cyber")
print('Ex13 - Cuvantul "cyber" apare de', count, "ori pe pagina principala")

html = response.text
start = html.find("<title>") + len("<title>")
end = html.find("</title>")
title = html[start:end].strip()
print("Ex14 - Titlul paginii:", title)

lines = html.splitlines()
longest = max(lines, key=len)
print("Ex15 - Numar de linii:", len(lines))
print("Ex15 - Lungimea celei mai lungi linii:", len(longest))

if response.url.startswith("https://"):
    print("Ex16 - Conexiune securizata")
else:
    print("Ex16 - Conexiune nesecurizata")

time.sleep(1)
response_http = requests.get("http://cybercor.org", timeout=TIMEOUT)
for r in response_http.history:
    print("Ex17 - Redirectionare:", r.status_code, r.url)
print("Ex17 - URL final:", response_http.url)

time.sleep(1)
response_head = requests.head(BASE_URL, timeout=TIMEOUT)
time.sleep(1)
response_get = requests.get(BASE_URL, timeout=TIMEOUT)
print("Ex18 - len(content) cu HEAD:", len(response_head.content))
print("Ex18 - len(content) cu GET:", len(response_get.content))

if len(response.cookies) == 0:
    print("Ex19 - Niciun cookie setat")
else:
    for cookie in response.cookies:
        print("Ex19 - Cookie:", cookie.name, "| secure:", cookie.secure)

session = requests.Session()
session.headers.update({"User-Agent": "WebLab-Lungu Veaceslav"})
time.sleep(1)
echo = session.get(ECHO_URL + "/headers", timeout=TIMEOUT)
print("Ex20 - Raspuns httpbin:", echo.text)
print("Ex20 - User-Agent primit de server:", echo.json()["headers"]["User-Agent"])
