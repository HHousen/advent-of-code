from itertools import combinations

with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

tree_coords = {(x, y) for x, row in enumerate(puzzle_input) for y, cell in enumerate(row) if cell == "#"}

def solve(tree_coords):
    part1_solution = 0
    part2_solution = 0
    # sort for speed so each pair from combinations has x2 >= x1
    points = sorted(tree_coords)
    for (x1, y1), (x2, y2) in combinations(points, 2):
        if y2 <= y1:
            continue
        if x1 == x2:
            side_length = y2 - y1
            if (x1 + side_length, y1) in tree_coords and (x1 + side_length, y2) in tree_coords:
                part1_solution += 1
                part2_solution += 1
        else:  # x2 > x1 and y2 > y1 must be the case because of the sort and continue statement
            dx, dy = x2 - x1, y2 - y1
            if (x2 + dy, y2 - dx) in tree_coords and (x1 + dy, y1 - dx) in tree_coords:
                part2_solution += 1
    return part1_solution, part2_solution

part1_solution, part2_solution = solve(tree_coords)

# Part 1 Solution: 345
print(f"Part 1 Solution: {part1_solution}")

# Part 2 Solution: 1525
print(f"Part 2 Solution: {part2_solution}")
