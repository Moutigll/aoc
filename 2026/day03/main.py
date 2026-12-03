def find_squares(y: int, grid: list[str]) -> int:
    squares = 0
    i = grid[y].find('#')
    
    while i != -1:
        j = grid[y].find('#', i + 1)
        while j != -1:
            side = j - i
            if y + side < len(grid):
                if grid[y + side][i] == '#' and grid[y + side][j] == '#':
                    squares += 1
            j = grid[y].find('#', j + 1)
        i = grid[y].find('#', i + 1)
        
    return squares

def find_rot_squares(trees: set[tuple[int, int]]) -> int:
    #sorting guarantee that dx > 0 (and therefore if dx == 0, then dy > 0)
    trees_list = sorted(trees)
    squares = 0

    for i in range(len(trees_list)):
        x1, y1 = trees_list[i]
        for j in range(i + 1, len(trees_list)):
            x2, y2 = trees_list[j]

            dx = x2 - x1
            dy = y2 - y1

            c1 = (x1 - dy, y1 + dx)
            d1 = (x2 - dy, y2 + dx)
            if c1 in trees and d1 in trees:
                squares += 1
                
    #we find 2 sides of each square si divide by 2
    return squares // 2

if __name__ == "__main__":
    with open("input.txt") as file:
        tot = 0
        lines = file.read().strip().split('\n')
        for i in range(len(lines) - 1):
            tot += find_squares(i, lines)

		#part 2
        trees: set[tuple[int, int]] = set()
        for y, line in enumerate(lines):
            for x, ch in enumerate(line):
                if ch == "#":
                    trees.add((x, y))

        print(f"part1: {tot}")
        print(f"part2: {find_rot_squares(trees)}")
