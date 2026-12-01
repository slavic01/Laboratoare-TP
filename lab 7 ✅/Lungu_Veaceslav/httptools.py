"""Trusa de unelte HTTP: funcții care vorbesc cu un server web (httpbin.org).

Toate adresele se construiesc din constanta BASE, ca să poată fi schimbate
într-un singur loc.
"""
import requests

BASE = "https://httpbin.org"
PATHS = ["/get", "/redirect/2", "/delay/1", "/status/404", "/delay/5"]

TIMEOUT = 10         # secunde, pentru cererile obișnuite (ca nicio funcție să nu rămână agățată)
REPORT_TIMEOUT = 3   # secunde, cerut explicit pentru report()



# Partea 1: parametri în URL
def search(params):
    """GET pe /get cu parametri în URL; returnează parametrii primiți de server."""
    try:
        r = requests.get(BASE + "/get", params=params, timeout=TIMEOUT)
        return r.json()["args"]
    except (requests.RequestException, ValueError, KeyError):
        return None   # serverul nu a răspuns sau a răspuns altceva decât JSON-ul așteptat


def search_url(params):
    """Returnează adresa completă construită de requests, cu tot cu parametri."""
    # PreparedRequest construiește adresa fără să trimită nimic în rețea.
    prepared = requests.Request("GET", BASE + "/get", params=params).prepare()
    return prepared.url



# Partea 2: anteturi
def fetch_with_agent(agent):
    """GET pe /headers cu User-Agent=agent; returnează User-Agent-ul văzut de server."""
    try:
        r = requests.get(BASE + "/headers", headers={"User-Agent": agent}, timeout=TIMEOUT)
        return r.json()["headers"]["User-Agent"]
    except (requests.RequestException, ValueError, KeyError):
        return None


def default_agent():
    """Returnează User-Agent-ul trimis de requests când nu setezi nimic."""
    try:
        r = requests.get(BASE + "/headers", timeout=TIMEOUT)
        return r.json()["headers"]["User-Agent"]
    except (requests.RequestException, ValueError, KeyError):
        return None



# Partea 3: trimiterea datelor
def post_json(data):
    """POST cu datele ca JSON pe /post; returnează JSON-ul primit de server."""
    try:
        r = requests.post(BASE + "/post", json=data, timeout=TIMEOUT)   # json= => corp JSON
        return r.json()["json"]
    except (requests.RequestException, ValueError, KeyError):
        return None


def post_form(data):
    """POST cu datele ca formular pe /post; returnează formularul primit de server."""
    try:
        r = requests.post(BASE + "/post", data=data, timeout=TIMEOUT)   # data= => câmpuri de formular
        return r.json()["form"]
    except (requests.RequestException, ValueError, KeyError):
        return None



# Partea 4: coduri de stare
def describe_status(code):
    """GET pe /status/<code>; returnează 'succes', 'eroare client' sau 'eroare server'."""
    try:
        # allow_redirects=False: un 3xx rămâne 3xx, nu e urmat către altă pagină
        r = requests.get(f"{BASE}/status/{code}", timeout=TIMEOUT, allow_redirects=False)
    except requests.RequestException:
        return "fără răspuns"
    if 200 <= r.status_code < 300:
        return "succes"
    if 400 <= r.status_code < 500:
        return "eroare client"
    if 500 <= r.status_code < 600:
        return "eroare server"
    return "alt cod"   # 1xx sau 3xx: nu intră în cele trei categorii cerute


def is_ok(code):
    """GET pe /status/<code>; returnează True dacă cererea a reușit, altfel False."""
    try:
        r = requests.get(f"{BASE}/status/{code}", timeout=TIMEOUT)
        r.raise_for_status()      # ridică HTTPError la 4xx și 5xx
        return True
    except requests.RequestException:   # HTTPError e o subclasă a lui RequestException
        return False



# Partea 5: redirecționări
def count_redirects(n):
    """GET pe /redirect/<n>; returnează câte redirecționări au fost urmate."""
    try:
        r = requests.get(f"{BASE}/redirect/{n}", timeout=TIMEOUT)
        return len(r.history)     # câte un răspuns în istoric pentru fiecare redirecționare
    except requests.RequestException:
        return None


def final_url(n):
    """GET pe /redirect/<n>; returnează adresa la care ai ajuns."""
    try:
        return requests.get(f"{BASE}/redirect/{n}", timeout=TIMEOUT).url
    except requests.RequestException:
        return None


def first_hop(n):
    """GET pe /redirect/<n> FĂRĂ a urma redirecționarea; returnează antetul Location."""
    try:
        r = requests.get(f"{BASE}/redirect/{n}", timeout=TIMEOUT, allow_redirects=False)
        return r.headers.get("Location")
    except requests.RequestException:
        return None



# Partea 6: sesiuni și cookie-uri
def cookie_demo(name, value):
    """Setează un cookie, apoi citește cookie-urile înapoi folosind O SINGURĂ sesiune."""
    try:
        with requests.Session() as s:      # sesiunea ține minte cookie-urile între cereri
            s.get(BASE + "/cookies/set", params={name: value}, timeout=TIMEOUT)
            return s.get(BASE + "/cookies", timeout=TIMEOUT).json()["cookies"]
    except (requests.RequestException, ValueError, KeyError):
        return None


def no_session_demo(name, value):
    """Același lucru cu apeluri simple requests.get; returnează cookie-urile văzute de server."""
    try:
        requests.get(BASE + "/cookies/set", params={name: value}, timeout=TIMEOUT)
        # Apelul simplu a uitat cookie-ul: următoarea cerere pornește de la zero.
        return requests.get(BASE + "/cookies", timeout=TIMEOUT).json()["cookies"]
    except (requests.RequestException, ValueError, KeyError):
        return None



# Partea 7: raportul final
def report(path):
    """Returnează un dicționar care descrie pagina de la BASE + path.

    Nu se oprește niciodată cu eroare: la timeout sau fără conexiune
    returnează {"status": None, "error": "<mesaj scurt>"}.
    """
    try:
        r = requests.get(BASE + path, timeout=REPORT_TIMEOUT)
    except requests.RequestException as e:
        return {"status": None, "error": type(e).__name__}   # ex.: Timeout, ConnectionError
    return {
        "status": r.status_code,
        "final_url": r.url,
        "redirects": len(r.history),
        "seconds": round(r.elapsed.total_seconds(), 2),
        "content_type": r.headers.get("Content-Type"),
    }



# Bonus: autentificare
def check_login(user, password):
    """Returnează True dacă serverul acceptă datele de autentificare, altfel False."""
    try:
        # Trimitem credențialele ca bytes UTF-8: altfel requests le codifică în latin-1
        # și o parolă cu diacritice (ex. „greșit”) ar opri programul cu UnicodeEncodeError.
        auth = (user.encode("utf-8"), password.encode("utf-8"))
        r = requests.get(BASE + "/basic-auth/admin/secret", auth=auth, timeout=TIMEOUT)
        return r.status_code == 200
    except requests.RequestException:
        return False
