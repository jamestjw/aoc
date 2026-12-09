import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from lib.linalg.gauss_jordan import GaussJordan, Var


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


lines = Path(sys.argv[1]).read_text().strip().splitlines()
parsed = [parse(line) for line in lines]

names = {name for name, _ in parsed}
for _, rule in parsed:
    match rule:
        case Offset(_, _, base):
            names.add(base)
        case Between(left, right):
            names.update((left, right))

positions = {name: (Var(f"{name}_x"), Var(f"{name}_y")) for name in names}

solver = GaussJordan()
for name, rule in parsed:
    x, y = positions[name]
    match rule:
        case At(px, py):
            solver.add(x == px)
            solver.add(y == py)
        case Offset(dx, dy, base):
            base_x, base_y = positions[base]
            solver.add(x == base_x + dx)
            solver.add(y == base_y + dy)
        case Between(left, right):
            left_x, left_y = positions[left]
            right_x, right_y = positions[right]
            solver.add(2 * x == left_x + right_x)
            solver.add(2 * y == left_y + right_y)

target_names = [
    f"{name}_{axis}"
    for name in ("SHOVEL", "X")
    if name in positions
    for axis in ("x", "y")
]
solution = solver.solve(*target_names)

for name in ("SHOVEL", "X"):
    if name in positions:
        x, y = positions[name]
        print(name, (int(solution[x.name]), int(solution[y.name])))
