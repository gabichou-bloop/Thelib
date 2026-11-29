import hashlib
import secrets
import base64

if __package__:
    from .singature_system import intergrety_key
else:
    from singature_system import intergrety_key


def rotate_left(x: int, shift: int, bits: int):
    mask = (1 << bits) - 1
    shift %= bits

    return (
        (x << shift) |
        (x >> (bits - shift))
    ) & mask


def round_function(
    x: int,
    a: int,
    b: int,
    key: int,
    r: int,
    bits: int
):
    mask = (1 << bits) - 1

    c = (
        key +
        a * (r + 1) +
        b * (r + 1) ** 3
    ) & mask

    x = (x + c) & mask

    x ^= rotate_left(x, bits // 3 + r, bits)

    x = (x * ((b ^ c) | 1)) & mask

    x ^= rotate_left(x, bits // 2 + r * 3, bits)

    x = (x * x + a * x + c) & mask

    x ^= rotate_left(x, bits // 5 + r * 7, bits)

    return x & mask


def arithmetic(
    x: int,
    a: int,
    b: int,
    bits: int,
    k: bytes
):
    if bits == 0:
        return x

    if bits % 2:
        raise ValueError("Invalid bit length")

    half = bits // 2
    mask = (1 << half) - 1

    key = int.from_bytes(k, "big")

    left = (x >> half) & mask
    right = x & mask

    for r in range(16):
        left, right = (
            right,
            left ^ round_function(
                right, a, b, key, r, half
            )
        )

    return (left << half) | right


def undo_arithmetic(
    x: int,
    a: int,
    b: int,
    bits: int,
    k: bytes
):
    if bits == 0:
        return x

    if bits % 2:
        raise ValueError("Invalid bit length")

    half = bits // 2
    mask = (1 << half) - 1

    key = int.from_bytes(k, "big")

    left = (x >> half) & mask
    right = x & mask

    for r in range(15, -1, -1):
        left, right = (
            right ^ round_function(
                left, a, b, key, r, half
            ),
            left
        )

    return (left << half) | right


def variation(a: int, b: int):

    def encode(data: bytes, k: bytes = b"a"):
        if not data:
            return data

        bits = len(data) * 8

        x = int.from_bytes(data, "big")
        x = arithmetic(x, a, b, bits, k)

        return x.to_bytes(len(data), "big")

    def decode(data: bytes, k: bytes = b"a"):
        if not data:
            return data

        bits = len(data) * 8

        x = int.from_bytes(data, "big")
        x = undo_arithmetic(x, a, b, bits, k)

        return x.to_bytes(len(data), "big")

    return encode, decode


def load_encodings(count: int = 1024):
    if count < 2:
        raise ValueError("Invalid encoding count")

    encodings_encode = []
    encodings_decode = []
    names = []

    for i in range(count):
        a = (i + 1) ** 7 + 0x9E3779B97F4A7C15
        b = (i + 1) ** 11 + 0xBF58476D1CE4E5B9

        encode, decode = variation(a, b)

        encodings_encode.append(encode)
        encodings_decode.append(decode)
        names.append(f"arithmetic_{i}")

    return encodings_encode, encodings_decode, names


encodings_encode, encodings_decode, names = load_encodings(
    1024**2
)


def bytes_to_base(d: bytes, base: int):
    if base < 2:
        raise ValueError("Invalid base")

    number = int.from_bytes(b"\x01" + d, "big")
    finished = []

    while number:
        number, remainder = divmod(number, base)
        finished.append(remainder)

    return finished[::-1]


def base_to_bytes(d: list, base: int):
    if base < 2:
        raise ValueError("Invalid base")

    number = 0

    for x in d:
        if not 0 <= x < base:
            raise ValueError("Invalid digit")

        number = number * base + x

    data = number.to_bytes(
        (number.bit_length() + 7) // 8,
        "big"
    )

    if not data.startswith(b"\x01"):
        raise ValueError("Invalid data")

    return data[1:]


def padding(data: bytes):
    size = 256 - (len(data) % 256)

    return bytes([size - 1]) * size + data


def undo_padding(data: bytes):
    if not data or len(data) % 256 != 0:
        raise ValueError("Invalid padding length")

    size = data[0] + 1

    if data[:size] != bytes([size - 1]) * size:
        raise ValueError("Invalid padding")

    return data[size:]


class sKey:

    def __init__(self, key: bytes, salt: bytes):
        if not isinstance(key, bytes):
            raise TypeError("Key must be bytes")

        if not isinstance(salt, bytes):
            raise TypeError("Salt must be bytes")

        if not key:
            raise ValueError("Empty key")

        if len(salt) < 16:
            raise ValueError("Salt must contain at least 16 bytes")

        if len(encodings_encode) != len(encodings_decode):
            raise ValueError("Encoding tables do not match")

        self.sKey = intergrety_key(
            key,
            b"integrity:" + salt
        )

        self.base = len(encodings_encode)

        master = hashlib.scrypt(
            key,
            salt=salt,
            n=2**12,
            r=8,
            p=1,
            maxmem=256 * 1024**2,
            dklen=64
        )

        self.scrypt = hashlib.sha512(
            master + b"K"
        ).digest()

        self.order = bytes_to_base(
            hashlib.sha512(master).digest(),
            self.base
        )

        self.encode = [
            encodings_encode[i]
            for i in self.order
        ]

        self.decode = [
            encodings_decode[i]
            for i in reversed(self.order)
        ]

    def shufle(
        self,
        data: bytes,
        verify: bool = False,
        Integrety: bool = True,
        Padding: bool = True,
        nonce : bool = True,
    ):
        if not isinstance(data, bytes):
            raise TypeError("Data must be bytes")

        if Padding:
            data = padding(data)

        nonce = secrets.token_bytes(16) if nonce else b""

        # Authenticate the encryption configuration.
        flags = bytes([
            bool(Integrety),
            bool(Padding)
        ])

        # Derive a different arithmetic key
        # for every message.
        k = hashlib.sha512(
            self.scrypt + nonce + flags
        ).digest()

        for i, x in enumerate(self.encode):
            original = data

            data = x(data, k)

            if verify:
                decoder = encodings_decode[self.order[i]]

                if decoder(data, k) != original:
                    raise ValueError(
                        f"Data mismatch at layer {i + 1}: "
                        f"{names[self.order[i]]}"
                    )

        encoded = base64.b64encode(data)

        if Integrety:
            # Encrypt-then-MAC.
            # Authenticate nonce, flags and ciphertext.
            sing = self.sKey.sing(
                nonce + flags + data
            )

            return encoded + b"-" + sing, nonce

        return encoded + b"\\", nonce

    def unshufle(
        self,
        data: bytes,
        nonce: bytes,
        require_integrity: bool = True,
        Padding: bool = True,

    ):
        if not isinstance(data, bytes):
            raise TypeError("Data must be bytes")

        if not isinstance(nonce, bytes) or (len(nonce) != 16 and nonce):
            raise ValueError("Invalid nonce")

        sing = None

        # Detect authentication mode.
        if b"-" in data:
            data, sing = data.split(b"-", 1)

            Integrety = True

            if len(sing) != 48:
                raise ValueError("Invalid signature length")

        elif data.endswith(b"\\"):
            if require_integrity:
                raise ValueError(
                    "Missing integrity signature"
                )

            data = data[:-1]

            Integrety = False

        else:
            raise ValueError("Invalid data format")

        # Decode and validate Base64.
        data = base64.b64decode(
            data,
            validate=True
        )

        flags = bytes([
            bool(Integrety),
            bool(Padding)
        ])

        # Authenticate before arithmetic decryption.
        if Integrety:
            if not self.sKey.verify(
                nonce + flags + data,
                sing
            ):
                raise ValueError("WrongData")

        # Derive the same arithmetic key.
        k = hashlib.sha512(
            self.scrypt + nonce + flags
        ).digest()

        # Reverse all arithmetic layers.
        for x in self.decode:
            data = x(data, k)

        # Remove authenticated padding.
        if Padding:
            data = undo_padding(data)

        return data


if __name__ == "__main__":
    salt = secrets.token_bytes(16)

    key = sKey(b"Kler secet", salt)

    original = b"Hello World" * 1000

    encoded, nonce = key.shufle(
        original,
        verify=True
    )

    decoded = key.unshufle(
        encoded,
        nonce
    )

    print("=" * 60)
    print("SHUFLER SECURITY CHECK")
    print("=" * 60)

    # Integrity test.
    try:
        key.unshufle(encoded + b"tt", nonce)
        print("Integrity test: FAILED")

    except ValueError:
        print("Integrity test: PASSED")

    # Nonce modification test.
    wrong_nonce = bytes([
        nonce[0] ^ 1
    ]) + nonce[1:]

    try:
        key.unshufle(encoded, wrong_nonce)
        print("Nonce modification: FAILED")

    except ValueError:
        print("Nonce modification: PASSED")

    # Padding flag modification test.
    try:
        key.unshufle(
            encoded,
            nonce,
            Padding=False
        )

        print("Padding flag modification: FAILED")

    except ValueError:
        print("Padding flag modification: PASSED")

    # Determinism and signature uniqueness.
    encoded2, nonce2 = key.shufle(original)

    signature1 = encoded.split(b"-", 1)[1]
    signature2 = encoded2.split(b"-", 1)[1]

    print(
        "Signature uniqueness:",
        "PASSED" if signature1 != signature2 else "FAILED"
    )

    print(
        "Ciphertext uniqueness:",
        "PASSED"
        if encoded.split(b"-", 1)[0]
        != encoded2.split(b"-", 1)[0]
        else "FAILED"
    )

    print(
        "Nonce uniqueness:",
        "PASSED" if nonce != nonce2 else "FAILED"
    )

    print("=" * 60)

    print("Available encodings:", len(names))
    print("Base:", key.base)
    print("Layers:", len(key.order))
    print("Arithmetic rounds:", len(key.order) * 16)
    print("Valid:", original == decoded)

    print("Original size:", len(original))
    print("Encoded size:", len(encoded))
    print("Nonce size:", len(nonce))

    print(
        "Total size:",
        len(encoded) + len(nonce)
    )

    print("Salt:", salt)
    print("Nonce:", nonce)