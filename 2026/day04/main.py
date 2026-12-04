def min_instructions(barcode: str) -> int:
    # We cant have a barcode smaller than all the diff char in it
    min_len = len(set(barcode) - {'?'})
    min_len = max(1, min_len) # If only ? then we have to use at least on char, whathever it is

	# For every size from the smallest possible try to find one without any contradiction
    for length in range(min_len, len(barcode) + 1):
        pattern = ['?'] * length
        for i, char in enumerate(barcode):
            if char == '?':
                continue
            if pattern[i % length] != '?' and pattern[i % length] != char:
                break # Contradiction two different char at the same place
            pattern[i % length] = char
        else:
            return length

    return len(barcode)


if __name__ == "__main__":
    with open("input.txt") as file:
        lines = file.read().strip().splitlines()

    part1 = sum(min_instructions(line) for line in lines)
    part2 = min_instructions("".join(lines))

    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")
