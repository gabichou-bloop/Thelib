import secrets
import hashlib
import math
import base64
import time
import zlib

from collections import Counter
from statistics import mean

from thelib.Shufler._encodings import sKey


class SecurityTest:

    def __init__(self):
        self.password = secrets.token_bytes(64)
        self.salt = secrets.token_bytes(16)

        self.key = sKey(self.password, self.salt)

        self.passed = 0
        self.failed = 0
        self.warnings = 0

        self.vulnerabilities = []

    def section(self, name):
        print("\n" + "=" * 70)
        print(name)
        print("=" * 70)

    def report(self, name, success, details=""):
        if success:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
            self.vulnerabilities.append(name)

        print(f"[{status}] {name}")

        if details:
            print("       " + details)

    def warning(self, name):
        self.warnings += 1
        print(f"[WARNING] {name}")

    def raw(self, encoded):
        if b"-" in encoded:
            encoded = encoded.split(b"-", 1)[0]
        elif encoded.endswith(b"\\"):
            encoded = encoded[:-1]

        return base64.b64decode(encoded, validate=True)

    def encrypt(self, data, padding=False, integrity=False):
        encoded, nonce = self.key.shufle(
            data,
            Padding=padding,
            Integrety=integrity
        )

        return self.raw(encoded), nonce

    def fixed_nonce_encrypt(
        self,
        data,
        nonce,
        key=None,
        integrity=False
    ):
        # Access the internal arithmetic transformation
        # to isolate diffusion from nonce randomness.

        if key is None:
            key = self.key

        flags = bytes([integrity, False])

        k = hashlib.sha512(
            key.scrypt + nonce + flags
        ).digest()

        for encode in key.encode:
            data = encode(data, k)

        return data

    def entropy(self, data):
        if not data:
            return 0.0

        counts = Counter(data)

        return -sum(
            (count / len(data)) *
            math.log2(count / len(data))
            for count in counts.values()
        )

    def difference(self, a, b):
        if len(a) != len(b):
            raise ValueError("Invalid lengths")

        if not a:
            return 0.0

        return sum(
            (x ^ y).bit_count()
            for x, y in zip(a, b)
        ) / (len(a) * 8) * 100

    def mutate(self, data, position):
        result = bytearray(data)

        result[position // 8] ^= (
            1 << (position % 8)
        )

        return bytes(result)

    def repeated_patterns(self, data, size):
        patterns = Counter(
            data[i:i + size]
            for i in range(len(data) - size + 1)
        )

        return sum(
            count - 1
            for count in patterns.values()
            if count > 1
        )

    # --------------------------------------------------
    # REVERSIBILITY
    # --------------------------------------------------

    def test_reversibility(self):
        self.section("REVERSIBILITY AND EDGE CASES")

        for size in [
            0, 1, 2, 3, 7, 8, 15, 16,
            31, 32, 63, 64, 127,
            255, 256, 257, 1024, 4096
        ]:
            original = secrets.token_bytes(size)

            for padding in [True, False]:
                for integrity in [True, False]:

                    encoded, nonce = self.key.shufle(
                        original,
                        Padding=padding,
                        Integrety=integrity
                    )

                    decoded = self.key.unshufle(
                        encoded,
                        nonce,
                        Padding=padding,
                        require_integrity=integrity
                    )

                    self.report(
                        f"Size={size}, "
                        f"Padding={padding}, "
                        f"Integrity={integrity}",
                        original == decoded
                    )

    # --------------------------------------------------
    # ENTROPY
    # --------------------------------------------------

    def test_entropy(self):
        self.section("STATISTICAL WEAKNESS SEARCH")

        samples = {
            "Null bytes": b"\x00" * 8192,
            "FF bytes": b"\xff" * 8192,
            "Repeated text": b"Hello World" * 750,
            "Alternating": b"\x00\xff" * 4096,
            "Sequential": bytes(range(256)) * 32,
            "Random": secrets.token_bytes(8192)
        }

        for name, data in samples.items():
            ciphertext, _ = self.encrypt(data)

            entropy = self.entropy(ciphertext)

            self.report(
                f"Entropy: {name}",
                entropy > 7.90,
                f"{entropy:.6f}/8 bits"
            )

            for size in [8, 16, 32, 64]:
                repetitions = self.repeated_patterns(
                    ciphertext, size
                )

                self.report(
                    f"{name}: {size}-byte repetitions",
                    repetitions == 0,
                    f"Repeated windows: {repetitions}"
                )

            compressed = zlib.compress(ciphertext)

            ratio = len(compressed) / len(ciphertext)

            self.report(
                f"Compressibility: {name}",
                ratio > 0.98,
                f"Compression ratio: {ratio:.6f}"
            )

    # --------------------------------------------------
    # MESSAGE AVALANCHE
    # --------------------------------------------------

    def test_avalanche(self, trials=64):
        self.section("DIFFERENTIAL / MESSAGE AVALANCHE")

        nonce = secrets.token_bytes(16)

        for size in [16, 64, 256, 1024]:

            data = secrets.token_bytes(size)

            reference = self.fixed_nonce_encrypt(
                data, nonce
            )

            results = []

            for _ in range(trials):
                position = secrets.randbelow(size * 8)

                modified = self.mutate(data, position)

                result = self.fixed_nonce_encrypt(
                    modified, nonce
                )

                results.append(
                    self.difference(reference, result)
                )

            average = mean(results)

            self.report(
                f"Avalanche: {size} bytes",
                47 <= average <= 53,
                f"Average={average:.4f}% "
                f"Min={min(results):.4f}% "
                f"Max={max(results):.4f}%"
            )

    # --------------------------------------------------
    # KEY AVALANCHE
    # --------------------------------------------------

    def test_key_avalanche(self, trials=32):
        self.section("KEY SENSITIVITY")

        data = secrets.token_bytes(256)
        nonce = secrets.token_bytes(16)

        reference = self.fixed_nonce_encrypt(
            data, nonce
        )

        results = []

        for _ in range(trials):
            position = secrets.randbelow(
                len(self.password) * 8
            )

            password = self.mutate(
                self.password, position
            )

            new_key = sKey(password, self.salt)

            result = self.fixed_nonce_encrypt(
                data,
                nonce,
                key=new_key
            )

            results.append(
                self.difference(reference, result)
            )

        average = mean(results)

        self.report(
            "Password avalanche",
            47 <= average <= 53,
            f"Average={average:.4f}%"
        )

    # --------------------------------------------------
    # NONCE SECURITY
    # --------------------------------------------------

    def test_nonce(self, trials=128):
        self.section("NONCE SECURITY")

        data = b"Hello World" * 10

        nonces = set()
        ciphertexts = set()
        signatures = set()

        for _ in range(trials):
            encoded, nonce = self.key.shufle(data)

            nonces.add(nonce)
            ciphertexts.add(self.raw(encoded))
            signatures.add(encoded.split(b"-", 1)[1])

        self.report(
            "Nonce uniqueness",
            len(nonces) == trials,
            f"{len(nonces)}/{trials}"
        )

        self.report(
            "Ciphertext uniqueness",
            len(ciphertexts) == trials,
            f"{len(ciphertexts)}/{trials}"
        )

        self.report(
            "Signature uniqueness",
            len(signatures) == trials,
            f"{len(signatures)}/{trials}"
        )

        nonce = secrets.token_bytes(16)

        reference = self.fixed_nonce_encrypt(
            data, nonce
        )

        results = []

        for position in range(128):
            modified_nonce = self.mutate(
                nonce, position
            )

            result = self.fixed_nonce_encrypt(
                data, modified_nonce
            )

            results.append(
                self.difference(reference, result)
            )

        average = mean(results)

        self.report(
            "Nonce avalanche",
            47 <= average <= 53,
            f"Average={average:.4f}%"
        )

    # --------------------------------------------------
    # DIFFERENTIAL OUTPUT BIAS
    # --------------------------------------------------

    def test_differential(self, trials=256):
        self.section("DIFFERENTIAL BIAS SEARCH")

        size = 32
        bits = size * 8

        nonce = secrets.token_bytes(16)

        bit_counts = [0] * bits

        for _ in range(trials):
            original = secrets.token_bytes(size)

            modified = self.mutate(original, 0)

            a = self.fixed_nonce_encrypt(
                original, nonce
            )

            b = self.fixed_nonce_encrypt(
                modified, nonce
            )

            difference = int.from_bytes(
                a, "big"
            ) ^ int.from_bytes(b, "big")

            for position in range(bits):
                bit_counts[position] += (
                    difference >> position
                ) & 1

        rates = [
            count / trials
            for count in bit_counts
        ]

        biased = [
            position
            for position, rate in enumerate(rates)
            if rate < 0.30 or rate > 0.70
        ]

        self.report(
            "Strong differential bit biases",
            len(biased) == 0,
            f"Suspicious positions: {len(biased)}"
        )

        print(f"Minimum probability: {min(rates):.6f}")
        print(f"Maximum probability: {max(rates):.6f}")
        print(f"Average probability: {mean(rates):.6f}")

    # --------------------------------------------------
    # LINEAR RELATION SEARCH
    # --------------------------------------------------

    def test_linear(self, trials=128):
        self.section("SIMPLE LINEAR RELATION SEARCH")

        nonce = secrets.token_bytes(16)

        linear_matches = 0

        zero = b"\x00" * 32

        encrypted_zero = self.fixed_nonce_encrypt(
            zero, nonce
        )

        for _ in range(trials):
            a = secrets.token_bytes(32)
            b = secrets.token_bytes(32)

            combined = bytes(
                x ^ y for x, y in zip(a, b)
            )

            ea = self.fixed_nonce_encrypt(a, nonce)
            eb = self.fixed_nonce_encrypt(b, nonce)

            ec = self.fixed_nonce_encrypt(
                combined, nonce
            )

            prediction = bytes(
                x ^ y ^ z
                for x, y, z in zip(
                    ea, eb, encrypted_zero
                )
            )

            if prediction == ec:
                linear_matches += 1

        self.report(
            "Simple affine relation",
            linear_matches == 0,
            f"Matches: {linear_matches}/{trials}"
        )

    # --------------------------------------------------
    # CHOSEN PLAINTEXT
    # --------------------------------------------------

    def test_chosen_plaintext(self):
        self.section("CHOSEN PLAINTEXT SEARCH")

        nonce = secrets.token_bytes(16)

        patterns = [
            b"\x00" * 64,
            b"\xff" * 64,
            b"\xaa" * 64,
            b"\x55" * 64,
            b"\x01" * 64,
            b"\x80" * 64,
            bytes(range(64))
        ]

        outputs = set()

        for i, pattern in enumerate(patterns):

            result = self.fixed_nonce_encrypt(
                pattern, nonce
            )

            self.report(
                f"Pattern {i}: not a fixed point",
                result != pattern
            )

            self.report(
                f"Pattern {i}: unique ciphertext",
                result not in outputs
            )

            outputs.add(result)

    # --------------------------------------------------
    # SHORT MESSAGE DOMAIN
    # --------------------------------------------------

    def test_short_messages(self):
        self.section("SHORT MESSAGE DOMAIN ANALYSIS")

        nonce = secrets.token_bytes(16)

        outputs = set()
        fixed_points = 0

        for value in range(256):

            original = bytes([value])

            encoded = self.fixed_nonce_encrypt(
                original, nonce
            )

            outputs.add(encoded)

            if original == encoded:
                fixed_points += 1

        self.report(
            "One-byte permutation",
            len(outputs) == 256,
            f"Unique outputs: {len(outputs)}/256"
        )

        print("One-byte fixed points:", fixed_points)

        self.warning(
            "Without padding, a one-byte message has "
            "only 256 possible plaintext values."
        )

        self.warning(
            "A fixed-nonce one-byte codebook can be "
            "fully enumerated with 256 oracle queries."
        )

    # --------------------------------------------------
    # EQUIVALENT KEYS
    # --------------------------------------------------

    def test_equivalent_keys(self, trials=32):
        self.section("EQUIVALENT KEY SEARCH")

        nonce = secrets.token_bytes(16)

        samples = [
            b"\x00" * 32,
            b"\xff" * 32,
            secrets.token_bytes(32)
        ]

        references = [
            self.fixed_nonce_encrypt(data, nonce)
            for data in samples
        ]

        matches = 0

        for _ in range(trials):
            modified = self.mutate(
                self.password,
                secrets.randbelow(
                    len(self.password) * 8
                )
            )

            candidate = sKey(modified, self.salt)

            outputs = [
                self.fixed_nonce_encrypt(
                    data,
                    nonce,
                    key=candidate
                )
                for data in samples
            ]

            if outputs == references:
                matches += 1

        self.report(
            "Sampled equivalent passwords",
            matches == 0,
            f"Equivalent candidates: {matches}"
        )

    # --------------------------------------------------
    # TAMPERING
    # --------------------------------------------------

    def rejected(self, encoded, nonce, **kwargs):
        try:
            self.key.unshufle(
                encoded, nonce, **kwargs
            )

            return False

        except ValueError:
            return True

    def test_tampering(self, trials=64):
        self.section("AUTHENTICATION BYPASS SEARCH")

        original = secrets.token_bytes(256)

        encoded, nonce = self.key.shufle(original)

        ciphertext, signature = encoded.split(b"-", 1)

        raw = base64.b64decode(ciphertext)

        detected = 0

        for _ in range(trials):

            modified = self.mutate(
                raw,
                secrets.randbelow(len(raw) * 8)
            )

            corrupted = (
                base64.b64encode(modified)
                + b"-"
                + signature
            )

            detected += self.rejected(
                corrupted, nonce
            )

        self.report(
            "Ciphertext bit modifications",
            detected == trials,
            f"Rejected: {detected}/{trials}"
        )

        detected = 0

        for position in range(len(signature) * 8):
            modified = self.mutate(
                signature, position
            )

            corrupted = (
                ciphertext + b"-" + modified
            )

            detected += self.rejected(
                corrupted, nonce
            )

        self.report(
            "Every signature bit modified",
            detected == len(signature) * 8,
            f"Rejected: {detected}"
        )

        detected = 0

        for position in range(128):
            modified = self.mutate(nonce, position)

            detected += self.rejected(
                encoded, modified
            )

        self.report(
            "Every nonce bit modified",
            detected == 128,
            f"Rejected: {detected}/128"
        )

        self.report(
            "Missing authentication",
            self.rejected(
                ciphertext + b"\\", nonce
            )
        )

        self.report(
            "Padding flag modification",
            self.rejected(
                encoded, nonce, Padding=False
            )
        )

        self.report(
            "Empty signature",
            self.rejected(
                ciphertext + b"-", nonce
            )
        )

        self.report(
            "Null signature",
            self.rejected(
                ciphertext + b"-" + bytes(48),
                nonce
            )
        )

        self.report(
            "Truncated ciphertext",
            self.rejected(
                base64.b64encode(raw[:-1])
                + b"-" + signature,
                nonce
            )
        )

        self.report(
            "Appended ciphertext",
            self.rejected(
                base64.b64encode(raw + b"A")
                + b"-" + signature,
                nonce
            )
        )

    # --------------------------------------------------
    # MESSAGE SWAPPING
    # --------------------------------------------------

    def test_swapping(self):
        self.section("MESSAGE / SIGNATURE SWAPPING")

        a, nonce_a = self.key.shufle(b"Message A")
        b, nonce_b = self.key.shufle(b"Message B")

        cipher_a, signature_a = a.split(b"-", 1)
        cipher_b, signature_b = b.split(b"-", 1)

        self.report(
            "Swapped signature",
            self.rejected(
                cipher_a + b"-" + signature_b,
                nonce_a
            )
        )

        self.report(
            "Swapped nonce",
            self.rejected(a, nonce_b)
        )

        self.report(
            "Swapped ciphertext",
            self.rejected(
                cipher_b + b"-" + signature_a,
                nonce_a
            )
        )

    # --------------------------------------------------
    # MALFORMED INPUT
    # --------------------------------------------------

    def test_malformed(self):
        self.section("MALFORMED INPUT SEARCH")

        nonce = secrets.token_bytes(16)

        samples = [
            b"",
            b"-",
            b"\\",
            b"INVALID",
            b"!!!!!!",
            b"A" * 100,
            b"-" + bytes(48),
            b"AAAA-" + bytes(48),
            secrets.token_bytes(128)
        ]

        for i, data in enumerate(samples):
            self.report(
                f"Malformed input {i}",
                self.rejected(data, nonce)
            )

        encoded, valid_nonce = self.key.shufle(b"test")

        for size in [0, 1, 8, 15, 17, 32, 128]:
            self.report(
                f"Invalid nonce length: {size}",
                self.rejected(
                    encoded,
                    secrets.token_bytes(size)
                )
            )

    # --------------------------------------------------
    # PADDING
    # --------------------------------------------------

    def test_padding(self):
        self.section("LENGTH LEAKAGE SEARCH")

        lengths = set()

        for size in range(256):

            encoded, nonce = self.key.shufle(
                secrets.token_bytes(size)
            )

            lengths.add(len(encoded) + len(nonce))

        self.report(
            "Length hiding: 0-255 bytes",
            len(lengths) == 1,
            f"Observed sizes: {lengths}"
        )

        self.warning(
            "Padding hides exact length, "
            "but still exposes the 256-byte size bucket."
        )

    # --------------------------------------------------
    # REPLAY
    # --------------------------------------------------

    def test_replay(self):
        self.section("REPLAY ATTACK CHECK")

        encoded, nonce = self.key.shufle(
            b"Replay test"
        )

        a = self.key.unshufle(encoded, nonce)
        b = self.key.unshufle(encoded, nonce)

        if a == b:
            self.warning(
                "Identical authenticated messages "
                "can be replayed. A stateful protocol "
                "must detect replays if required."
            )

    # --------------------------------------------------
    # PERFORMANCE
    # --------------------------------------------------

    def test_performance(self):
        self.section("PERFORMANCE AND SCALING")

        for size in [
            256, 1024, 4096, 16384, 65536
        ]:
            data = secrets.token_bytes(size)

            start = time.perf_counter()

            encoded, nonce = self.key.shufle(data)

            encryption = time.perf_counter() - start

            start = time.perf_counter()

            decoded = self.key.unshufle(
                encoded, nonce
            )

            decryption = time.perf_counter() - start

            self.report(
                f"Performance: {size} bytes",
                decoded == data
            )

            print(f"  Encrypt: {encryption:.6f}s")
            print(f"  Decrypt: {decryption:.6f}s")

            print(
                f"  Speed: "
                f"{size / encryption / 1024:.2f} KiB/s"
            )

            print(
                f"  Total size: "
                f"{len(encoded) + len(nonce)} bytes"
            )

    # --------------------------------------------------
    # REPORT
    # --------------------------------------------------

    def run(self):
        start = time.perf_counter()

        self.section("SHUFLER SECURITY ANALYSIS")

        print("Available variations:", self.key.base)
        print("Layers:", len(self.key.order))
        print("Rounds:", len(self.key.order) * 16)

        tests = [
            self.test_reversibility,
            self.test_entropy,
            self.test_avalanche,
            self.test_key_avalanche,
            self.test_nonce,
            self.test_differential,
            self.test_linear,
            self.test_chosen_plaintext,
            self.test_short_messages,
            self.test_equivalent_keys,
            self.test_tampering,
            self.test_swapping,
            self.test_malformed,
            self.test_padding,
            self.test_replay,
            self.test_performance
        ]

        for test in tests:
            try:
                test()

            except Exception as error:
                self.report(
                    f"Test error: {test.__name__}",
                    False,
                    repr(error)
                )

        self.section("FINAL SECURITY REPORT")

        print("Passed:", self.passed)
        print("Failed:", self.failed)
        print("Warnings:", self.warnings)

        if self.vulnerabilities:
            print("\nFAILED CHECKS:")

            for vulnerability in self.vulnerabilities:
                print(" -", vulnerability)

        else:
            print("\nNo failed checks in this test suite.")

        print(
            "\nDuration:",
            round(time.perf_counter() - start, 3),
            "seconds"
        )

        print(
            "\nNOTICE: Statistical and functional tests "
            "do not constitute a cryptographic security proof."
        )


if __name__ == "__main__":
    SecurityTest().run()
