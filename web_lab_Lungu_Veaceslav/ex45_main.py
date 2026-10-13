# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"

import requests
from webtools import get_title, security_headers

html = requests.get(BASE_URL, timeout=10).text
print("Ex45 - Titlu:", get_title(html))
print("Ex45 - Antete de securitate:", security_headers(BASE_URL))
