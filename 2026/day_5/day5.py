
with open("puzzle_input.txt") as f:
    BUTTONS = f.read().split()

def compile_button(button):
    b = button[1:-1]
    if b == 'oct': return lambda d: int(oct(d)[2:])
    if b == 'bksp': return lambda d: d // 10
    if b[0] == '*': k = int(b[1:]); return lambda d: d * k
    if b[0] == '/': k = int(b[1:]); return lambda d: d // k
    if '->' in b:
        A, B = b.split('->'); return lambda d: int(str(d).replace(A, B))
    return lambda d: int(str(d) + b)

BUTTON_FUNCTIONS = [compile_button(b) for b in BUTTONS]

def reachable(max_presses=None):
    seen = {0}
    frontier = [0]
    presses = 0
    while frontier and presses != max_presses:
        next_frontier = []
        for display in frontier:
            for f in BUTTON_FUNCTIONS:
                new_display = f(display)
                if new_display <= 9999 and new_display not in seen:
                    seen.add(new_display)
                    next_frontier.append(new_display)
        frontier = next_frontier
        presses += 1
    return seen

part1_solution = sum(reachable(max_presses=3))

# Part 1 Solution: 21660
print(f"Part 1 Solution: {part1_solution}")

part2_solution = sum(reachable())

# Part 2 Solution: 41762945
print(f"Part 2 Solution: {part2_solution}")
