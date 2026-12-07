import math
import re

# Each equation is (coeffs, rhs) representing: sum(coeff * loc) = rhs
Equation = tuple[dict[str, int], int]


def solve_linear(equations: list[Equation], target: str = "X") -> dict[str, int]:
    """Solve a 1D linear system of location equations via Gaussian elimination.

    Defers pivoting on `target` so intermediate dependencies cancel out first,
    allowing back-substitution to isolate every solvable location.
    """
    pivots: dict[str, Equation] = {}

    # --- Forward elimination ---
    for coeffs, rhs in equations:
        row = {loc: c for loc, c in coeffs.items() if c != 0}
        val = rhs

        while row:
            # Keep `target` (e.g. "X") un-pivoted as long as other variables exist.
            var = min(row, key=lambda v: (v == target, v))

            if var not in pivots:
                g = math.gcd(val, *row.values())
                if g > 1:
                    row = {loc: c // g for loc, c in row.items()}
                    val //= g
                pivots[var] = (row, val)
                break

            # Eliminate `var` using its existing pivot row.
            p_row, p_val = pivots[var]
            scale_curr = row[var]
            scale_piv = p_row[var]

            next_row: dict[str, int] = {}
            for loc in set(row) | set(p_row):
                c = row.get(loc, 0) * scale_piv - p_row.get(loc, 0) * scale_curr
                if c != 0:
                    next_row[loc] = c

            val = val * scale_piv - p_val * scale_curr
            row = next_row

    # --- Back-substitution ---
    known: dict[str, int] = {}
    while True:
        solved_this_round = 0
        for row, val in pivots.values():
            rem = val
            unknowns: list[tuple[str, int]] = []

            for loc, c in row.items():
                if loc in known:
                    rem -= c * known[loc]
                else:
                    unknowns.append((loc, c))

            # Only assign when a row has a single remaining unknown.
            if len(unknowns) == 1:
                loc, c = unknowns[0]
                known[loc] = rem // c
                solved_this_round += 1

        if solved_this_round == 0:
            break

    return known


if __name__ == "__main__":
    with open("input.txt") as file:
        lines = file.read().strip().split("\n")

    # --- Parse instructions into independent X and Y equation systems ---
    eqs_x: list[Equation] = []
    eqs_y: list[Equation] = []

    for line in lines:
        parts = re.split(r"[ ,]+", line.strip())
        loc = parts[0]

        if parts[2] == "at":  # loc = coord
            eqs_x.append(({loc: 1}, int(parts[3])))
            eqs_y.append(({loc: 1}, int(parts[4])))
        elif parts[2] == "between":  # 2*loc - a - b = 0
            a, b = parts[3], parts[5]
            eqs_x.append(({loc: 2, a: -1, b: -1}, 0))
            eqs_y.append(({loc: 2, a: -1, b: -1}, 0))
        else:  # loc - src = delta
            dx, dy, src = int(parts[2]), int(parts[3]), parts[5]
            eqs_x.append(({loc: 1, src: -1}, dx))
            eqs_y.append(({loc: 1, src: -1}, dy))

    # --- Solve both axes ---
    sol_x = solve_linear(eqs_x)
    sol_y = solve_linear(eqs_y)

    part1 = (sol_x["SHOVEL"], sol_y["SHOVEL"])
    part2 = (sol_x["X"], sol_y["X"])

    # --- Answers ---
    print(f"SHOVEL is at : {part1[0]},{part1[1]}")
    print(f"X is at      : {part2[0]},{part2[1]}")
