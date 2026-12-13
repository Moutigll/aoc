if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip()

    count = 0
    count += raw.count('(')
    count -= raw.count(')')

    print(f"part1: {count}")

    count = 0
    for i in range(1, len(raw) + 1):
        if raw[i-1] == '(':
            count += 1
        elif raw[i-1] == ')':
            count -= 1
        if count == -1:
            print(f"part2: {i}")
            break

