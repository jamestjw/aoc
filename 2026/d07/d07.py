import math
import sys
from collections import defaultdict
from dataclasses import astuple, dataclass
from itertools import product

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

rules: dict[str, list[Rule]] = defaultdict(list)
for name, rule in parsed:
    rules[name].append(rule)

offsets_from = defaultdict(list)
betweens = defaultdict(list)
for name, rule in parsed:
    match rule:
        case Offset(dx, dy, base):
            offsets_from[base].append((name, dx, dy))
        case Between(left, right):
            betweens[left].append((name, right))
            betweens[right].append((name, left))


def variants(name: str, rule: Rule):
    yield (name, *astuple(rule))
    if isinstance(rule, Between):
        yield (name, rule.right, rule.left)


parent: dict[str, str] = {}


def root(name: str) -> str:
    parent.setdefault(name, name)
    while parent[name] != name:
        parent[name] = parent[parent[name]]
        name = parent[name]
    return name


for (key1, rule1), (key2, rule2) in product(parsed, parsed):
    if type(rule1) is not type(rule2):
        continue
    t1 = (key1, *astuple(rule1))
    for t2 in variants(key2, rule2):
        diffs = [(a, b) for a, b in zip(t1, t2) if a != b]
        if len(diffs) == 1 and isinstance(diffs[0][0], str):
            a, b = diffs[0]
            parent[root(a)] = root(b)

aliases: dict[str, set[str]] = defaultdict(set)
for name in list(parent):
    aliases[root(name)].add(name)


def group(name: str) -> set[str]:
    return aliases.get(root(name)) or {name}


def reverse_engineer(wanted: str, seen: frozenset[str]) -> tuple[int, int] | None:
    names = group(wanted)
    for name in names:
        for owner, dx, dy in offsets_from[name]:
            if (pos := find(owner, seen)) is not None:
                return pos[0] - dx, pos[1] - dy
    for name in names:
        for mid, side in betweens[name]:
            if (m := find(mid, seen)) is not None and (o := find(side, seen)) is not None:
                # midpoints are floored, so this can be 1 below the true coordinate
                return 2 * m[0] - o[0], 2 * m[1] - o[1]
    return None


def evaluate(rule: Rule, seen: frozenset[str]) -> tuple[int, int] | None:
    match rule:
        case At(x, y):
            return x, y
        case Between(left, right):
            if (l := find(left, seen)) is None or (r := find(right, seen)) is None:
                return None
            return (l[0] + r[0]) // 2, (l[1] + r[1]) // 2
        case Offset(dx, dy, base):
            if (b := find(base, seen)) is None:
                return None
            return b[0] + dx, b[1] + dy


def find(wanted: str, seen: frozenset[str] = frozenset()) -> tuple[int, int] | None:
    if wanted in seen:
        return None
    names = group(wanted)
    seen = seen | names
    for name in names:
        for rule in rules.get(name, []):
            if (pos := evaluate(rule, seen)) is not None:
                return pos
    return reverse_engineer(wanted, seen)

print(find("SHOVEL"))
print(find("X"))
