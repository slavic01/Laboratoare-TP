from arsenal.privesc.enum import *

cai = citeste_linii("arsenal/privesc/start/suid.txt")
print("linii SUID:", len(cai))
print("SUID distincte:", len({nume(c) for c in cai}))
suid = suid_constatari("arsenal/privesc/start/suid.txt")
mari = [c for c in suid if c["risc"] == "mare"]
print(len(suid), "SUID,", len(mari), "cu risc mare")
print(sorted(c["nume"] for c in mari))
