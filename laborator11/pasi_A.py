from arsenal.windows.inventar import (Proces, Eveniment, procese_din_json)

print("--- A1 ---")
p = Proces(3120, "update.exe", "ana", r"C:\Users\ana\AppData\Local\Temp\update.exe")
print(p.pid, p.nume)
print(p)

print("--- A2 ---")
print(p.e_suspect())

print("--- A3 ---")
e = Eveniment(4625, "warning", "Security", "administrator", "An account failed to log on")
print(e)
print(e.e_suspect())

print("--- A4 ---")
procese = procese_din_json("arsenal/windows/start/procese.json")
print("procese:", len(procese))
print("suspecte:", sum(1 for p in procese if p.e_suspect()))
