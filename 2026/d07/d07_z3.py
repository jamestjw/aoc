import sys
from dataclasses import astuple, dataclass

import z3

lines = open(sys.argv[1]).read().strip().splitlines()


@dataclass(frozen=True)
class At:
    x: int
    y: int


@dataclass(frozen=True)
class Offset:
    dx: int
    dy: int
    base: str


@dataclass(frozen=True)
class Between:
    left: str
    right: str


Rule = At | Offset | Between


def parse(line: str) -> tuple[str, Rule]:
    match line.split():
        case [name, "is", "at", xy]:
            x, y = xy.split(",")
            return name, At(int(x), int(y))
        case [name, "is", dxy, "from", base]:
            dx, dy = dxy.split(",")
            return name, Offset(int(dx), int(dy), base)
        case [name, "is", "between", left, "and", right]:
            return name, Between(left, right)
    raise ValueError(line)


parsed = [parse(line) for line in lines]

names = {n for n, _ in parsed} | {
    d for _, r in parsed for d in astuple(r) if isinstance(d, str)
}
pos = {n: (z3.Real(f"{n}_x"), z3.Real(f"{n}_y")) for n in names}

solver = z3.Solver()
for name, rule in parsed:
    px, py = pos[name]
    match rule:
        case At(x, y):
            solver.add(px == x, py == y)
        case Offset(dx, dy, base):
            bx, by = pos[base]
            solver.add(px == bx + dx, py == by + dy)
        case Between(left, right):
            for p, l, r in zip(pos[name], pos[left], pos[right]):
                solver.add(2 * p == l + r)

if solver.check() != z3.sat:
    sys.exit("rules are contradictory")

model = solver.model()


def solve(name: str) -> tuple[z3.RatNumRef, ...] | None:
    values = tuple(model.eval(c) for c in pos[name])
    for c, v in zip(pos[name], values):
        solver.push()
        solver.add(c != v)
        unique = solver.check() == z3.unsat
        solver.pop()
        if not unique:
            return None
    return values


for name in ("SHOVEL", "X"):
    if name in pos:
        print(name, solve(name))
