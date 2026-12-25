import re
import string

triples = [
    string.ascii_lowercase[i:i+3]
    for i in range(len(string.ascii_lowercase) - 2)
]
pattern = re.compile("|".join(triples))

def increase_password(passw: list[str]) -> str:
    carry = True

    for i in range(len(passw) - 1, -1, -1):
        if not carry:
            break
        c = ord(passw[i]) + 1
        if c > 122:
            passw[i] = 'a'
        else:
            passw[i] = chr(c)
            carry = False

    return "".join(passw)


def next_valid_password(password: str) -> str:
    valid = False

    while not valid:
        password = increase_password(list(password))
        if pattern.search(password) \
        and not re.search(r"[iol]", password) \
        and re.search(r'(.)\1.*(.)\2', password):
            valid = True

    return password


if __name__ == "__main__":
    with open("input.txt", encoding="utf-8") as file:
        password = file.read().strip()

    password = next_valid_password(password)
    print(f"part1: {password}")

    password = next_valid_password(password)
    print(f"part2: {password}")


