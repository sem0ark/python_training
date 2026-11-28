from collections import defaultdict
from collections.abc import Mapping, Sequence

print(isinstance([1, 2, 3], Sequence))
print(isinstance({"name": "Ada"}, Mapping))

counts = defaultdict(int)
for letter in "aba":
    counts[letter] += 1
print(len(counts))
