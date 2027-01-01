import thelib.Shufler as sh
from collections.abc import Callable


def rotl(x: int, n: int, bits: int = 256) -> int:
    mask = (1 << bits) - 1
    n %= bits
    x &= mask
    return ((x << n) | (x >> (bits - n))) & mask


class hash_object:
    def __init__(self, data: bytes,hash = None):
        self.data = data
        self.hash = hash

    def digest(self) -> bytes:
        if self.hash:
            return self.hash(self.data)
        return self.data

    def hex_digest(self) -> str:
        if self.hash:
            return self.hash(self.data).hex()
        return self.data.hex()

    def apply_hash(self, func: Callable[..., bytes], *args, **kwargs):
        data = func(self.data, *args, **kwargs)

        if not isinstance(data, bytes):
            raise TypeError("Hash function must return bytes")

        self.data = data
        return self

    def copy(self):
        return hash_object(self.data)

    def __bytes__(self):
        return self.data

    def __str__(self):
        return self.hex_digest()

    def __len__(self):
        return len(self.data)


class HashsReversible:
    @staticmethod
    def s1(data: bytes, *_, nonce=True) -> bytes:
        key = sh.sKey(
            data.ljust(256, b"+"),
            data.ljust(16, b"+")
        )

        data = key.shufle(data, nonce=nonce)
        return data[0] + data[1]

    @staticmethod
    def s1ud(hdata: bytes, data: bytes, *_, nonce=True) -> bytes:
        key = sh.sKey(
            data.ljust(256, b"+"),
            data.ljust(16, b"+")
        )

        if nonce:
            return key.unshufle(
                hdata[:-16],
                nonce=hdata[-16:]
            )

        return key.unshufle(hdata, nonce=b"")


class Hashs:
    B256MASK = (1 << 256) - 1

    @staticmethod
    def s256(data: bytes) -> bytes:
        data = HashsReversible.s1(data, nonce=False)

        a = int.from_bytes(data[:32], "big")
        b = int.from_bytes(data, "big")

        result = (((a << 7) ^ b) >> 19) & Hashs.B256MASK

        data = HashsReversible.s1(
            result.to_bytes(
                max(1, (result.bit_length() + 7) // 8),
                "big"
            ),
            nonce=False
        )

        return (
            int.from_bytes(data[-32:], "big")
            & Hashs.B256MASK
        ).to_bytes(32, "big")

    @staticmethod
    def b256(data: bytes) -> bytes:
        P = 0x9E3779B9
        C = 0x9E3779B97F4A7C15F39CC0605CEDC8351082276BF3A27251F86C6A11D0C18E95
        mask = Hashs.B256MASK

        original = int.from_bytes(data)
        idata = (original % (mask - 188)) + C*P
        idata ^= (idata * idata) << 37
        idata ^= (idata * P) >> 137
        idata &= mask
        idata ^= idata >> 37

        M = idata * 7 - original * 19 + len(data) * 8 * P + C

        idata &= M * C
        idata ^= M * P

        idata = rotl(idata, M + 137)
        idata ^= idata >> 127

        return idata.to_bytes(32)


if __name__ == "__main__":
    original = b"TEST 12345"

    ho = hash_object(original).apply_hash(Hashs.b256)
    print(str(ho))
    print(ho.digest())
    tests = [
        b"",
        b"A",
        b"B",
        b"TEST 12345",
        b"TEST 12346",
        b"A" * 32,
        b"A" * 33,
        b"A" * 1000,
    ]

    for x in tests:
        h = Hashs.b256(x)
        print(f"{x[:20]!r:25} -> {h.hex()}")
    from time import perf_counter_ns

    data = b"Hello World"
    N = 100_000

    start = perf_counter_ns()

    for _ in range(N):
        Hashs.b256(data)

    elapsed = perf_counter_ns() - start

    print(f"Operations: {N:,}")
    print(f"Total time: {elapsed / 1e9:.6f}s")
    print(f"Average:    {elapsed / N:.2f} ns")
    print(f"Hashes/s:   {N / (elapsed / 1e9):,.2f}")
    a = b"A" + b"X" * 32
    b = b"B" + b"X" * 32

    ha = Hashs.b256(a)
    hb = Hashs.b256(b)

    print("A:", ha.hex())
    print("B:", hb.hex())
    print("Collision:", ha == hb)
