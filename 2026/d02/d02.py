from collections import Counter

seq = list("roygbv")


def dist(start, to):
    if start == to:
        return len(seq)

    return (seq.index(to) - seq.index(start)) % len(seq)


inp = open(0).read().strip().splitlines()

for prog in inp:
    curr = "r"
    total = 0
    for p in prog:
        total += dist(curr, p)
        curr = p
    print(total)

for prog in inp:
    counts = Counter(prog)
    curr = "r"
    total = 0

    for _ in range(len(prog)):
        candidates = [(dist(curr, p), p) for p in seq if p in counts and counts[p] > 0]
        [(score, p), *_] = sorted(candidates, reverse=True)
        counts[p] -= 1
        total += score
        curr = p

    print(total)
