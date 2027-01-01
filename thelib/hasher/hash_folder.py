from thelib.hasher._encodings import Hashs
from collections.abc import Callable
from glob import glob
from pathlib import Path


def Hash(
    path: str,
    sHash: Callable[[bytes], bytes] = Hashs.b256
) -> bytes:
    total = bytearray()

    for x in sorted(glob(path, recursive=True)):
        file = Path(x)

        if not file.is_file():
            continue

        total.extend(sHash(file.read_bytes()))

    return sHash(bytes(total))


if __name__ == "__main__":
    print(Hash("./**/*").hex())