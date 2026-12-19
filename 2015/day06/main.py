def parse_point(s: str) -> tuple[int, int]:
    a, b = s.split(',')
    return int(a), int(b)

def set_square(grid: list[list[list[bool | int]]], state: bool, p1: tuple[int, int], p2: tuple[int, int]):
    for x in range(p1[0], p2[0] + 1):
        for y in range(p1[1], p2[1] + 1):
            grid[x][y][0] = state

            if state:
                grid[x][y][1] += 1
            else:
                grid[x][y][1] = max(0, grid[x][y][1] - 1)

def toggle_square(grid: list[list[list[bool | int]]], p1: tuple[int, int], p2: tuple[int, int]):
    for x in range(p1[0], p2[0] + 1):
        for y in range(p1[1], p2[1] + 1):
            grid[x][y][0] = not grid[x][y][0]
            grid[x][y][1] += 2

if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip().split('\n')

    grid = [[[False, 0] for _ in range(1000)] for _ in range(1000)]
    for line in raw:
        l = line.split(' ')
        if l[0] == "toggle":
            p1 = parse_point(l[1])
            p2 = parse_point(l[3])

            toggle_square(grid, p1, p2)
        else:
            p1 = parse_point(l[2])
            p2 = parse_point(l[4])

            set_square(grid, l[1] == "on", p1, p2)

    part1 = sum(cell[0] for row in grid for cell in row)
    part2 = sum(cell[1] for row in grid for cell in row)
    print(f"part1: {part1}")
    print(f"part2: {part2}")
