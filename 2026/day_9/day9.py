
with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

U = (0, -1)
D = (0, 1)
L = (-1, 0)
R = (1, 0)

DIRECTIONS = {
    '|': frozenset({U,D}),
    '-': frozenset({L,R}),
    'F': frozenset({D,R}),
    '7': frozenset({D,L}),
    'L': frozenset({U,R}),
    'J': frozenset({U,L}),
    '.': frozenset({U,D,L,R}),
    '#': frozenset()
}
DIRECTIONS_REV = {v: k for k, v in DIRECTIONS.items()}
COSTS = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13, '.': 0, "#": 0}

graph = {
    (x, y): {(x + dx, y + dy) for dx, dy in DIRECTIONS[item]}
    for y, row in enumerate(puzzle_input)
    for x, item in enumerate(row)
}

def solve(graph, p2=False):
    graph = graph.copy()
    # Only nodes with more than 2 possible neighbors still need solving.
    undetermined = [coords for coords, neighbors in graph.items() if len(neighbors) > 2]
    changed = True
    while changed:
        changed = False
        still_undetermined = []
        for coords in undetermined:
            allowed_neighbors = graph[coords]
            all_new_neighbors = set()
            satisfied_neighbors = set()
            for neighbor in allowed_neighbors:
                # If we can connect the current node at `coords` to `neighbor`
                # (due to the for loop) and that neighbor can connect back to
                # the current node (what the if below checks), then that connection
                # is valid and can be kept.
                if coords in graph.get(neighbor, ()):
                    all_new_neighbors.add(neighbor)
                    # If the neighbor has exactly 2 valid neighbors itself, then
                    # that neighbor is satisfied and we know what piece it must
                    # be: the one that connects those two valid neighbors, one
                    # of which must be the current node. If a neighbor is fully
                    # determined and points at us, our connection to it is forced.
                    if len(graph[neighbor]) == 2:
                        satisfied_neighbors.add(neighbor)
            if len(satisfied_neighbors) == 2:
                # If exactly two of the current node's neighbors are satisfied, then
                # the current node must connect those two neighbors and we know
                # what piece goes in the current node's position.
                graph[coords] = satisfied_neighbors
            elif p2 and len(satisfied_neighbors) == 1 and len(all_new_neighbors) > 2:
                # If we are solving part 2, add one new rule to prevent the
                # premature formation of closed loops. Trace from our current
                # node through all satisfied nodes that link to it (starting
                # from the one forced neighbor). If our path ends (no more
                # satisfied nodes to go to) at a node that can be connected to
                # by our current node at `coords`, then remove that ending node
                # from the valid neighbors of our current node since connecting
                # to it would create a loop. We check `len(all_new_neighbors) > 2`
                # to allow the final loop that connects everything to close.
                # If more than 2 neighbors could still link to us, then some
                # node outside the chain is still undetermined.
                prev, cur = coords, satisfied_neighbors.pop()
                while len(graph[cur]) == 2:
                    # cur is satisfied with exactly 2 neighbors. We are currently
                    # at prev. Remove prev from cur's neighbors to get its other
                    # neighbor. Prepare for the next loop: Jump to cur so the prev
                    # of our next iteration is the current cur, and set the new
                    # cur to the current cur's other neighbor.
                    prev, cur = cur, (graph[cur] - {prev}).pop()

                graph[coords] = all_new_neighbors - {cur}
            else:
                # If we cannot use the current node's neighbors to determine
                # what should go in its place, then simply update the neighbors
                # list for the current node based on our earlier rule that the
                # current node still needs to be able to connect to the neighbor
                # and the neighbor still needs to be able to connect to the
                # current node. This may fully determine the current node.
                graph[coords] = all_new_neighbors

            if graph[coords] != allowed_neighbors:
                changed = True
            if len(graph[coords]) > 2:
                still_undetermined.append(coords)
        undetermined = still_undetermined
    return graph

def print_time(graph):
    total_cost = 0
    for (x, y), allowed_neighbors in graph.items():
        allowed_diff = frozenset((nx - x, ny - y) for nx, ny in allowed_neighbors)
        try:
            item = DIRECTIONS_REV[allowed_diff]
        except KeyError:
            continue
        base_cost = COSTS[item]
        cost = base_cost * (1 + y + 1000 * x)
        total_cost += cost

    return total_cost

solved_graph = solve(graph)
part1_solution = print_time(solved_graph)

# Part 1 Solution: 8008943636
print(f"Part 1 Solution: {part1_solution}")

part2_solution = print_time(solve(solved_graph, p2=True))

# Part 2 Solution: 8781517763
print(f"Part 2 Solution: {part2_solution}")
