MASK = 0xFFFF

def val(wires: dict[str, int], tok: str) -> int:
    return int(tok) if tok.isdigit() else wires[tok]


def exec_inst(wires: dict[str, int], i: list[str]):
    if i[1] == "AND":
        wires[i[4]] = val(wires, i[0]) & val(wires, i[2])
    elif i[1] == "OR":
        wires[i[4]] = val(wires, i[0]) | val(wires, i[2])
    elif i[0] == "NOT":
        wires[i[3]] = ~val(wires, i[1]) & MASK
    elif i[1] == "LSHIFT":
        wires[i[4]] = (val(wires, i[0]) << int(i[2])) & MASK
    elif i[1] == "RSHIFT":
        wires[i[4]] = val(wires, i[0]) >> int(i[2])
    else:
        wires[i[2]] = val(wires, i[0])


def run_booklet(lines: list[str]) -> int:
    wires: dict[str, int] = dict()
    changed = 1
    executed: set[str] = set()
    while changed:
        changed = 0
        for line in lines:
            if line in executed:
                continue
            i = line.split(' ')
            try:
                exec_inst(wires, i)
            except KeyError:
                continue
            changed = 1
            executed.add(line)

    return wires['a']

if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw = file.read().strip().split('\n')

    part1 = run_booklet(raw)

    for idx, line in enumerate(raw):
        if line.endswith("-> b"):
            raw[idx] = f"{part1} -> b"
            break

    part2 = run_booklet(raw)

    print(f"part1: {part1}")
    print(f"part2: {part2}")
