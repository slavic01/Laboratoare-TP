from collections import Counter
from arsenal.aparare.detector import suspecti

c = Counter({"203.0.113.9": 13, "198.51.100.7": 2})
print(suspecti(c))
print(suspecti(c, prag=2))
