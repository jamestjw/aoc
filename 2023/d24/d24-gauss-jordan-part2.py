"""Solve for the rock trajectory from the hailstone trajectories.

For hailstone i, let p_i and v_i be its position and velocity. Let r and u
be the rock's position and velocity, and t_i their collision time:

    r + t_i u = p_i + t_i v_i

Thus r - p_i is parallel to u - v_i, so:

    (r - p_i) x (u - v_i) = 0

Expanding gives:

    r x u - r x v_i - p_i x u + p_i x v_i = 0

Subtract the expanded equation for hailstone j from the one for hailstone i.
The nonlinear term r x u cancels:

    r x (v_i - v_j) + (p_i - p_j) x u
        = p_i x v_i - p_j x v_j

Set dp = p_i - p_j, dv = v_i - v_j, and b = p_i x v_i - p_j x v_j.
Use hailstone 0 as i and each other hailstone as j. For r = (r_x, r_y, r_z)
and u = (u_x, u_y, u_z), the three scalar equations are:

    r_y dv_z - r_z dv_y + dp_y u_z - dp_z u_y = b_x
    r_z dv_x - r_x dv_z + dp_z u_x - dp_x u_z = b_y
    r_x dv_y - r_y dv_x + dp_x u_y - dp_y u_x = b_z

These equations are linear in the six components of r and u. Solve them with
exact rational arithmetic.

The cross-product equations are necessary but do not enforce a shared,
nonnegative collision time. Check each solved trajectory against the original
collision equations. For each hailstone and coordinate k, compute

    t_i = (p_i_k - r_k) / (u_k - v_i_k)

when the denominator is nonzero. Require all computed times for that hailstone
to agree, and require the time to be a nonnegative integer. Then print the sum
of the rock's position coordinates.
"""

import re
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from lib.linalg.gauss_jordan import GaussJordan, Var


Hailstone = tuple[int, int, int, int, int, int]


def cross(a: tuple[int, int, int], b: tuple[int, int, int]) -> tuple[int, int, int]:
    ax, ay, az = a
    bx, by, bz = b
    return ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx


hailstones: list[Hailstone] = []
for line in Path(sys.argv[1]).read_text().splitlines():
    x, y, z, vx, vy, vz = map(int, re.findall(r"-?\d+", line))
    hailstones.append((x, y, z, vx, vy, vz))

rx, ry, rz = Var("rx"), Var("ry"), Var("rz")
vx, vy, vz = Var("vx"), Var("vy"), Var("vz")
solver = GaussJordan()

anchor_x, anchor_y, anchor_z, anchor_vx, anchor_vy, anchor_vz = hailstones[0]
anchor_position = (anchor_x, anchor_y, anchor_z)
anchor_velocity = (anchor_vx, anchor_vy, anchor_vz)
anchor_cross = cross(anchor_position, anchor_velocity)

for hailstone in hailstones[1:]:
    x, y, z, vx_i, vy_i, vz_i = hailstone
    position = (x, y, z)
    velocity = (vx_i, vy_i, vz_i)
    dp = tuple(a - b for a, b in zip(anchor_position, position))
    dv = tuple(a - b for a, b in zip(anchor_velocity, velocity))
    rhs = tuple(a - b for a, b in zip(anchor_cross, cross(position, velocity)))
    dpx, dpy, dpz = dp
    dvx, dvy, dvz = dv
    rhs_x, rhs_y, rhs_z = rhs

    solver.add(ry * dvz - rz * dvy + dpy * vz - dpz * vy == rhs_x)
    solver.add(rz * dvx - rx * dvz + dpz * vx - dpx * vz == rhs_y)
    solver.add(rx * dvy - ry * dvx + dpx * vy - dpy * vx == rhs_z)

solution = solver.solve("rx", "ry", "rz", "vx", "vy", "vz")
rock_position = tuple(solution[name] for name in ("rx", "ry", "rz"))
rock_velocity = tuple(solution[name] for name in ("vx", "vy", "vz"))

if any(value.denominator != 1 for value in (*rock_position, *rock_velocity)):
    raise ValueError("rock position and velocity must be integers")

for hailstone in hailstones:
    x, y, z, vx_i, vy_i, vz_i = hailstone
    position = (x, y, z)
    velocity = (vx_i, vy_i, vz_i)
    times: list[Fraction] = []
    for rock_p, rock_v, hail_p, hail_v in zip(
        rock_position, rock_velocity, position, velocity
    ):
        relative_velocity = rock_v - hail_v
        relative_position = hail_p - rock_p
        if relative_velocity == 0:
            if relative_position != 0:
                raise ValueError("rock trajectory does not intersect every hailstone")
        else:
            times.append(Fraction(relative_position, relative_velocity))

    time: Fraction = times[0] if times else Fraction(0)
    if any(other_time != time for other_time in times) or time < 0:
        raise ValueError("rock trajectory does not intersect every hailstone")
    if time.denominator != 1:
        raise ValueError("collision times must be integers")

print(sum(rock_position))
