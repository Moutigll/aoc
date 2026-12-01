from collections import Counter
import math

if __name__ == "__main__":
    with open("input.txt") as file:
        numbers = [int(x) for x in file.read().split()]

    counts = Counter(numbers).most_common()

    top3 = [num for num, _ in counts[:3]]
    bottom3 = [num for num, _ in counts[-3:]]

    print(f"Part1: {math.prod(top3)}")
    print(f"Part2: {math.prod(bottom3)}")
