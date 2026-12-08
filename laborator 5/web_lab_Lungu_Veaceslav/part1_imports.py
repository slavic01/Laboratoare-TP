# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10

import requests
import urllib.request

print("Versiune requests:", requests.__version__)

import time

# Ex2
time.sleep(1)
response1 = requests.get(BASE_URL, timeout=TIMEOUT)
print("Ex2 - Status code (stil 1):", response1.status_code)
time.sleep(1)
from requests import get
response2 = get(BASE_URL, timeout=TIMEOUT)
print("Ex2 - Status code (stil 2):", response2.status_code)

# Ex3
import requests as rq
time.sleep(1)
response_alias = rq.get(BASE_URL, timeout=TIMEOUT)
print("Status code (cu alias rq):", response_alias.status_code)

# Ex4
time.sleep(1)
req = urllib.request.Request(
    BASE_URL,
    headers={'User-Agent': 'Mozilla/5.0'}
)
response_urllib = urllib.request.urlopen(req)
print("Ex4 - Status code (urllib):", response_urllib.status)
html_content = response_urllib.read().decode("utf-8")
print("Ex4 - Primele 200 caractere:")
print(html_content[:200])

# Ex5
time.sleep(1)
print("Ex5 - Continutul modulului requests (dir):")
print(dir(requests))

# Ex6
time.sleep(1)
print("Ex6 - Documentatia pentru requests.get:")
help(requests.get)
time.sleep(1)
response_timeout = requests.get(BASE_URL, timeout=TIMEOUT)
print("Ex6 - Status code cu timeout explicit:", response_timeout.status_code)

# Ex7
time.sleep(1)
start_time = time.perf_counter()
response_timed = requests.get(BASE_URL, timeout=TIMEOUT)
end_time = time.perf_counter()
duration_manual = end_time - start_time
print("Ex7 - Durata masurata cu time.perf_counter():", duration_manual, "secunde")
print("Ex7 - Durata raportata de response.elapsed:", response_timed.elapsed.total_seconds(), "secunde")

# Ex8
time.sleep(1)
try:
    import bs4
    print("Ex8 - Modulul bs4 este deja instalat.")
except ImportError:
    print("Ex8 - Modulul lipseste. Instalati modulul cu: pip install beautifulsoup4")
