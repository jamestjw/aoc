from math import prod

inp = open(0).read().strip().splitlines()
inp = [int(i) for i in inp]

counts = {}
for i in inp:
    counts[i] = 1 + (counts.get(i) or 0)

res1 = sorted(list(counts.items()), key=lambda x: x[1], reverse=True)[:3]
res2 = sorted(list(counts.items()), key=lambda x: x[1], reverse=False)[:3]

print(prod([i for i, _ in res1]))
print(prod([i for i, _ in res2]))
