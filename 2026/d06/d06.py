import sys

from graphviz import Graph

weights = {}
highlight = {"1", "2", "3", "2026"}


def weight(u, v):
    return weights.get(frozenset((u, v)), 1)


path = sys.argv[1]
g = Graph(strict=True, engine="neato")
g.attr(overlap="false")
for line in open(path).read().split():
    u, _, rest = line.partition("-")
    g.node(u)
    for v in filter(None, rest.split(",")):
        g.node(v)
        w = weight(u, v)
        g.edge(u, v, len=str(w), label=str(w))

for n in highlight:
    g.node(n, style="filled", fillcolor="gold", penwidth="2")

out = g.render(path.rsplit(".", 1)[0], format="png", cleanup=True)
print(f"wrote {out}")
