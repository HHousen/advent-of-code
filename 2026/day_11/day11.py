
with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

acc = 2026

for line in puzzle_input:
    if " if " in line:
        line += " else acc"
    exec(line)

part1_solution = acc

# Part 1 Solution: 8326563
print(f"Part 1 Solution: {part1_solution}")

inf = float("inf")

def overlap(a, b, c, d):
    # Overlap of two regions (a, b) and (c, d). Or [] if no overlap.
    lo, hi = max(a, c), min(b, d)
    return [(lo, hi)] if lo <= hi else []

def merge(intervals):
    output = []
    for lo, hi in sorted(intervals):
        if output and lo <= output[-1][1] + 1:  # new range touches/overlaps the last kept range
            # Extend the range. Or keep it the same if the new range is entirely
            # within the last kept range.
            output[-1] = (output[-1][0], max(output[-1][1], hi))
        else:  # no overlap? keep the range as is
            output.append((lo, hi))
    return output

intervals = [(2026, 2026)]
for line in reversed(puzzle_input):
    instruction, _, if_condition = line.partition(" if ")
    _, _, x, _, y = instruction.split()

    if x == "acc":  # acc = acc + y
        d = int(y)
        revert = lambda lo, hi: (lo - d, hi - d)
    else:  # acc = x - acc
        d = int(x)
        revert = lambda lo, hi: (d - hi, d - lo)

    if not if_condition:
        intervals = [revert(lo, hi) for lo, hi in intervals]
        continue

    _, comparator, value = if_condition.split()
    value = int(value)
    applies = (-inf, value - 1) if comparator == "<" else (value + 1, inf)
    skips = (value, inf) if comparator == "<" else (-inf, value)

    new_intervals = [o for lo, hi in intervals for o in overlap(*revert(lo, hi), *applies)]
    new_intervals += [o for lo, hi in intervals for o in overlap(lo, hi, *skips)]
    intervals = merge(new_intervals)

part2_solution = sum(hi - lo + 1 for lo, hi in intervals)

# Part 2 Solution: 133540831879376
print(f"Part 2 Solution: {part2_solution}")
