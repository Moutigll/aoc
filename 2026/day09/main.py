from collections import deque
from itertools import combinations, product

# Cardinal direction vectors: (delta_row, delta_col)
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

# Single source of truth: the two exit directions for each trace shape
DIRS_FROM_SHAPE: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {
    "|": (UP, DOWN),
    "-": (LEFT, RIGHT),
    "F": (DOWN, RIGHT),
    "7": (DOWN, LEFT),
    "L": (UP, RIGHT),
    "J": (UP, LEFT),
}

# Automatically inverted lookup: maps a pair of directions back to its shape
SHAPE_FROM_DIRS: dict[frozenset[tuple[int, int]], str] = {
    frozenset(dirs): shape for shape, dirs in DIRS_FROM_SHAPE.items()
}

# Shapes a neighbor at (dr, dc) must have to connect into our current tile
CONNECTS_TO_US: dict[tuple[int, int], set[str]] = {
    UP:    {"|", "F", "7"},  # Top neighbor must point down
    DOWN:  {"|", "L", "J"},  # Bottom neighbor must point up
    LEFT:  {"-", "F", "L"},  # Left neighbor must point right
    RIGHT: {"-", "7", "J"},  # Right neighbor must point left
}

# Base print duration in microseconds for each trace shape
PRINT_TIMES: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def get_valid_shapes(grid: list[list[str]], row: int, col: int) -> list[str]:
    """Return a list of all legal trace shapes for a damaged tile at (row, col)."""
    max_row = len(grid) - 1
    max_col = len(grid[0]) - 1
    forced_dirs: set[tuple[int, int]] = set()
    possible_dirs: list[tuple[int, int]] = []

    for direction in (UP, DOWN, LEFT, RIGHT):
        nr, nc = row + direction[0], col + direction[1]

        # Out-of-bounds neighbors cannot connect
        if not (0 <= nr <= max_row and 0 <= nc <= max_col):
            continue

        tile = grid[nr][nc]

        # Obstructions block any trace connection
        if tile == "#":
            continue

        # Known neighbor pointing at us forces a connection in this direction
        if tile in CONNECTS_TO_US[direction]:
            forced_dirs.add(direction)
            possible_dirs.append(direction)
        # Unknown neighbor ('.') could potentially connect
        elif tile == ".":
            possible_dirs.append(direction)

    # Contradiction: more than 2 required connections, or fewer than 2 available exits
    if len(forced_dirs) > 2 or len(possible_dirs) < 2:
        return []

    # Generate all 2-direction combinations that satisfy every forced connection
    return [
        SHAPE_FROM_DIRS[frozenset(pair)]
        for pair in combinations(possible_dirs, 2)
        if forced_dirs.issubset(pair)
    ]


def has_premature_loop(
    grid: list[list[str]],
    start_row: int,
    start_col: int,
    total_track_tiles: int,
) -> bool:
    """
    Check if placing a tile at (start_row, start_col) closes a small isolated loop
    before every non-obstruction tile on the board is connected.
    """
    start_shape = grid[start_row][start_col]
    dr, dc = DIRS_FROM_SHAPE[start_shape][0]

    prev_r, prev_c = start_row, start_col
    curr_r, curr_c = start_row + dr, start_col + dc
    steps = 1

    while (curr_r, curr_c) != (start_row, start_col):
        tile = grid[curr_r][curr_c]

        # Reached an unresolved tile: the path is still open, not a closed loop
        if tile == ".":
            return False

        # Follow the wire to the only exit that isn't the tile we just came from
        for next_dr, next_dc in DIRS_FROM_SHAPE[tile]:
            nr, nc = curr_r + next_dr, curr_c + next_dc
            if (nr, nc) != (prev_r, prev_c):
                prev_r, prev_c = curr_r, curr_c
                curr_r, curr_c = nr, nc
                steps += 1
                break

    # Back at the start: invalid sub-loop if fewer tiles were visited than the full board
    return steps < total_track_tiles


