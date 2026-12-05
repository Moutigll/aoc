import re
import itertools
from collections import deque

def apply_button(value: int, op: str) -> int:
    if op.startswith('*'):
        return value * int(op[1:])
    elif op.startswith('/'):
        return value // int(op[1:])
    elif op == 'bksp':
        return value // 10
    elif op == 'oct':
        return int(format(value, 'o'))
    elif '->' in op:
        a, b = op.split('->')
        return int(str(value).replace(a, b))
    else:
        return int(str(value) + op)

def compute_combo(combo: tuple[str, ...]) -> int:
    value = 0
    for op in combo:
        value = apply_button(value, op)
    return value

def part2(items: list[str]) -> int:
    visited: set[int] = {0}
    queue: deque[int] = deque([0]) # Start from 0

	# The goal is tout visit all button press result from a num
    while queue: # Whiele there are still number we have not visited
        current = queue.popleft() # Get nex num to visit
        for op in items: # For each possible buttons
            next_val = apply_button(current, op)
            # If we have not yet obtain this number add it to visited and queue to visit next
            if next_val <= 9999 and next_val not in visited: # Cap to 4-digit number
                visited.add(next_val) # Add to visited to not loop
                queue.append(next_val) # Mark it for visit

    return sum(visited)

if __name__ == "__main__":
    with open("input.txt") as file:
        line = file.read().strip()
        items: list[str] = re.findall(r'\[(.*?)\]', line)
        
        num: set[int] = set()
        for k in range(4):
            for combo in itertools.product(items, repeat=k):
                num.add(compute_combo(combo))
                
        print(f"part1: {sum(num)}")
        print(f"part2: {part2(items)}")
