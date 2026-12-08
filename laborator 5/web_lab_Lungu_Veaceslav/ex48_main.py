# Laborator: funcții, metode și importuri pe web
# Student: Lungu Veaceslav
import argparse
import webtools

parser = argparse.ArgumentParser(description="Raport despre un site web")
parser.add_argument("url", help="adresa site-ului, de exemplu https://cybercor.org")
args = parser.parse_args()
url = args.url

print("Ex48 - URL primit din linia de comanda:", url)
print("Ex48 - Cod de stare:", webtools.get_status(url))
print("Ex48 - Titlu:", webtools.get_title(webtools.fetch(url).text))
