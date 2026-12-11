from typing import Literal

OpType = Literal["add", "sub"]
CondOp = Literal["<", ">"] | None
Instruction = tuple[OpType, int, CondOp, int]
Interval = tuple[int, int]


def parse_instructions(raw_lines: list[str]) -> list[Instruction]:
    """Parses raw assembly lines into strongly-typed tuples once at load time."""
    instructions: list[Instruction] = []
    
    for line in raw_lines:
        parts = line.split(" ")
        op: OpType = "add" if parts[2] == "acc" else "sub"
        val = int(parts[4]) if op == "add" else int(parts[2])

        if len(parts) < 6:
            instructions.append((op, val, None, 0))
        else:
            cond_op: CondOp = "<" if parts[-2] == "<" else ">"
            instructions.append((op, val, cond_op, int(parts[-1])))
            
    return instructions


def check_condition(cond_op: CondOp, cond_val: int, acc: int) -> bool:
    """Evaluates whether an instruction's condition holds for a given accumulator."""
    if cond_op is None:
        return True
    if cond_op == "<":
        return acc < cond_val
    return acc > cond_val


def apply_inverse_interval(op: OpType, val: int, interval: Interval) -> Interval:
    """Reverses the arithmetic operation across an entire inclusive range [a, b]."""
    a, b = interval
    if op == "add":
        # Forward: acc + val  -->  Reverse: acc - val
        return (a - val, b - val)
    # Forward: val - acc  -->  Reverse: val - acc (flips min and max bounds)
    return (val - b, val - a)


def intersect_condition(cond_op: CondOp, cond_val: int, interval: Interval, want_true: bool) -> Interval | None:
    """Clips an interval to keep only values that satisfy (or fail) the condition."""
    a, b = interval

    if cond_op == "<":
        if want_true:      # acc < cond_val  -->  acc <= cond_val - 1
            b = min(b, cond_val - 1)
        else:              # not (acc < cond_val)  -->  acc >= cond_val
            a = max(a, cond_val)
    elif cond_op == ">":
        if want_true:      # acc > cond_val  -->  acc >= cond_val + 1
            a = max(a, cond_val + 1)
        else:              # not (acc > cond_val)  -->  acc <= cond_val
            b = min(b, cond_val)

    return (a, b) if a <= b else None


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    """Sorts and merges overlapping or adjacent intervals to prevent exponential growth."""
    if not intervals:
        return []

    intervals.sort()
    merged: list[Interval] = [intervals[0]]

    for curr_a, curr_b in intervals[1:]:
        prev_a, prev_b = merged[-1]
        if curr_a <= prev_b + 1:
            merged[-1] = (prev_a, max(prev_b, curr_b))
        else:
            merged.append((curr_a, curr_b))

    return merged


def solve_part1(instructions: list[Instruction], initial_acc: int = 2026) -> int:
    """Simulates forward execution starting from a single item ID."""
    acc = initial_acc
    for op, val, cond_op, cond_val in instructions:
        if check_condition(cond_op, cond_val, acc):
            acc = acc + val if op == "add" else val - acc
    return acc


def solve_part2(instructions: list[Instruction], target_acc: int = 2026) -> int:
    """Propagates valid integer intervals backward from the target output."""
    intervals: list[Interval] = [(target_acc, target_acc)]

    for op, val, cond_op, cond_val in reversed(instructions):
        next_intervals: list[Interval] = []

        for iv in intervals:
            if cond_op is None:
                # Unconditional instruction: reverse the entire range
                next_intervals.append(apply_inverse_interval(op, val, iv))
            else:
                # Branch 1: Condition was FALSE before this line ran (acc did not change)
                iv_false = intersect_condition(cond_op, cond_val, iv, want_true=False)
                if iv_false is not None:
                    next_intervals.append(iv_false)

                # Branch 2: Condition was TRUE before this line ran
                # Reverse the math first, then clip to values that actually satisfied the condition
                inv_iv = apply_inverse_interval(op, val, iv)
                iv_true = intersect_condition(cond_op, cond_val, inv_iv, want_true=True)
                if iv_true is not None:
                    next_intervals.append(iv_true)

        intervals = merge_intervals(next_intervals)

    return sum(b - a + 1 for a, b in intervals)


if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        raw_lines = file.read().strip().splitlines()

    instructions = parse_instructions(raw_lines)

    print(f"part1: {solve_part1(instructions)}")
    print(f"part2: {solve_part2(instructions)}")
