from collections.abc import Callable
import thelib.Shufler as sh


class HashsReversible:
    @staticmethod
    def b1(data: bytes, *_, nonce=True) -> bytes:
        key = sh.sKey(
            data,
            data.ljust(16, b"+"),

        )

        data = key.shufle(data, nonce=nonce)
        return data[0] + data[1]

    @staticmethod
    def b1ud(hdata: bytes, data: bytes, *_, nonce=True) -> bytes:
        key = sh.sKey(
            data,
            data.ljust(16, b"+"),
            
        )

        if nonce:
            return key.unshufle(
                hdata[:-16],
                nonce=hdata[-16:] if nonce else b""
            )

        return key.unshufle(hdata, nonce=b"")


class Hashs:
    B256MASK = (1 << 256) - 1

    @staticmethod
    def b256(data: bytes) -> bytes:
        data = HashsReversible.b1(data, nonce=False)

        a = int.from_bytes(data[:32], "big")
        b = int.from_bytes(data, "big")

        result = (((a << 7) ^ b) >> 19) & Hashs.B256MASK

        data = HashsReversible.b1(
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
if __name__ == "__main__":
    original = b"TEST 12345"

    ho = hash_object(original).apply_hash(Hashs.b256)
    print(str(ho))
    print(ho.digest())