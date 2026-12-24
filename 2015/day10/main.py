def count_char(line: str) -> str:
    out = ""
    c: str = line[0]
    i = 0

    for l in line:
        if c == l:
            i += 1
        else:
            out += str(i) + c
            i = 1
            c = l

    out += str(i) + c

    return out


if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        part1 = file.read().strip()

        for i in range(40):
           part1 = count_char(part1) 

        part2 = part1
        for i in range(10):
            part2 = count_char(part2)

    print(f"part1: {len(part1)}")
    print(f"part2: {len(part2)}")