def propagate(
    grid: list[list[str]],
    total_track_tiles: int | None = None,
    initial_seeds: list[tuple[int, int]] | None = None,
) -> bool:
    """
    Propagate forced deductions using a targeted queue of affected neighbors.
    If initial_seeds is provided, only evaluates neighbors of those modified cells.
    If total_track_tiles is provided, also rejects premature closed sub-loops.
    Returns False if a contradiction is detected, True otherwise.
    """
    rows, cols = len(grid), len(grid[0])

    if initial_seeds is not None:
        queue: deque[tuple[int, int]] = deque(
            (r + dr, c + dc)
            for r, c in initial_seeds
            for dr, dc in (UP, DOWN, LEFT, RIGHT)
            if 0 <= r + dr < rows and 0 <= c + dc < cols and grid[r + dr][c + dc] == "."
        )
    else:
        queue = deque(
            (r, c) for r, c in product(range(rows), range(cols)) if grid[r][c] == "."
        )

    in_queue: set[tuple[int, int]] = set(queue)

    while queue:
        row, col = queue.popleft()
        in_queue.discard((row, col))

        if grid[row][col] != ".":
            continue

        valid = get_valid_shapes(grid, row, col)

        # Dead-end: no valid shape exists for this tile
        if len(valid) == 0:
            return False

        # Forced deduction: only one valid shape possible
        if len(valid) == 1:
            grid[row][col] = valid[0]
            if (
                total_track_tiles is not None
                and has_premature_loop(grid, row, col, total_track_tiles)
            ):
                return False

            # Enqueue only the unresolved neighbors of the newly solved tile
            for dr, dc in (UP, DOWN, LEFT, RIGHT):
                nr, nc = row + dr, col + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] == "."
                    and (nr, nc) not in in_queue
                ):
                    queue.append((nr, nc))
                    in_queue.add((nr, nc))

    return True


def backtrack(grid: list[list[str]], total_track_tiles: int) -> list[list[str]] | None:
    """
    Solve the remaining grid using recursive search with Minimum Remaining Values (MRV).
    Returns the completed grid, or None if the current branch leads to a dead-end.
    """
    rows, cols = len(grid), len(grid[0])
    best_cell: tuple[int, int] | None = None
    best_choices: list[str] = []

    # 1. Find the unresolved '.' tile with the fewest valid options (MRV heuristic)
    for row, col in product(range(rows), range(cols)):
        if grid[row][col] == ".":
            valid = get_valid_shapes(grid, row, col)
            if len(valid) == 0:
                return None
            if best_cell is None or len(valid) < len(best_choices):
                best_cell = (row, col)
                best_choices = valid
                # Can't do better than 2 choices for an unresolved cell, stop scanning early
                if len(best_choices) == 2:
                    break

    # 2. Base case: no '.' left on the grid -> puzzle solved!
    if best_cell is None:
        return grid

    # 3. Branching: try each valid shape on a shallow row-copy of the grid
    r, c = best_cell
    for shape in best_choices:
        next_grid = [row[:] for row in grid]
        next_grid[r][c] = shape

        # Immediately reject if this guess closes a sub-loop
        if has_premature_loop(next_grid, r, c, total_track_tiles):
            continue

        # Propagate only around the newly modified cell
        if not propagate(next_grid, total_track_tiles, initial_seeds=[(r, c)]):
            continue

        result = backtrack(next_grid, total_track_tiles)
        if result is not None:
            return result

    return None


def compute_print_time(grid: list[list[str]]) -> int:
    """Calculate the total print time in microseconds for all known traces."""
    return sum(
        PRINT_TIMES[cell] * (1 + row_idx + 1000 * col_idx)
        for row_idx, row in enumerate(grid)
        for col_idx, cell in enumerate(row)
        if cell in PRINT_TIMES
    )


if __name__ == "__main__":
    with open("input.txt") as file:
        grid = [list(line) for line in file.read().strip().split("\n")]

    # --- PART 1: Pure constraint propagation ---
    propagate(grid)
    print(f"part1: {compute_print_time(grid)}")

    # --- PART 2: Backtracking + Single-loop constraint ---
    total_track_tiles = sum(cell != "#" for row in grid for cell in row)
    solved_grid = backtrack([row[:] for row in grid], total_track_tiles)

    if solved_grid is not None:
        print(f"part2: {compute_print_time(solved_grid)}")
    else:
        print("No valid single-loop solution found.")
