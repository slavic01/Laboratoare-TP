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

import csv
from datetime import datetime

results = webtools.check_paths(url, ["/", "/robots.txt", "/sitemap.xml"])
with open("report.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["path", "status", "checked_at"])
    for path, status in results.items():
        writer.writerow([path, status, datetime.now().isoformat()])
print("Ex49 - Salvat in report.csv")

webtools.site_report(url)
