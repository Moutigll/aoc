import heapq
from collections import deque
from pathlib import Path

Coord = tuple[int, int]
Grid = list[str]

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


def find_robots_and_exits(grid: Grid) -> tuple[list[Coord], list[Coord]]:
    robots: list[Coord] = []
    shelters: list[Coord] = []

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            if cell == "@":
                robots.append((x, y))
            elif cell == "S":
                shelters.append((x, y))

    return robots, shelters


def build_shelter_distance_map(grid: Grid, shelters: list[Coord]) -> dict[Coord, int]:
    """Multi-source reverse BFS from all shelters: maps every walkable tile to its nearest shelter distance."""
    # Start simultaneously from all shelters at distance 0
    queue: deque[Coord] = deque(shelters)
    distances: dict[Coord, int] = {shelter: 0 for shelter in shelters}

    while queue:
        x, y = queue.popleft()
        curr_dist = distances[(x, y)]

        for dx, dy in (UP, DOWN, LEFT, RIGHT):
            nx, ny = x + dx, y + dy
            nxt = (nx, ny)
            if grid[ny][nx] != "#" and nxt not in distances:
                distances[nxt] = curr_dist + 1
                queue.append(nxt)

    return distances


def heuristic(state: tuple[Coord, ...], distance_map: dict[Coord, int]) -> int:
    """Estimates remaining steps as the max individual shortest distance among all robots."""
    return max((distance_map[pos] for pos in state), default=0)


def solve_part1(
    grids: list[Grid],
    region_entities: list[tuple[list[Coord], list[Coord]]],
    distance_maps: list[dict[Coord, int]],
) -> int:
    tot = 1
    for (_, (robots, _)), dist_map in zip(zip(grids, region_entities), distance_maps):
        # Each robot's shortest path is already stored in dist_map
        tot *= sum(dist_map[robot] for robot in robots)
    return tot


def solve_part2(
    grids: list[Grid],
    region_entities: list[tuple[list[Coord], list[Coord]]],
    distance_maps: list[dict[Coord, int]],
) -> int:
    tot = 1
    for grid, (robots, _), dist_map in zip(grids, region_entities, distance_maps):
        # Immutable snapshot of all robots' starting positions; used as a dict key and heap element
        start_state: tuple[Coord, ...] = tuple(robots)

        # Estimated minimum instructions needed from the initial positions
        start_h = heuristic(start_state, dist_map)

        # Min-heap storing (f_score, g_score, state) so heapq always pops the most promising state first:
        # - f_score = g_score + heuristic (total estimated cost from start to goal)
        # - g_score = actual broadcast instructions sent so far
        priority_queue: list[tuple[int, int, tuple[Coord, ...]]] = [(start_h, 0, start_state)]

        # Tracks the lowest g_score found so far for each visited joint state to prune suboptimal paths
        best_g: dict[tuple[Coord, ...], int] = {start_state: 0}

        while priority_queue:
            f_score, g_score, state = heapq.heappop(priority_queue)

            # Since f_score = g_score + heuristic, equality means heuristic == 0
			# (all robots are at distance 0, i.e., on a shelter)
            if f_score == g_score:
                tot *= g_score
                break

            # Skip stale queue entries if we already found
			# a strictly shorter path to this exact robot configuration
            if g_score > best_g.get(state, float("inf")):
                continue

            next_g = g_score + 1

            for dx, dy in (UP, DOWN, LEFT, RIGHT):
                # Simultaneous broadcast move: each robot steps forward if not blocked by '#', else stays put
                next_state = tuple(
                    (x + dx, y + dy) if grid[y + dy][x + dx] != "#" else (x, y)
                    for x, y in state
                )

                # Record and enqueue only if this joint configuration hasn't been reached faster
                if next_g < best_g.get(next_state, float("inf")):
                    best_g[next_state] = next_g
                    next_f = next_g + heuristic(next_state, dist_map)
                    heapq.heappush(priority_queue, (next_f, next_g, next_state))

    return tot


if __name__ == "__main__":
    raw_blocks = Path("input.txt").read_text().strip().split("\n\n")
    grids: list[Grid] = [block.splitlines() for block in raw_blocks]
    region_entities = [find_robots_and_exits(grid) for grid in grids]

    # Precompute shelter distance maps once per region for both Part 1 and Part 2
    distance_maps = [
        build_shelter_distance_map(grid, shelters)
        for grid, (_, shelters) in zip(grids, region_entities)
    ]

    print(f"part1: {solve_part1(grids, region_entities, distance_maps)}")
    print(f"part2: {solve_part2(grids, region_entities, distance_maps)}")
