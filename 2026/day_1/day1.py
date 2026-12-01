from collections import Counter
import math

with open("puzzle_input.txt", "r") as puzzle_input:
    puzzle_input = puzzle_input.read().split()

counts = Counter(puzzle_input).most_common() 

part1_solution = math.prod([int(part_id) for part_id, _ in counts[:3]])

# Part 1 Solution: 182499840
print(f"Part 1 Solution: {part1_solution}")

part2_solution = math.prod([int(part_id) for part_id, _ in counts[-3:]])

# Part 2 Solution: 138043584
print(f"Part 2 Solution: {part2_solution}")
