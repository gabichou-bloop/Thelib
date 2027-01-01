import hashlib
import hmac


class intergrety_key:
    def __init__(self, d: bytes, salt: bytes):
        self.hash = hashlib.scrypt(
            d,
            salt=salt,
            n=2**14,
            r=8,
            p=1,
            maxmem=256 * 1024**2,
            dklen=64
        )

    def sing(self, d: bytes):
        return hmac.digest(
            self.hash,
            d,
            "sha3_384"
        )

    def verify(self, d: bytes, sing: bytes):
        return hmac.compare_digest(
            self.sing(d),
            sing
        )
