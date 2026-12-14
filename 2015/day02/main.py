import math

if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        lines = (list(map(int, line.split('x'))) for line in file if line.strip()) 

        boxes: list[int] = []
        ribbon: list[int] = []
        for l in lines:
            sides: list[int] = [l[0] * l[1], l[1] * l[2], l[2] * l[0]]
            l = sorted(l)
            rib = (l[0] * 2 + l[1] * 2)
            boxes.append(sum(sides) * 2 + min(sides))
            ribbon.append(rib + math.prod(l))

        print(f"part1: {sum(boxes)}")
        print(f"part2: {sum(ribbon)}")
