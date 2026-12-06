
with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

def min_num_instructions(barcode):
    # Keep increasing the distance/min_num_instructions until the set of all
    # values in the barcode that are `distance` apart starting from barcode[0]
    # has size at most 1. This needs to be checked starting from barcode[0]
    # through barcode[distance-1] and it needs to be true for every set. When
    # this is true, the known values `distance` apart are all the same and thus
    # a window of size `distance` could cover the entire barcode if repeated if
    # necessary. We exclude "?" from the set because any value could go there.
    for distance in range(1, len(barcode) + 1):
        if all(len(set(barcode[offset::distance]) - {'?'}) <= 1 for offset in range(distance)):
            return distance

part1_solution = sum(min_num_instructions(barcode) for barcode in puzzle_input)

# Part 1 Solution: 8039
print(f"Part 1 Solution: {part1_solution}")

part2_solution = min_num_instructions("".join(puzzle_input))

# Part 2 Solution: 1765
print(f"Part 2 Solution: {part2_solution}")
