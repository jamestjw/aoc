import math
import sys

instrs = open(sys.argv[1]).read().strip().split()


def run_instr(curr, instr):
    tmp = curr
    match list(instr[1 : len(instr) - 1]):
        case [digit]:
            if curr == 0:
                curr = int(digit)
            else:
                curr *= 10
                curr += int(digit)
        case ["*", digit]:
            curr *= int(digit)
        case ["/", digit]:
            curr = math.floor(curr / int(digit))
        case [fr, "-", ">", to]:
            curr = int(str(curr).replace(fr, to))
        case ["o", "c", "t"]:
            curr = int(format(curr, "o"))
        case ["b", "k", "s", "p"]:
            curr = curr // 10
        case _:
            raise Exception
    if curr > 9999:
        curr = tmp

    return curr


def run(curr, instrs):
    for instr in instrs:
        curr = run_instr(curr, instr)
    return curr


reachable = set()
for i in range(1, 4):
    import itertools

    for comb in itertools.product(instrs, repeat=i):
        reachable.add(run(0, comb))

print(sum(reachable))

reachable = set()

to_explore = [0]

while to_explore:
    curr = to_explore.pop()

    if curr in reachable:
        continue

    reachable.add(curr)

    for instr in instrs:
        new = run_instr(curr, instr)
        if new == curr:
            continue

        to_explore.append(new)

print(sum(reachable))
