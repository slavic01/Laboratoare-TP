"""Programul complet din Partea 7: raport pentru fiecare adresă din PATHS.

Rulare:  python main.py
"""
from httptools import PATHS, report


def main():
    # 1. Raport pentru fiecare adresă; adăugăm adresa în dicționar ca s-o putem afișa.
    results = []
    for path in PATHS:
        rep = report(path)
        rep["path"] = path
        results.append(rep)

    # 2. Doar paginile cu status 200, cea mai lentă prima.
    reusite = [r for r in results if r["status"] == 200]
    for r in sorted(reusite, key=lambda r: r["seconds"], reverse=True):
        print(f"{r['path']} -> {r['status']}, {r['seconds']:.2f} secunde")

    # 3. Totaluri: orice altceva decât 200 (inclusiv 404 și timeout) e eșuat.
    print(f"Reușite: {len(reusite)} | Eșuate: {len(results) - len(reusite)}")


if __name__ == "__main__":
    main()
