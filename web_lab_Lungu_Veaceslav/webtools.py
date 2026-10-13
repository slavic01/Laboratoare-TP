# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
import json
import re
import socket
import ssl
import time
from urllib.parse import urljoin, urlparse

import requests

TIMEOUT = 10  # secunde
DEFAULT_HEADERS = {"User-Agent": "WebLab-Lungu Veaceslav"}

SECURITY_HEADERS = [
    "Strict-Transport-Security",
    "Content-Security-Policy",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
]


def fetch(url, timeout=10):
    """Descarca url-ul si returneaza obiectul raspuns."""
    return requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)


def get_status(url):
    """Returneaza doar codul de stare HTTP pentru adresa url."""
    return fetch(url).status_code


def get_title(html):
    """Returneaza titlul paginii (textul dintre <title> si </title>)."""
    start = html.find("<title>")
    if start == -1:
        return ""
    start += len("<title>")
    end = html.find("</title>")
    return html[start:end].strip()


def security_headers(url):
    """Returneaza {antet: True/False} pentru cele 5 antete de securitate."""
    response = fetch(url)
    return {name: name in response.headers for name in SECURITY_HEADERS}


def score_headers(results):
    """Primeste dictionarul din security_headers() si returneaza un sir ca '3/5'."""
    present = sum(1 for value in results.values() if value)
    return f"{present}/{len(results)}"


def check_paths(base, paths):
    """Returneaza un dictionar {cale: cod_de_stare} pentru lista de cai."""
    results = {}
    for path in paths:
        results[path] = get_status(base + path)
        time.sleep(1)
    return results


def fetch_robots(base):
    """Returneaza textul fisierului /robots.txt sau None daca lipseste."""
    response = fetch(base + "/robots.txt")
    if response.status_code == 200:
        return response.text
    return None


def disallowed_paths(robots_text):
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


def extract_links(html):
    """Returneaza legaturile (href) din pagina, fara duplicate, in ordinea aparitiei."""
    links = re.findall(r'href="([^"]+)"', html)
    return list(dict.fromkeys(links))


def split_links(links, domain):
    """Returneaza doua liste: legaturile interne (acelasi domeniu) si cele externe."""
    internal, external = [], []
    for link in links:
        full = urljoin("https://" + domain, link)
        if urlparse(full).netloc == domain:
            internal.append(full)
        else:
            external.append(full)
    return internal, external


def resolve(hostname):
    """Returneaza adresa IP a unui nume de domeniu."""
    return socket.gethostbyname(hostname)


def cert_days_left(hostname):
    """Returneaza numarul de zile ramase pana la expirarea certificatului."""
    context = ssl.create_default_context()
    with socket.create_connection((hostname, 443), timeout=TIMEOUT) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as secure_sock:
            cert = secure_sock.getpeercert()
    expires = ssl.cert_time_to_seconds(cert["notAfter"])
    return int((expires - time.time()) // 86400)


def redirect_chain(url):
    """Returneaza lantul de redirectionari pornind de la varianta http:// a site-ului."""
    http_url = "http://" + urlparse(url).netloc
    response = requests.get(http_url, headers=DEFAULT_HEADERS, timeout=TIMEOUT)
    chain = [f"{r.status_code} -> {r.headers.get('Location', '?')}" for r in response.history]
    return chain


def site_report(url):
    """Aduna informatiile despre un site, le afiseaza si le salveaza in report.json."""
    domain = urlparse(url).netloc
    hostname = urlparse(url).hostname

    response = fetch(url)
    html = response.text
    time.sleep(1)
    chain = redirect_chain(url)
    time.sleep(1)
    score = score_headers(security_headers(url))
    time.sleep(1)
    robots = fetch_robots(url)
    internal, external = split_links(extract_links(html), domain)

    try:
        ip = resolve(hostname)
    except OSError:
        ip = "indisponibila"
    try:
        days = cert_days_left(hostname)
    except (OSError, ssl.SSLError):
        days = None

    report = {
        "url": url,
        "status": response.status_code,
        "final_url": response.url,
        "title": get_title(html),
        "ip": ip,
        "redirects": chain,
        "security_score": score,
        "cert_days_left": days,
        "internal_links": len(internal),
        "external_links": len(external),
        "disallowed_paths": disallowed_paths(robots),
    }

    print(f"=== Raport site: {url} ===")
    print("Cod de stare:     ", report["status"], "(URL final:", report["final_url"] + ")")
    print("Titlu:            ", report["title"])
    print("Adresa IP:        ", report["ip"])
    print("Redirectionari:   ", ", ".join(chain) if chain else "fara redirectionari")
    print("Scor securitate:  ", report["security_score"])
    if days is None:
        print("Certificat:        indisponibil")
    else:
        print("Certificat:       ", days, "de zile ramase")
    print("Legaturi:         ", len(internal), "interne,", len(external), "externe")
    print("Cai interzise:    ", ", ".join(report["disallowed_paths"]) or "niciuna")

    with open("report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
    print("Salvat in report.json")
    return report


if __name__ == "__main__":
    print("Autotest:", get_status("https://cybercor.org"))
