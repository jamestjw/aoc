from collections import defaultdict

inp = open(0).read().strip().splitlines()
grid = [list(l) for l in inp]

tree_coords = [
    (i, j) for i in range(len(grid)) for j in range(len(grid[0])) if grid[i][j] == "#"
]
tree_coords = set(tree_coords)

tree_by_row = defaultdict(lambda: list())
tree_by_col = defaultdict(lambda: list())

squares = set()

for i, j in tree_coords:
    tree_by_row[i].append((i, j))
    tree_by_col[j].append((i, j))

for i, j in tree_coords:
    same_row = [coords for coords in tree_by_row[i] if coords[1] != j]
    same_col = [coords for coords in tree_by_col[j] if coords[0] != i]

    for _, j2 in same_row:
        for i2, _ in same_col:
            if abs(i2 - i) == abs(j2 - j) and (i2, j2) in tree_coords:
                squares.add(tuple(sorted(((i, j), (i, j2), (i2, j), (i2, j2)))))


print(len(squares))


rotated_sqs = set()

for i1, j1 in tree_coords:
    for i2, j2 in tree_coords - {(i1, j1)}:
        dj = j2 - j1
        di = i2 - i1

        (i3, j3) = (i1 + dj, j1 - di)
        (i4, j4) = (i2 + dj, j2 - di)

        if tree_coords.issuperset({(i3, j3), (i4, j4)}):
            rotated_sqs.add(tuple(sorted(((i1, j1), (i2, j2), (i3, j3), (i4, j4)))))

print(len(rotated_sqs))
