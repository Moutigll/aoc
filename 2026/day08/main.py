import math

ADD = 100_000_000_000_000


def get_char(pos: int, seed: str, seed_len: int) -> str:
    """
    Backtracks from a target index `pos` in the virtually extended string
    until it lands back inside the original `seed`.
    """
    while pos >= seed_len:
        # 1. Total generated characters before `pos`
        generated_offset = pos - seed_len

        # 2. Invert the triangular number using an 8-triangle square of side (2N + 1)
        #    to find how many full steps were completed before `pos`
        discriminant = 1 + 8 * generated_offset
        completed_steps = (-1 + math.isqrt(discriminant)) // 2
        current_step = completed_steps + 1

        # 3. Find where the current step's block starts (area of a 2-triangle rectangle / 2)
        previous_generated_chars = (completed_steps * current_step) // 2
        block_start = seed_len + previous_generated_chars

        # 4. Position of `pos` inside the newly appended block (0-based)
        offset_in_block = pos - block_start

        # 5. Reverse the mirror: step S copies S chars from (S - 1) to (2S - 2) in reverse
        source_start = current_step - 1
        source_end = source_start + (current_step - 1)
        pos = source_end - offset_in_block

    return seed[pos]


if __name__ == "__main__":
    with open("input.txt") as file:
        lines = file.read().strip().split("\n")
        seed = lines[0].split(":")[1].strip()
        seed_len = len(seed)
        start = int(lines[1].split(":")[1].strip()) - 1
        length = int(lines[2].split(":")[1].strip())

        part1 = "".join(get_char(start + i, seed, seed_len) for i in range(length))
        part2 = "".join(get_char(start + ADD + i, seed, seed_len) for i in range(length))

        print(f"part1: {part1}")
        print(f"part2: {part2}")
