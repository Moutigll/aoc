import re


if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip().split('\n')

    nice: list[str] = []
    nice2: list[str] = []
    for line in raw:
        if len(re.findall(r"[aeiou]", line)) > 2 \
            and not re.search(r"ab|cd|pq|xy", line) \
            and re.search(r"(.)\1", line):
            nice.append(line)
        if re.search(r"(.).\1", line) and re.search(r"(..).*\1", line):
            nice2.append(line)

    print(f"part1: {len(nice)}")
    print(f"part2: {len(nice2)}")
