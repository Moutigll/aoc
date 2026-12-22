from typing import NamedTuple, TypeAlias

Loc: TypeAlias = str
Distance: TypeAlias = int
Cities: TypeAlias = list[Loc]
DistanceMatrix: TypeAlias = list[list[Distance]]
Index: TypeAlias = dict[Loc, int]
DP: TypeAlias = list[list[int]]

class Graph(NamedTuple):
    # Set of each cities
    cities: Cities
    # Dict to associate unique index for each cities
    i: Index
    # Matrix to get distance to each cities from each cities
    matrix: DistanceMatrix
    # Total number of cities
    n: int


def parse(raw: list[str]) -> Graph:
    edges: list[list[str]] = [line.split() for line in  raw]

    # Built two set with the two cities in each edges and sort them into a list to be deterministic
    cities: Cities = sorted({e[0] for e in edges} | {e[2] for e in edges})
    index: Index = {c: i for i, c in enumerate(cities)} # Dict to associate an index to each cities

    n = len(cities)
    matrix: DistanceMatrix = [[0] * n for _ in range(n)]

    for e in edges:
        i: int = index[e[0]]
        j: int = index[e[2]]
        d: Distance = int(e[-1])
        matrix[i][j] = d
        matrix[j][i] = d

    return Graph(cities, index, matrix, n)

def held_karp(matrix: DistanceMatrix, n: int, minimize: bool) -> int:
    """
    Held-Karp bottom-up.

    dp[mask][v] = best distance to visit cities
    from `mask` and FINISH in `v`.
    """

    INF: int = 10**18
    size: int = 1 << n
    ALL: int = size - 1

    # dp[mask][v] : mask on axe 0 (2^n), v on axe 1 (n)
    dp: DP = [[INF] * n for _ in range(size)]

    # Base case: mask = {v} -> distance 0 (départ libre en v)
    for v in range(n):
        dp[1 << v][v] = 0

    # Fill masks in increasing numeric order.
    # prev_mask = mask ^ (1 << v) is always < mask, so already computed.
    for mask in range(1, size):
        for v in range(n):
            if not (mask & (1 << v)):
                continue  # v must be in mask
            if mask == (1 << v):
                continue  # base case already filled
            prev_mask: int = mask ^ (1 << v)  # mask \ {v}
            best: int = INF if minimize else -INF

            for u in range(n):
                if not (prev_mask & (1 << u)):
                    continue  # u must be in prev_mask
                candidate: int = dp[prev_mask][u] + matrix[u][v]
                if minimize:
                    if candidate < best:
                        best = candidate
                else:
                    if candidate > best:
                        best = candidate

            dp[mask][v] = best

    if minimize:
        return min(dp[ALL][v] for v in range(n))
    else:
        return max(dp[ALL][v] for v in range(n))

if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip().splitlines()

    graph = parse(raw)

    print(f"part1: {held_karp(graph.matrix, graph.n, True)}")
    print(f"part2: {held_karp(graph.matrix, graph.n, False)}")
