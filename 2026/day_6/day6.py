from collections import defaultdict, deque

with open("puzzle_input.txt") as f:
    puzzle_input = f.read().splitlines()

def make_graph(puzzle_input):
    graph = defaultdict(set)
    for line in puzzle_input:
        a, rest = line.split("-")
        for b in rest.split(","):
            graph[a].add(b)
            graph[b].add(a)
    return graph

# You can use this (currently unused) function to solve part 1. Since we
# need to figure out coordinates for part 2 anyway, I removed this function
# since we can compute the center from the coordinates easily, thus saving a
# BFS traversal.
def center(graph):
    edge = [light_id for light_id in graph if len(graph[light_id]) < 4]
    visited = set(edge)
    queue = deque(edge)
    # Remove the outermost ring of lights. The last light removed is the
    # innermost light.
    while queue:
        light_id = queue.popleft()
        for neighbor_light_id in graph[light_id]:
            if neighbor_light_id not in visited:
                visited.add(neighbor_light_id)
                queue.append(neighbor_light_id)
    return light_id

def bfs(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        item = queue.popleft()
        for neighbor in graph[item]:
            if neighbor not in distances:
                distances[neighbor] = distances[item] + 1
                queue.append(neighbor)
    return distances

def positions(graph):
    corners = [item for item in graph if len(graph[item]) == 2]
    distances1 = bfs(graph, corners[0])
    grid_width = min(distances1[corner] for corner in corners[1:])
    adjacent_corner = next(corner for corner in corners if distances1[corner] == grid_width)
    distances2 = bfs(graph, adjacent_corner)
    # distances1 and distances2 have the same x value since they are adjacent
    # and we are calling that adjacent axis x.
    # distance1 = x + y
    # distance2 = x + (grid_width - y)
    # Solving for x and y:
    # x = (distance1 + distance2 - grid_width) / 2
    # y = (distance1 - distance2 + grid_width) / 2
    coords = {
        item: (
            (distances1[item] + distances2[item] - grid_width) // 2,
            (distances1[item] - distances2[item] + grid_width) // 2,
        )
        for item in graph
    }
    return coords

graph = make_graph(puzzle_input)
coords = positions(graph)

# The middle light is halfway along both axes.
middle = max(x for x, y in coords.values()) // 2
part1_solution = next(light_id for light_id, xy in coords.items() if xy == (middle, middle))

# Part 1 Solution: 1625
print(f"Part 1 Solution: {part1_solution}")

# Alternatives that handle any affine transform (not just flips/rotations):
# - Matrix: solve A = Q·P⁻¹ from the offsets of lights 2 and 3 from light 1.
# - Barycentric: write light_id as an area-weighted average of lights 1-3,
#   then apply the same weights to the target coordinates.
ORIENTATIONS = [
    lambda x, y: (x, y),
    lambda x, y: (-x, y),
    lambda x, y: (x, -y),
    lambda x, y: (-x, -y),
    lambda x, y: (y, x),
    lambda x, y: (-y, x),
    lambda x, y: (y, -x),
    lambda x, y: (-y, -x),
]

def place(coords, targets, answer_light_id):
    # Try all 8 flips/rotations. Shift so light 1 lands on its target, then
    # keep the orientation that puts every target light in the right spot.
    for orient in ORIENTATIONS:
        x, y = orient(*coords["1"])
        shift_x, shift_y = targets["1"][0] - x, targets["1"][1] - y
        placed = {}
        for light_id in [*targets, answer_light_id]:
            x, y = orient(*coords[light_id])
            placed[light_id] = (x + shift_x, y + shift_y)
        if all(placed[light_id] == target for light_id, target in targets.items()):
            return placed[answer_light_id]


targets = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
transformed_coords_2026 = place(coords, targets, "2026")
part2_solution = ",".join(map(str, transformed_coords_2026))

# Part 2 Solution: 27,54
print(f"Part 2 Solution: {part2_solution}")
