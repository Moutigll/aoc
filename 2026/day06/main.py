import math
from collections import defaultdict, Counter
from typing import Callable


# Target coordinates for IDs 1, 2, 3 (from the puzzle statement).
EXT: dict[int, tuple[int, int]] = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}

SYMMETRIES: list[tuple[str, Callable[[int, int], tuple[int, int]]]] = [
    ("identity",             lambda x, y: ( x,  y)),
    ("rotate 90°",           lambda x, y: ( y, -x)),
    ("rotate 180°",          lambda x, y: (-x, -y)),
    ("rotate 270°",          lambda x, y: (-y,  x)),
    ("reflect vertical",     lambda x, y: (-x,  y)),
    ("reflect horizontal",   lambda x, y: ( x, -y)),
    ("reflect main diagonal",lambda x, y: ( y,  x)),
    ("reflect anti-diagonal",lambda x, y: (-y, -x)),
]

def compatible(case: tuple[int, int], degree: int, k: int) -> bool:
    """Return True if a node of the given degree can sit on `case` in a KxK grid.

    A grid cell is a corner if both coordinates are on an edge (degree 2),
    a side cell if exactly one coordinate is on an edge (degree 3),
    an interior cell otherwise (degree 4).
    """
    x, y = case
    on_edge_x = (x == 0 or x == k - 1)
    on_edge_y = (y == 0 or y == k - 1)
    n_edges = int(on_edge_x) + int(on_edge_y)  # 0, 1 or 2

    if n_edges == 2:          # corner
        return degree == 2
    if n_edges == 1:          # side
        return degree == 3
    return degree == 4        # interior

def free_cells_around(
    case: tuple[int, int],
    degree: int,
    k: int,
    occupied: set[tuple[int, int]],
) -> set[tuple[int, int]]:
    """Return the free, degree-compatible cells orthogonally adjacent to `case`."""
    x, y = case
    out: set[tuple[int, int]] = set() # List of unique valid coo for the light
    for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if not (0 <= c[0] < k and 0 <= c[1] < k): # Outside of sqaure
            continue
        if c in occupied:
            continue
         # Force nodes that are edges or corners to be on edges or corners
        if not compatible(c, degree, k):
            continue
        out.add(c)
    return out

def find_transform(
    grid: dict[int, tuple[int, int]],
    ext: dict[int, tuple[int, int]],
) -> tuple[Callable[[int, int], tuple[int, int]], tuple[int, int]]:
    """Find the symmetry + translation that maps grid[1..3] onto ext[1..3].

    Returns (symmetry, translation) such that for every reference point p:
        ext[p] == symmetry(*grid[p]) + translation
    Raises ValueError if no candidate matches all three points.
    """
    # Work in vectors relative to point 1, so translation drops out of the test.
    p1 = grid[1]
    u_int = (grid[2][0] - p1[0], grid[2][1] - p1[1])
    v_int = (grid[3][0] - p1[0], grid[3][1] - p1[1])

    e1 = ext[1]
    u_ext = (ext[2][0] - e1[0], ext[2][1] - e1[1])
    v_ext = (ext[3][0] - e1[0], ext[3][1] - e1[1])

    for name, sym in SYMMETRIES:
        if sym(*u_int) == u_ext and sym(*v_int) == v_ext:
            sx, sy = sym(*p1)
            translation = (e1[0] - sx, e1[1] - sy)
            print(f"\nMatched symmetry: {name}")
            print(f"Translation     : {translation}")
            return sym, translation

    raise ValueError("No symmetry matches the 3 reference points")

if __name__ == "__main__":
    with open("input.txt") as file:
        lines = file.read().strip().split('\n')

    # --- Build the undirected graph ---
    adj: dict[int, set[int]] = defaultdict(set)
    for line in lines:
        left, right = line.split('-', 1)
        u = int(left)
        for v in map(int, right.split(',')):
            adj[u].add(v)
            adj[v].add(u) # undirected: add both directions

    # --- Sanity checks: the graph must be a k×k grid ---
    deg = Counter(len(v) for v in adj.values())
    n = len(adj)
    k = math.isqrt(n) # Lenght of square side

    assert k * k == n, f"Not a square grid: {n} nodes, k={k}"
    assert deg[2] == 4, f"Expected 4 corners (deg 2), got {deg[2]}"
    assert deg[3] == 4 * (k - 2), f"Expected {4*(k-2)} side nodes (deg 3), got {deg[3]}"
    assert deg[4] == (k - 2) ** 2, f"Expected {(k-2)**2} interior nodes (deg 4), got {deg[4]}"

    n_edges = sum(len(v) for v in adj.values()) // 2
    expected_edges = 2 * k * (k - 1)
    assert n_edges == expected_edges, f"Expected {expected_edges} edges, got {n_edges}"

    print(f"Grid      : {k} x {k}  ({n} nodes)")
    print(f"Edges     : {n_edges}")
    print(f"Corners   : {deg[2]:4d}  (deg 2)")
    print(f"Sides     : {deg[3]:4d}  (deg 3)")
    print(f"Interior  : {deg[4]:4d}  (deg 4)")
    print(f"Center    : position ({k//2}, {k//2})  (0-indexed)")

    # --- Seed: one corner + its two neighbours ---
    # Any of the 4 symmetries of the grid gives the same centre, so we can
    # pick the corner orientation arbitrarily.
    grid: dict[int, tuple[int, int]] = {}
    corners = [node for node, nb in adj.items() if len(nb) == 2]
    start = corners[0]
    grid[start] = (0, 0) # top-left corner
    a, b = adj[start] # its two neighbours
    grid[a] = (1, 0) # arbitrary orientation since center is the same
    grid[b] = (0, 1)

    # Like grid but to easily know wich coordinates are already occupied
    occupied: set[tuple[int, int]] = set(grid.values())

    # --- Constraint propagation ---
    # Repeatedly place any unplaced node whose already-placed neighbours
    # jointly allow exactly one free cell. This avoids the greedy BFS
    # blocking on ambiguous interior nodes.
    while True:
        placed_this_round = 0
        for light, neighborhood in adj.items(): # Try for every lights we know
            if light in grid: # Already placed, skip
                continue

            # Intersect the candidate sets imposed by each placed neighbour.
            allowed: set[tuple[int, int]] | None = None
            for neighbor in neighborhood:
                if neighbor not in grid: # Not placed yet cant be used
                    continue
                cells = free_cells_around(grid[neighbor], len(neighborhood), k, occupied)
                # Only keep squares that all neighbors allow
                allowed = cells if allowed is None else (allowed & cells)
                if not allowed: # No need to try further
                    break

            # Only place when the placement is fully forced (exactly one cell).
            if allowed is not None and len(allowed) == 1:
                cell = next(iter(allowed))
                grid[light] = cell
                occupied.add(cell)
                placed_this_round += 1

        if placed_this_round == 0: # We cant place light anymore, stop.
            break

    assert len(grid) == n, f"Only placed {len(grid)}/{n} lights"
    center = (k // 2, k // 2)
    part1 = next(light for light, cell in grid.items() if cell == center)

    # --- PART 2 ---
    sym, translation = find_transform(grid, EXT)
    

    px, py = grid[2026]
    sx, sy = sym(px, py)
    part2 = (sx + translation[0], sy + translation[1])
    

    # --- Answers ---
    print(f"\nCenter light ID: {part1}")
    print(f"Light 2026 is at {part2}")
