import math

with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

seed, start, length = [x.split(": ", 1)[1] for x in puzzle_input]
start, length = int(start), int(length)

def triangle(k):
    # Length of string after step k is L + triangle(k).
    return k * (k + 1) // 2

def letter_at(position):
    L = len(seed)
    while position > L:
        # Position within the added letters only. The triangle numbers only count
        # the added letters.
        added_index = position - L
        # `step` is the step at which the character at `position` was written to the string.
        # `step` must satisfy `triangle(step−1) < added_index <= triangle(step)`,
        # aka the character is somewhere in the range of that step.
        # We are working with integers, so we can write `triangle(step−1) <= added_index − 1`
        # We want to find the largest `step` satisfying that inequality. The step
        # cannot be larger because of the upper bound.
        # Let n = added_index − 1. Then:
        # triangle(step−1) <= n
        # step(step−1)/2 <= n
        # step^2-step <= 2n
        # step^2-step+1/4 <= 2n + 1/4        (complete the square)
        # (step-1/2)^2 <= 2n + 1/4
        # (2*step − 1)^2 <= 8n + 1           (multiply by 4)
        # 2*step - 1 <= isqrt(8n + 1)        (isqrt because 2*step − 1 is a non-negative integer)
        # step <= (isqrt(8n + 1) + 1) / 2
        # Thus, the largest `step` we can get is the math.floor of the right-hand side.
        step = (math.isqrt(8*(added_index - 1) + 1) + 1) // 2
        # A block is the string of letters written by `step`.
        # The block starts at `triangle(step-1)+1` (and goes up to `triangle(step)`),
        # so we can easily determine our index within the block.
        index_in_block = added_index - triangle(step-1)
        # Find the `position` that our character was copied from. Step s copied
        # positions s, s+1, …, 2s−1 (near the front of the string) and wrote them reversed:
        # index_in_block: 1    2    3    ... s
        # copied from:    2s-1 2s-2 2s-3 ... s
        position = 2 * step - index_in_block
    return seed[position - 1]

def solve(start):
    return "".join(map(letter_at, range(start, start + length)))

part1_solution = solve(start)

# Part 1 Solution: hfcwjvcpqhvwjpqh
print(f"Part 1 Solution: {part1_solution}")

part2_solution = solve(start + 10**14)

# Part 2 Solution: cwjppcvhfcwjhqhf
print(f"Part 2 Solution: {part2_solution}")
