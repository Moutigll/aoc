import heapq
from collections import deque
from typing import Callable, Iterator, TypeAlias

Grid: TypeAlias = list[str]
Ports: TypeAlias = dict[str, tuple[int, int]]
Distances: TypeAlias = dict[tuple[str, str], int]

PORT_NAMES: tuple[str, ...] = ("N", "S", "W", "E")
DIRECTIONS: tuple[tuple[int, int], ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))
OPPOSITE: dict[str, str] = {"N": "S", "S": "N", "W": "E", "E": "W"}
# When you step out through a port, you enter the neighbor on the opposite side.
NEIGHBOR_OFFSET: dict[str, tuple[int, int]] = {
    "N": (-1, 0), "S": (1, 0), "W": (0, -1), "E": (0, 1),
}

# Meta-graph node: (row_in_block, col_in_block, port_name)
Node: TypeAlias = tuple[int, int, str]


# ---------------------------------------------------------------------------
# Input parsing
# ---------------------------------------------------------------------------

def parse_rooms(path: str) -> dict[str, tuple[Grid, Grid]]:
    """
    Parse the puzzle input.

    Returns a dict mapping room name -> (recursive_diagram, mundane_diagram),
    where each diagram is a list of strings (rows).
    """
    with open(path, encoding="utf-8") as file:
        raw = file.read().strip()

    grids: dict[str, tuple[Grid, Grid]] = {}
    for block in raw.split("\n\n\n"):
        header, rec_txt, mun_txt = block.split("\n\n")
        name = header.split('"')[1]  # header is: Room "X":
        assert len(name) == 1, f"Unexpected room name: {name!r}"
        grids[name] = (rec_txt.split("\n"), mun_txt.split("\n"))

    assert "T" in grids, "Root room 'T' is missing from the input"
    return grids


# ---------------------------------------------------------------------------
# Level-0 distances: BFS inside a single mundane room
# ---------------------------------------------------------------------------

def find_ports(mundane: Grid) -> Ports:
    """
    Locate the four openings of a mundane room by scanning its four borders.

    We do not hardcode any geometry: the input may have any M, and the port
    may sit anywhere along the border.
    """
    M = len(mundane)
    return {
        "N": next((0, c) for c in range(M) if mundane[0][c] == "."),
        "S": next((M - 1, c) for c in range(M) if mundane[M - 1][c] == "."),
        "W": next((r, 0) for r in range(M) if mundane[r][0] == "."),
        "E": next((r, M - 1) for r in range(M) if mundane[r][M - 1] == "."),
    }


def internal_distances(mundane: Grid, ports: Ports) -> Distances:
    """
    BFS inside a mundane room from each port.

    Returns a 4x4 matrix: distances[(p1, p2)] = minimal number of steps to
    go from port p1 to port p2 while staying inside the room. -1 if p2 is
    not reachable from p1 (the room has several disconnected components).
    """
    M = len(mundane)
    result: Distances = {}

    for p1 in PORT_NAMES:
        sr, sc = ports[p1]
        assert mundane[sr][sc] == ".", f"Port {p1!r} is not on an empty cell"

        dist: list[list[int]] = [[-1] * M for _ in range(M)]
        dist[sr][sc] = 0
        queue: deque[tuple[int, int]] = deque([(sr, sc)])

        while queue:
            r, c = queue.popleft()
            for dr, dc in DIRECTIONS:
                nr, nc = r + dr, c + dc
                if (0 <= nr < M and 0 <= nc < M
                        and mundane[nr][nc] == "." and dist[nr][nc] == -1):
                    dist[nr][nc] = dist[r][c] + 1
                    queue.append((nr, nc))

        for p2 in PORT_NAMES:
            r2, c2 = ports[p2]
            result[(p1, p2)] = dist[r2][c2]

    return result


# ---------------------------------------------------------------------------
# Dijkstra on the meta-graph
# ---------------------------------------------------------------------------

