def escape(s: str) -> str:
    return s.replace('\\', '\\\\').replace('"', '\\"')

if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip().split('\n')

    part1 = 0
    part2 = 0

    for line in raw:
        part1 += len(line) - (len(bytes(line, "utf-8").decode("unicode_escape")) - 2)
        part2 += (len(escape(line)) + 2) - len(line)

    print(f"part1: {part1}")
    print(f"part2: {part2}")
