# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
BASE_URL = "https://cybercor.org"

import webtools

print("Ex44 - Titlu:", webtools.get_title(webtools.fetch(BASE_URL).text))
