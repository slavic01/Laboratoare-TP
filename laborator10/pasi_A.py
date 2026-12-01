from arsenal.aparare.parse_auth import esec, citeste_esecuri, pe_ip

print("--- A1 ---")
print(esec("... Failed password for root from 203.0.113.9 port 51230 ssh2"))
print(esec("<linie stricata fara structura>"))

print("--- A2 ---")
esecuri = citeste_esecuri("arsenal/aparare/start/auth.log")
print("esecuri:", len(esecuri))

print("--- A3 ---")
counts = pe_ip(esecuri)
for ip, n in counts.most_common():
    print(f"  {ip}: {n}")
