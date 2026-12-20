import heapq
from collections import deque

with open("puzzle_input.txt") as f:
    puzzle_input = f.read()

regions = [x.splitlines() for x in puzzle_input.split("\n\n")]

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

part1_solution = 1
part2_solution = 1

for region in regions:
    maze = {(x, y): value for x, row in enumerate(region) for y, value in enumerate(row) if value != "#"}
    # moves[p][i] is where a robot at p ends up after moving in DIRECTIONS[i] (no change if blocked)
    idx = {p: i for i, p in enumerate(maze)}
    moves = [[idx.get((x+dx, y+dy), idx[(x, y)]) for (dx, dy) in DIRECTIONS] for (x, y) in maze]

    initial_queue = [idx[position] for position, item in maze.items() if item == "S"]
    queue = deque(initial_queue)
    robots = tuple(idx[position] for position, item in maze.items() if item == "@")
    distances = {position: 0 for position in initial_queue}

    while queue:
        position = queue.popleft()
        for new_pos in moves[position]:
            if new_pos not in distances:
                distances[new_pos] = distances[position] + 1
                queue.append(new_pos)

    min_instructions = sum(distances[position] for position in robots)
    part1_solution *= min_instructions

    # Part 2
    # heuristic = max of distance from each robot's position to its shelter
    # second element is -num_moves so ties on f favor deeper states
    heap = [(max(distances[p] for p in robots), 0, robots)]
    visited = set()
    while heap:
        _, neg_moves, robot_positions = heapq.heappop(heap)
        if all(distances[p] == 0 for p in robot_positions):
            min_instructions = -neg_moves
            break
        if robot_positions in visited:
            continue
        visited.add(robot_positions)
        num_moves = -neg_moves + 1
        for new_robot_positions in zip(*[moves[p] for p in robot_positions]):
            if new_robot_positions not in visited:
                heuristic = max(distances[p] for p in new_robot_positions)
                heapq.heappush(heap, (num_moves + heuristic, -num_moves, new_robot_positions))

    part2_solution *= min_instructions

# Part 1 Solution: 46464897024
print(f"Part 1 Solution: {part1_solution}")

# Part 2 Solution: 937186875
print(f"Part 2 Solution: {part2_solution}")
