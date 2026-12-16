import ctypes
import os
import subprocess

# Resolve paths relative to this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LIB_DIR = os.path.abspath(os.path.join(BASE_DIR, "../../external/hajcrypt"))
STATIC_LIB = os.path.join(LIB_DIR, "hajcrypt.a")
HAJLIB_A = os.path.join(LIB_DIR, "hajlib/hajlib.a")
SHARED_LIB = os.path.join(LIB_DIR, "hajcrypt.so")


def load_hajcrypt() -> ctypes.CDLL:
    if not os.path.exists(SHARED_LIB) or (
        os.path.exists(STATIC_LIB)
        and os.path.getmtime(STATIC_LIB) > os.path.getmtime(SHARED_LIB)
    ):
        subprocess.run(["make", "-C", LIB_DIR, "fclean"], check=True)
        subprocess.run(
            ["make", "-C", LIB_DIR, "lib", "OPT_FLAGS=-O3 -fPIC"],
            check=True,
        )
        subprocess.run(
            [
                "clang",
                "-shared",
                "-o",
                SHARED_LIB,
                "-Wl,--whole-archive",
                STATIC_LIB,
                "-Wl,--no-whole-archive",
                HAJLIB_A,
            ],
            check=True,
        )

    lib = ctypes.CDLL(SHARED_LIB)
    lib.md5Hash.argtypes = [
        ctypes.c_char_p,
        ctypes.c_size_t,
        ctypes.POINTER(ctypes.c_uint8),
    ]
    lib.md5Hash.restype = None
    return lib


def compute_md5(lib: ctypes.CDLL, data: bytes) -> bytes:
    digest = (ctypes.c_uint8 * 16)()
    lib.md5Hash(data, len(data), digest)
    return bytes(digest)


if __name__ == "__main__":
    hajcrypt = load_hajcrypt()

    input_path = os.path.join(BASE_DIR, "input.txt")
    with open(input_path, encoding="utf-8") as file:
        raw = file.read().strip()

    digest = (ctypes.c_uint8 * 16)()
    prefix = raw.encode("utf-8")
    md5 = hajcrypt.md5Hash

    num = 0
    while True:
        data = prefix + b"%d" % num
        md5(data, len(data), digest)
        if digest[0] == 0 and digest[1] == 0 and digest[2] < 0x10:
            break
        num += 1

    print(f"part1: {num}")

    while True:
        data = prefix + b"%d" % num
        md5(data, len(data), digest)
        if digest[0] == 0 and digest[1] == 0 and digest[2] == 0:
            break
        num += 1

    print(f"part2: {num}")

