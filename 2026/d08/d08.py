import math
import sys

OFFSET = 100_000_000_000_000


def block_start(i: int, seed_len: int) -> int:
    # P(i) = seed_len + (1 + 2 + ... + i) = seed_len + i(i+1)/2
    return seed_len + i * (i + 1) // 2


def block_index(p: int, seed_len: int) -> int:
    # solving i(i+1)/2 <= p - seed_len
    return (math.isqrt(8 * (p - seed_len) + 1) - 1) // 2


def char_at(p: int, seed: str) -> str:
    while p >= len(seed):
        i = block_index(p, len(seed))
        k = p - block_start(i, len(seed))
        p = 2 * i - k
    return seed[p]


lines = open(sys.argv[1]).read().strip().splitlines()
[seed, start, length] = [l.split(": ")[1] for l in lines]
start = int(start) + OFFSET
length = int(length)

print("".join(char_at(start - 1 + j, seed) for j in range(int(length))))
