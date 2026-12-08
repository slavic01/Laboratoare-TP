# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10
import requests
import time

def fetch(url):
    """Descarca url-ul si returneaza obiectul raspuns."""
    return requests.get(url, timeout=TIMEOUT)

response = fetch(BASE_URL)
print("Ex21 - Status code:", response.status_code)

def get_status(url):
    """Returneaza doar codul de stare HTTP pentru adresa url."""
    return fetch(url).status_code

for path in ["/", "/robots.txt", "/sitemap.xml"]:
    print("Ex22 -", path, "->", get_status(BASE_URL + path))
    time.sleep(1)

def fetch(url, timeout=10):
    """Descarca url-ul si returneaza obiectul raspuns (timeout implicit: 10 secunde)."""
    return requests.get(url, timeout=timeout)

r1 = fetch(BASE_URL)
print("Ex23 - Cu timeout implicit (10):", r1.status_code)
time.sleep(1)
r2 = fetch(BASE_URL, timeout=3)
print("Ex23 - Cu timeout=3:", r2.status_code)

def get_title(html):
    """Returneaza titlul paginii dintr-un sir HTML."""
    start = html.find("<title>")
    if start == -1:
        return ""
    start += len("<title>")
    end = html.find("</title>")
    return html[start:end].strip()

time.sleep(1)
page = fetch(BASE_URL)
print("Ex24 - Titlu:", get_title(page.text))

def get_title(html):
    """Extrage titlul unei pagini web.

    Parametri:
        html (str): codul HTML al paginii.

    Returneaza:
        str: textul dintre <title> si </title>, fara spatii la capete,
        sau un sir gol daca pagina nu are titlu.
    """
    start = html.find("<title>")
    if start == -1:
        return ""
    start += len("<title>")
    end = html.find("</title>")
    return html[start:end].strip()

help(get_title)

def get_status(url: str) -> int:
    """Returneaza codul de stare HTTP pentru adresa url."""
    return fetch(url).status_code

time.sleep(1)
print("Ex26 - get_status cu URL valid:", get_status(BASE_URL))
try:
    print(get_status(123))
except Exception as e:
    print("Ex26 - Eroare la get_status(123):", type(e).__name__, "-", e)

def page_exists(url: str) -> bool:
    """Returneaza True daca pagina raspunde cu succes (cod sub 400), altfel False."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        return response.ok
    except requests.RequestException:
        return False

time.sleep(1)
print("Ex27 - BASE_URL exista:", page_exists(BASE_URL))
print("Ex27 - Domeniu inexistent:", page_exists("https://this-domain-does-not-exist.invalid"))

def check_paths(base: str, paths: list) -> dict:
    """Returneaza un dictionar {cale: cod_de_stare} pentru lista de cai data."""
    results = {}
    for path in paths:
        results[path] = get_status(base + path)
        time.sleep(1)
    return results

print("Ex28 -", check_paths(BASE_URL, ["/", "/robots.txt", "/sitemap.xml"]))

def get_header(url: str, name: str, default: str = "lipseste") -> str:
    """Returneaza valoarea unui singur antet sau valoarea implicita daca lipseste."""
    response = fetch(url)
    return response.headers.get(name, default)

time.sleep(1)
print("Ex29 - Server:", get_header(BASE_URL, name="Server"))
time.sleep(1)
print("Ex29 - Antet inexistent:", get_header(BASE_URL, name="X-Nu-Exista", default="lipseste (valoare implicita)"))

SECURITY_HEADERS = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
]

def security_headers(url: str) -> dict:
    """Verifica prezenta celor 5 antete de securitate si returneaza {antet: True/False}."""
    response = fetch(url)
    return {name: name in response.headers for name in SECURITY_HEADERS}

time.sleep(1)
for header, present in security_headers(BASE_URL).items():
    print("Ex30 -", header, ":", present)

def score_headers(results: dict) -> str:
    """Primeste dictionarul din security_headers() si returneaza un sir ca '3/5'."""
    present = sum(1 for value in results.values() if value)
    return f"{present}/{len(results)}"

time.sleep(1)
print("Ex31 - Scor antete de securitate:", score_headers(security_headers(BASE_URL)))

def fetch_robots(base: str):
    """Returneaza textul fisierului /robots.txt sau None daca fisierul lipseste."""
    response = fetch(base + "/robots.txt")
    if response.status_code == 200:
        return response.text
    return None

def disallowed_paths(robots_text) -> list:
    """Returneaza lista valorilor Disallow: (lista goala daca robots_text este None)."""
    if robots_text is None:
        return []
    paths = []
    for line in robots_text.splitlines():
        line = line.split("#")[0].strip()
        if line.lower().startswith("disallow:"):
            value = line.split(":", 1)[1].strip()
            if value:
                paths.append(value)
    return paths

time.sleep(1)
robots = fetch_robots(BASE_URL)
print("Ex32 - Cai interzise:", disallowed_paths(robots))
print("Ex32 - Cu None:", disallowed_paths(None))

def response_times(*urls) -> dict:
    """Returneaza un dictionar {url: secunde} cu timpul de raspuns al fiecarui URL."""
    times = {}
    for url in urls:
        times[url] = fetch(url).elapsed.total_seconds()
        time.sleep(1)
    return times

time.sleep(1)
print("Ex33 -", response_times(BASE_URL, BASE_URL + "/robots.txt"))

def log(message, **details):
    """Afiseaza mesajul urmat de fiecare detaliu, separate prin ' | '."""
    parts = [message] + [f"{key}={value}" for key, value in details.items()]
    print(" | ".join(parts))

log("verificat", url=BASE_URL, status=200)
