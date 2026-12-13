import re
import numpy as np

with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

def all_items(line):
    return re.findall(r"[A-Z]+", line)

names = sorted(set(name for line in puzzle_input for name in all_items(line)))
index = {name: i for i, name in enumerate(names)}

# A @ positions = B. B has two columns for the x and y values.
A = np.zeros((len(puzzle_input), len(names)))
B = np.zeros((len(puzzle_input), 2))
for row, line in enumerate(puzzle_input):
    item_idxs = [index[item] for item in all_items(line)]
    a = item_idxs[0]
    coords = [int(x) for x in re.findall(r"[-+]?\d+", line)]
    if "is at" in line:
        # A is at x,y -> A = (x, y)
        A[row, a] = 1
        B[row] = coords
    elif "from" in line:
        # A is dx,dy from B -> A - B = (dx, dy)
        b = item_idxs[1]
        A[row, a] = 1
        A[row, b] = -1
        B[row] = coords
    else:
        # A is between B and C -> 2A - B - C = 0
        b = item_idxs[1]
        c = item_idxs[2]
        A[row, a] = 2
        A[row, b] = -1
        A[row, c] = -1

# positions = np.linalg.lstsq(A, B)[0].round().astype(int)
# Below is faster than the above via some math. Using scipy.sparse.csr_matrix(A)
# and spsolve is practically instant, but importing scipy adds like 75ms!
positions = (A.T @ np.linalg.solve(A @ A.T, B)).round().astype(int)

def get_position(item):
    return ",".join(map(str, positions[index[item]]))

part1_solution = get_position("SHOVEL")

# Part 1 Solution: 14770,18422
print(f"Part 1 Solution: {part1_solution}")

part2_solution = get_position("X")

# Part 2 Solution: 10783,16349
print(f"Part 2 Solution: {part2_solution}")
