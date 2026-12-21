import os
import time
import unittest
import secrets
import base64


from thelib.Shufler import (
    sKey,
    padding,
    undo_padding,
    bytes_to_base,
    base_to_bytes,
    variation,
    encodings_encode
)


class TestShufler(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.password = b"THELIB-SHUFLER-TEST"
        cls.salt = secrets.token_bytes(16)

        cls.key = sKey(cls.password, cls.salt)

    # ========================================
    # KEY TESTS
    # ========================================

    def test_key_deterministic(self):
        key2 = sKey(self.password, self.salt)

        self.assertEqual(self.key.scrypt, key2.scrypt)
        self.assertEqual(self.key.order, key2.order)
        self.assertEqual(self.key.sKey.hash, key2.sKey.hash)

    def test_different_password(self):
        key2 = sKey(b"Wrong password", self.salt)

        self.assertNotEqual(
            self.key.scrypt,
            key2.scrypt
        )

    def test_different_salt(self):
        key2 = sKey(
            self.password,
            secrets.token_bytes(16)
        )

        self.assertNotEqual(
            self.key.scrypt,
            key2.scrypt
        )

    def test_empty_key(self):
        with self.assertRaises(ValueError):
            sKey(b"", self.salt)

    def test_invalid_salt(self):
        with self.assertRaises(ValueError):
            sKey(self.password, b"short")

    # ========================================
    # ROUNDTRIP TESTS
    # ========================================

    def roundtrip(self, data, **options):
        encoded, nonce = self.key.shufle(
            data,
            **options
        )

        decoded = self.key.unshufle(
            encoded,
            nonce,
            Padding=options.get("Padding", True),
            require_integrity=options.get(
                "Integrety", True
            )
        )

        self.assertEqual(decoded, data)

    def test_empty(self):
        self.roundtrip(b"")

    def test_single_byte(self):
        self.roundtrip(b"A")

    def test_text(self):
        self.roundtrip(b"Hello World")

    def test_binary(self):
        self.roundtrip(bytes(range(256)))

    def test_random(self):
        self.roundtrip(os.urandom(1024))

    def test_repeated(self):
        self.roundtrip(b"A" * 1024)

    def test_padding_limits(self):
        for size in (0, 1, 255, 256, 257, 511, 512):
            with self.subTest(size=size):
                self.roundtrip(os.urandom(size))

    def test_without_padding(self):
        self.roundtrip(
            b"Hello World",
            Padding=False
        )

    def test_without_integrity(self):
        self.roundtrip(
            b"Hello World",
            Integrety=False
        )

    def test_without_nonce(self):
        self.roundtrip(
            b"Hello World",
            nonce=False
        )

    def test_layer_verification(self):
        self.roundtrip(
            b"Hello World",
            verify=True
        )

    def test_independent_instances(self):
        data = b"Independent key test"

        key2 = sKey(self.password, self.salt)

        encoded, nonce = self.key.shufle(data)

        decoded = key2.unshufle(encoded, nonce)

        self.assertEqual(decoded, data)

    # ========================================
    # NONCE TESTS
    # ========================================

    def test_nonce_size(self):
        _, nonce = self.key.shufle(b"Test")

        self.assertEqual(len(nonce), 16)

    def test_nonce_uniqueness(self):
        nonces = set()

        for _ in range(20):
            _, nonce = self.key.shufle(b"Test")

            self.assertNotIn(nonce, nonces)

            nonces.add(nonce)

    def test_ciphertext_uniqueness(self):
        data = b"Hello World"

        encoded1, nonce1 = self.key.shufle(data)
        encoded2, nonce2 = self.key.shufle(data)

        self.assertNotEqual(nonce1, nonce2)
        self.assertNotEqual(encoded1, encoded2)

    def test_deterministic_without_nonce(self):
        data = b"Hello World"

        encoded1 = self.key.shufle(
            data, nonce=False
        )

        encoded2 = self.key.shufle(
            data, nonce=False
        )

        self.assertEqual(encoded1, encoded2)

    # ========================================
    # INTEGRITY TESTS
    # ========================================

    def test_modified_signature(self):
        encoded, nonce = self.key.shufle(b"Test")

        modified = bytearray(encoded)
        modified[-1] ^= 1

        with self.assertRaises(ValueError):
            self.key.unshufle(bytes(modified), nonce)

    def test_modified_ciphertext(self):
        encoded, nonce = self.key.shufle(b"Test")

        payload, signature = encoded.split(b"-", 1)

        raw = bytearray(base64.b64decode(payload))
        raw[0] ^= 1

        modified = (
            base64.b64encode(raw)
            + b"-"
            + signature
        )

        with self.assertRaises(ValueError):
            self.key.unshufle(modified, nonce)

    def test_modified_nonce(self):
        encoded, nonce = self.key.shufle(b"Test")

        modified = bytearray(nonce)
        modified[0] ^= 1

        with self.assertRaises(ValueError):
            self.key.unshufle(encoded, bytes(modified))

    def test_wrong_password(self):
        encoded, nonce = self.key.shufle(b"Test")

        wrong_key = sKey(
            b"Wrong password",
            self.salt
        )

        with self.assertRaises(ValueError):
            wrong_key.unshufle(encoded, nonce)

    def test_wrong_salt(self):
        encoded, nonce = self.key.shufle(b"Test")

        wrong_key = sKey(
            self.password,
            secrets.token_bytes(16)
        )

        with self.assertRaises(ValueError):
            wrong_key.unshufle(encoded, nonce)

    def test_modified_padding_flag(self):
        encoded, nonce = self.key.shufle(
            b"Test",
            Padding=True
        )

        with self.assertRaises(ValueError):
            self.key.unshufle(
                encoded,
                nonce,
                Padding=False
            )

    def test_missing_integrity(self):
        encoded, nonce = self.key.shufle(
            b"Test",
            Integrety=False
        )

        with self.assertRaises(ValueError):
            self.key.unshufle(
                encoded,
                nonce,
                require_integrity=True
            )

    def test_invalid_format(self):
        with self.assertRaises(ValueError):
            self.key.unshufle(
                b"Invalid data",
                b""
            )

    def test_invalid_nonce(self):
        encoded, _ = self.key.shufle(b"Test")

        with self.assertRaises(ValueError):
            self.key.unshufle(
                encoded,
                b"invalid"
            )

    # ========================================
    # INTERNAL ALGORITHM TESTS
    # ========================================

    def test_padding_algorithm(self):
        for size in (0, 1, 255, 256, 257, 1024):
            with self.subTest(size=size):
                data = os.urandom(size)

                padded = padding(data)

                self.assertEqual(
                    len(padded) % 256,
                    0
                )

                self.assertEqual(
                    undo_padding(padded),
                    data
                )

    def test_base_conversion(self):
        data = b"\x00\x00Hello World\x00"

        for base in (2, 16, 256, 1024, 1024**2):
            with self.subTest(base=base):
                encoded = bytes_to_base(data, base)

                self.assertEqual(
                    base_to_bytes(encoded, base),
                    data
                )

    def test_arithmetic_variation(self):
        a = 0x9E3779B97F4A7C15
        b = 0xBF58476D1CE4E5B9

        encode = variation(a, b, "Encode")
        decode = variation(a, b, "Decode")

        for size in (0, 1, 16, 32, 256):
            with self.subTest(size=size):
                data = os.urandom(size)
                key = os.urandom(64)

                encoded = encode(data, key)
                decoded = decode(encoded, key)

                self.assertEqual(decoded, data)

    # ========================================
    # AVALANCHE TEST
    # ========================================

    def test_avalanche(self):
        data = os.urandom(32)

        encoded, _ = self.key.shufle(
            data,
            nonce=False,
            Padding=False
        )

        original = base64.b64decode(
            encoded.split(b"-", 1)[0]
        )

        differences = []
        bits = len(original) * 8

        for bit in range(len(data) * 8):
            modified = bytearray(data)

            modified[bit // 8] ^= 1 << (bit % 8)

            encoded, _ = self.key.shufle(
                bytes(modified),
                nonce=False,
                Padding=False
            )

            ciphertext = base64.b64decode(
                encoded.split(b"-", 1)[0]
            )

            difference = (
                int.from_bytes(original, "big")
                ^ int.from_bytes(ciphertext, "big")
            ).bit_count()

            differences.append(difference)

            print(
                f"\rAvalanche test: "
                f"{bit + 1}/{len(data) * 8}",
                end="",
                flush=True
            )

        average = sum(differences) / len(differences)
        percentage = average / bits * 100

        print()
        print(f"Minimum:   {min(differences)} bits")
        print(f"Maximum:   {max(differences)} bits")
        print(f"Average:   {average:.2f}/{bits} bits")
        print(f"Avalanche: {percentage:.2f}%")

        self.assertTrue(
            45 <= percentage <= 55,
            "Weak average avalanche effect"
        )


# ============================================
# PERFORMANCE BENCHMARK
# ============================================

def benchmark():
    print("\n" + "=" * 70)
    print("SHUFLER PERFORMANCE BENCHMARK")
    print("=" * 70)

    start = time.perf_counter()

    key = sKey(
        b"Benchmark password",
        secrets.token_bytes(16)
    )

    key_time = time.perf_counter() - start

    print(f"Key generation:    {key_time:.6f}s")
    print(f"Encoding variants: {len(encodings_encode):,}")
    print(f"Layers:            {len(key.order)}")
    print(f"Arithmetic rounds: {len(key.order) * 16}")

    for size in (16, 256, 1024, 4096, 16384, 16384*2, 16384*4, 16384*8, 16384*16, 16384*16**2):

        data = os.urandom(size)

        start = time.perf_counter()
        encoded, nonce = key.shufle(data)
        encode_time = time.perf_counter() - start

        start = time.perf_counter()
        decoded = key.unshufle(encoded, nonce)
        decode_time = time.perf_counter() - start

        total_size = len(encoded) + len(nonce)

        print("\n" + "-" * 70)
        print(f"Original:       {size:,} bytes")
        print(f"Encrypted:      {total_size:,} bytes")
        print(f"Overhead:       {total_size - size:,} bytes")
        print(f"Encode time:    {encode_time:.6f}s")
        print(f"Decode time:    {decode_time:.6f}s")

        print(
            f"Encode speed:   "
            f"{size / max(encode_time, 1e-12) / 1024**2:.4f} MiB/s"
        )

        print(
            f"Decode speed:   "
            f"{size / max(decode_time, 1e-12) / 1024**2:.4f} MiB/s"
        )

        print(f"Valid:          {decoded == data}")

        if decoded != data:
            return False

    return True


# ============================================
# MAIN TEST SYSTEM
# ============================================

def main():
    start = time.perf_counter()

    print("=" * 70)
    print("THELIB - SHUFLER SECURITY AND FEATURE TEST")
    print("=" * 70)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestShufler
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    benchmark_valid = benchmark()

    total = result.testsRun
    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - errors - skipped

    print("\n" + "=" * 70)
    print("SHUFLER TEST REPORT")
    print("=" * 70)

    print(f"Tests:       {total}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")
    print(f"Errors:      {errors}")
    print(f"Skipped:     {skipped}")
    print(f"Success:     {passed / max(total, 1) * 100:.2f}%")
    print(f"Benchmark:   {'PASS' if benchmark_valid else 'FAIL'}")
    print(f"Total time:  {time.perf_counter() - start:.4f}s")

    print("=" * 70)

    return int(
        not result.wasSuccessful()
        or not benchmark_valid
    )


if __name__ == "__main__":
    raise SystemExit(main())
