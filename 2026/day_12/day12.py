import heapq

with open("puzzle_input.txt") as f:
    puzzle_input = f.read()

def make_room(room):
    return {(x, y): value for x, row in enumerate(room.splitlines()) for y, value in enumerate(row)}

rooms = {}
for room_set in puzzle_input.split("\n\n\n"):
    name = room_set[6]
    _, recursive, mundane = room_set.split("\n\n")
    rooms[name] = (make_room(recursive), make_room(mundane))

N = int(len(rooms["T"][0]) ** 0.5)  # rooms are N by N
U, D, L, R = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS = [U, D, L, R]
# Door side/direction to coordinates
DOOR_CELL = {U: (0, N // 2), D: (N - 1, N // 2), L: (N // 2, 0), R: (N // 2, N - 1)}
OPPOSITE = {U: D, D: U, L: R, R: L}

def dijkstra(start, neighbors):
    # `start` is coords of start node
    # `neighbors` is a function that returns pairs of (next_node, cost) for traveling
    # to next_node (coords) for `cost`.
    distances, heap = {}, [(0, start)]
    while heap:
        distance, node = heapq.heappop(heap)
        if node in distances:
            continue
        distances[node] = distance
        for next_node, cost in neighbors(node):
            if next_node not in distances:
                heapq.heappush(heap, (distance + cost, next_node))
    return distances

def mundane_table(grid):
    # Get the shortest-path distance from every door to every other door in the
    # form {door_a: {door_b: distance}} so you can do distance_a_to_b = table[door_a][door_b].
    # A missing entry means that path A->B is blocked off.
    def neighbors(position):
        x, y = position
        for dx, dy in DIRECTIONS:
            next_node = (x + dx, y + dy)
            if grid.get(next_node) == ".":
                yield next_node, 1
    table = {}
    for door_a in DIRECTIONS:
        distances = dijkstra(DOOR_CELL[door_a], neighbors)
        table[door_a] = {door_b: distances[DOOR_CELL[door_b]] for door_b in DIRECTIONS if door_a != door_b and DOOR_CELL[door_b] in distances}
    return table

def recursive_table(grid, tables):
    # A recursive room is a grid of sub-rooms. We build a graph where each node
    # is (sub-room position, which of its 4 doors). There are two kinds of edges:
    # 1. Move across a sub-room from door a to b. Cost is determined by the
    #    previous iteration for that sub-room type, so its tables[sub_room][a][b].
    # 2. Move through a doorway. Travel from the left door of a room to the right
    #    door of a neighboring room (or top to bottom or reversed etc). Cost is 1.
    def neighbors(node):
        # Yield node, cost = (position, door), distance
        position, door_a = node
        name = grid[position]
        distances_to_other_doors = tables[name][door_a].items()
        for door_b, distance in distances_to_other_doors:
            yield (position, door_b), distance  # move from door_a to door_b
        # Move one space through the door to `next_position`, landing you on 
        # the new grid at the opposite door (for instance, door R brings you to door L)
        x, y = position
        dx, dy = door_a
        next_position = (x + dx, y + dy)
        if next_position in grid:
            yield (next_position, OPPOSITE[door_a]), 1

    def outer_door(side):
        # `side` is a direction. Return the node for the outermost side center
        # letter, and the door along that side.
        return (DOOR_CELL[side], side)

    # Same shape as the mundane table: {from_side: {to_side: distance}}
    # Paths are reversible (A->B costs the same as B->A), so running from three
    # sides covers all six pairs and we fill in both directions at once.
    table = {side: {} for side in DIRECTIONS}
    for from_side in DIRECTIONS[:-1]:
        distances = dijkstra(outer_door(from_side), neighbors)
        for to_side in DIRECTIONS:
            if from_side != to_side and outer_door(to_side) in distances:
                table[from_side][to_side] = table[to_side][from_side] = distances[outer_door(to_side)]
    return table

# This problem is made solvable due to a property of the `puzzle_input`: You can
# only enter a room (recursive or not) in the middle cell on each side. With this
# we can build the solution one layer at a time.
# Some mundane rooms have no valid path from some door to any other door (some
# doors connect to others but some don't). For some rooms, there may be no path
# at all. For all recursive mode rooms, all the letters on the outside edge have
# no valid path from the outside of the room inward, except for the middle room
# on all sides. Thus, we only have to worry about the middle letter/grid on each
# side for every level of the recursive expansion.
# See this for more info: https://www.reddit.com/r/adventofcode/comments/1yivsbb/comment/19tzxitrjew0x/
tables = {name: mundane_table(mundane_grid) for name, (_, mundane_grid) in rooms.items()}
for _ in range(1 + 8):  # recursive deployment of room T, followed by 8 recursive expansions
    tables = {name: recursive_table(recursive_grid, tables) for name, (recursive_grid, _) in rooms.items()}

part1_solution = tables["T"][L][R]  # left door to right door

# Part 1 Solution: 809333875420282
print(f"Part 1 Solution: {part1_solution}")
