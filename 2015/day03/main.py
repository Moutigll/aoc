if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip()

    houses: set[tuple[int, int]] = {(0, 0)}
    houses2: set[tuple[int, int]] = {(0, 0)}

    pos: tuple[int, int] = (0, 0)
    santa: tuple[int, int] = (0, 0)
    robot_santa: tuple[int, int] = (0, 0)

    for i in range(len(raw)):
        dx, dy = 0, 0
        if raw[i] == '^':
            dy = -1
        elif raw[i] == '<':
            dx = -1
        elif raw[i] == '>':
            dx = 1
        else:
            dy = 1

        pos = (pos[0] + dx, pos[1] + dy)
        houses.add(pos)

        if i % 2:
            santa = (santa[0] + dx, santa[1] + dy)
            houses2.add(santa)
        else:
            robot_santa = (robot_santa[0] + dx, robot_santa[1] + dy)
            houses2.add(robot_santa)

    print(f"part1: {len(houses)}")
    print(f"part2: {len(houses2)}")

