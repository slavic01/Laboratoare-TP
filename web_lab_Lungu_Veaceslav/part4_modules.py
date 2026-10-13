# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10
import requests
import time
import urllib.parse

parsed = urllib.parse.urlparse("https://cybercor.org/path?x=1#top")
print("Ex35 - scheme:", parsed.scheme)
print("Ex35 - netloc:", parsed.netloc)
print("Ex35 - path:", parsed.path)
print("Ex35 - query:", parsed.query)
print("Ex35 - fragment:", parsed.fragment)

from urllib.parse import urljoin

for link in ["/about", "contact.html", "../index.html"]:
    print("Ex36 -", link, "->", urljoin(BASE_URL, link))

import re

def extract_links(html: str) -> list:
    """Returneaza legaturile (href) din pagina, fara duplicate, in ordinea aparitiei."""
    links = re.findall(r'href="([^"]+)"', html)
    return list(dict.fromkeys(links))

time.sleep(1)
response = requests.get(BASE_URL, timeout=TIMEOUT)
links = extract_links(response.text)
print("Ex37 - Numar de legaturi unice:", len(links))
for link in links:
    print(link)

from urllib.parse import urlparse

def split_links(links: list, domain: str):
    """Returneaza doua liste: legaturile interne (acelasi domeniu) si cele externe."""
    internal, external = [], []
    for link in links:
        full = urljoin("https://" + domain, link)
        if urlparse(full).netloc == domain:
            internal.append(full)
        else:
            external.append(full)
    return internal, external

internal, external = split_links(links, "cybercor.org")
print("Ex38 - Legaturi interne:", len(internal))
print("Ex38 - Legaturi externe:", len(external))
for link in external:
    print("   extern:", link)

from html.parser import HTMLParser

class ImageFinder(HTMLParser):
    """Colecteaza atributul src al fiecarui tag <img> dintr-un cod HTML."""

    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            src = dict(attrs).get("src")
            if src:
                self.images.append(src)

test_html = """
<html><body>
  <img src="/logo.png" alt="Logo">
  <IMG SRC="poza.jpg">
  <img alt="imagine fără src">
  <img src="https://cdn.example.com/banner.webp" />
  <a href="/despre">Aceasta nu este o imagine</a>
</body></html>
"""

finder = ImageFinder()
finder.feed(test_html)
print(finder.images)

assert finder.images == [
    "/logo.png",                            # imagine obisnuita
    "poza.jpg",                             # tag scris cu majuscule
    "https://cdn.example.com/banner.webp",  # tag care se inchide singur
], "Parserul nu a gasit exact imaginile asteptate"
print("Testul a trecut!")

time.sleep(1)
response = requests.get(BASE_URL, timeout=TIMEOUT)
finder = ImageFinder()
finder.feed(response.text)
print(len(finder.images), "imagini gasite")
for src in finder.images:
    print(src)
print("Verificare - numar de <img (count):", response.text.lower().count("<img"))

import hashlib

def page_fingerprint(url: str) -> str:
    """Returneaza amprenta SHA-256 a continutului paginii."""
    response = requests.get(url, timeout=TIMEOUT)
    return hashlib.sha256(response.content).hexdigest()

time.sleep(1)
fp1 = page_fingerprint(BASE_URL)
time.sleep(1)
fp2 = page_fingerprint(BASE_URL)
print("Ex40 - Amprenta 1:", fp1)
print("Ex40 - Amprenta 2:", fp2)
print("Ex40 - Identice:", fp1 == fp2)

import json

time.sleep(1)
response = requests.get(BASE_URL, timeout=TIMEOUT)
with open("headers.json", "w", encoding="utf-8") as file:
    json.dump(dict(response.headers), file, indent=2)

with open("headers.json", "r", encoding="utf-8") as file:
    loaded = json.load(file)
print("Ex41 - Content-Type din headers.json:", loaded.get("Content-Type", "lipseste"))

import socket

def resolve(hostname: str) -> str:
    """Returneaza adresa IP a unui nume de domeniu."""
    return socket.gethostbyname(hostname)

print("Ex42 - Adresa IP pentru cybercor.org:", resolve("cybercor.org"))

import ssl

def cert_days_left(hostname: str) -> int:
    """Returneaza cate zile mai sunt pana la expirarea certificatului SSL."""
    context = ssl.create_default_context()
    with socket.create_connection((hostname, 443), timeout=TIMEOUT) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as secure_sock:
            cert = secure_sock.getpeercert()
    expires = ssl.cert_time_to_seconds(cert["notAfter"])
    return int((expires - time.time()) // 86400)

print("Ex43 - Zile ramase pana la expirarea certificatului:", cert_days_left("cybercor.org"))
