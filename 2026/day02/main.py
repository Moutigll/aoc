WAYPOINTS = "roygbv"
PART2_ORDER = "rvbgyo"

def calculate_distance(programm: list[str]) -> int:
    total_distance = 0
    current_pos = 0
    num_waypoints = len(WAYPOINTS)

    for color in programm:
        target_pos = WAYPOINTS.index(color)
        print(f"targ={str(target_pos)}, curr={current_pos}")
        step = (target_pos - current_pos) % num_waypoints or num_waypoints
        total_distance += step
        current_pos = target_pos

    return total_distance


if __name__ == "__main__":
    with open("input.txt") as file:
        programm = list(file.read().strip())

    part1_distance = calculate_distance(programm)

    # would be more optimized to count occurrences but let me be lazy
    # i would not be writing in python if i wanted to be optimized
    sorted_programm = sorted(programm, key=PART2_ORDER.index)
    part2_distance = calculate_distance(sorted_programm)

    print(f"Part 1: {part1_distance}")
    print(f"Part 2: {part2_distance}")
