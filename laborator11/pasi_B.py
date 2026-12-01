from arsenal.windows.inventar import Inventar

print("--- B1 ---")
inv = Inventar.din_json("arsenal/windows/start/procese.json")
print("procese:", len(inv))

print("--- B2 ---")
for p in inv.suspecte():
    print(f"  [{p.pid}] {p.nume}  {p.cale}")
print(inv.pe_user())