def dijkstra(
    start: Node,
    neighbors: Callable[[Node], Iterator[tuple[Node, int]]],
) -> dict[Node, int]:
    """
    Standard Dijkstra.
    """
    dist: dict[Node, int] = {start: 0}
    heap: list[tuple[int, Node]] = [(0, start)]

    while heap:
        d, node = heapq.heappop(heap)

        # Stale entry? Skip it. `node` is guaranteed to be in `dist`
        # because we only push after assigning dist[nbr] = nd.
        if d > dist[node]:
            continue

        for nbr, w in neighbors(node):
            nd = d + w
            if nbr not in dist or nd < dist[nbr]:
                dist[nbr] = nd
                heapq.heappush(heap, (nd, nbr))

    return dist


# ---------------------------------------------------------------------------
# Recursive composition: one hierarchical level at a time
# ---------------------------------------------------------------------------

def compose_level(
    sub_distances: dict[str, Distances],
    recursive_diagram: Grid,
) -> Distances:
    """
    Compute the distance matrix of a block at level k+1, given the matrices
    of its level-k sub-blocks.

    A level-(k+1) block is an R x R grid of level-k sub-blocks, where the
    sub-block at (r, c) has type recursive_diagram[r][c].

    The four macro-ports of the block are the cardinal ports of the
    "central" sub-block on each side:
      - W macro-port = W port of sub-block (R//2, 0)
      - E macro-port = E port of sub-block (R//2, R-1)
      - N macro-port = N port of sub-block (0, R//2)
      - S macro-port = S port of sub-block (R-1, R//2)
    """
    R = len(recursive_diagram)

    macro_nodes: dict[str, Node] = {
        "W": (R // 2, 0, "W"),
        "E": (R // 2, R - 1, "E"),
        "N": (0, R // 2, "N"),
        "S": (R - 1, R // 2, "S"),
    }

    def neighbors(node: Node) -> Iterator[tuple[Node, int]]:
        """Yield (neighbor_node, weight) for all edges from `node`."""
        r, c, port = node

        # Internal edge: switch port within the same sub-block.
        sub_type = recursive_diagram[r][c]
        sub_d = sub_distances[sub_type]
        for other in PORT_NAMES:
            if other == port:
                continue
            w = sub_d[(port, other)]
            if w >= 0:
                yield (r, c, other), w

        # External edge: step out through `port`, enter the neighbor block
        # through the facing port.
        dr, dc = NEIGHBOR_OFFSET[port]
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < R:
            yield (nr, nc, OPPOSITE[port]), 1

    result: Distances = {}
    for src_port, src_node in macro_nodes.items():
        dist = dijkstra(src_node, neighbors)
        for dst_port, dst_node in macro_nodes.items():
            if dst_node in dist:
                result[(src_port, dst_port)] = dist[dst_node]
            else:
                result[(src_port, dst_port)] = -1
    return result

def solve(grids: dict[str, tuple[Grid, Grid]], expansions: int) -> int:
    """
    Compute the answer.

    `expansions` is the number of recursive expansions requested by the
    puzzle (8 for this problem). The pipeline is:

      1. Compute level-0 distances (a single mundane room per type).
      2. Repeat `expansions` times: compose one hierarchical level.
      3. One last composition using T's recursive diagram gives the final
         block (8 expansions followed by a mundane deployment).
      4. The answer is the distance from the W macro-port to the E macro-port.
    """
    # Level 0: a single mundane room per type.
    level: dict[str, Distances] = {}
    for name, (_, mundane) in grids.items():
        level[name] = internal_distances(mundane, find_ports(mundane))

    # One hierarchical composition per expansion.
    for _ in range(expansions):
        level = {
            name: compose_level(level, recursive)
            for name, (recursive, _) in grids.items()
        }

    # Final composition: the outermost block is T's recursive diagram,
    # whose cells are the level-`expansions` blocks computed above.
    final = compose_level(level, grids["T"][0])
    return final[("W", "E")]


if __name__ == "__main__":
    grids = parse_rooms("input.txt")
    print(f"R = {len(grids['T'][0])}, M = {len(grids['T'][1])}")
    answer = solve(grids, expansions=8)
    print(f"Answer: {answer}")
