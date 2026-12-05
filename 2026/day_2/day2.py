from collections import Counter
from itertools import pairwise

with open("puzzle_input.txt") as f:
    program = f.read().strip()

INDEX = {c: i for i, c in enumerate("roygbv")}

def distance(start, end):
    return (INDEX[end] - INDEX[start] - 1) % 6 + 1

def travel(program):
    return sum(distance(a, b) for a, b in pairwise("r" + program))

part1_solution = travel(program)

# Part 1 Solution: 3397
print(f"Part 1 Solution: {part1_solution}")

# Greedy: repeat the current color, else step back one color (r→v→b→g→y→o)
counts = Counter(program)
part2_solution = travel(''.join(c * counts[c] for c in 'rvbgyo'))

# Part 2 Solution: 5515
print(f"Part 2 Solution: {part2_solution}")
