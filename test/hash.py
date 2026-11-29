import os
import time
import unittest
import hashlib

os.environ["THELIB_QUIET"] = "1"

from thelib.hasher._encodings import Hashs, HashsReversible


class TestHasher(unittest.TestCase):

    def test_b256_size(self):
        digest = Hashs.b256(b"Hello World")

        self.assertIsInstance(digest, bytes)
        self.assertEqual(len(digest), 32)

    def test_deterministic(self):
        data = b"Hello World"
        expected = Hashs.b256(data)

        for _ in range(10):
            self.assertEqual(Hashs.b256(data), expected)

    def test_different_inputs(self):
        self.assertNotEqual(
            Hashs.b256(b"Hello"),
            Hashs.b256(b"hello")
        )

    def test_empty(self):
        self.assertEqual(len(Hashs.b256(b"")), 32)

    def test_binary(self):
        self.assertEqual(
            len(Hashs.b256(bytes(range(256)))),
            32
        )

    def test_reversible(self):
        data = b"Hello World"

        encoded = HashsReversible.b1(data)
        decoded = HashsReversible.b1ud(encoded, data)

        self.assertEqual(decoded, data)

    def test_reversible_without_nonce(self):
        data = b"Hello World"

        encoded = HashsReversible.b1(data, nonce=False)

        decoded = HashsReversible.b1ud(
            encoded, data, nonce=False
        )

        self.assertEqual(decoded, data)

    def test_nonce(self):
        data = b"Hello World"

        self.assertNotEqual(
            HashsReversible.b1(data),
            HashsReversible.b1(data)
        )

    def test_collisions(self):
        count = 100
        hashes = set()

        start = time.perf_counter()

        for i in range(count):
            digest = Hashs.b256(i.to_bytes(8, "big"))

            self.assertNotIn(
                digest,
                hashes,
                f"Collision detected at input {i}"
            )

            hashes.add(digest)

            print(
                f"\rCollision test: {i + 1}/{count}",
                end="",
                flush=True
            )

        print()
        print(f"Collisions: {count - len(hashes)}")
        print(f"Time: {time.perf_counter() - start:.4f}s")

    def test_avalanche(self):
        data = b"Hello World"
        original = Hashs.b256(data)

        changes = []

        for bit in range(len(data) * 8):
            modified = bytearray(data)

            modified[bit // 8] ^= 1 << (bit % 8)

            digest = Hashs.b256(bytes(modified))

            difference = (
                int.from_bytes(original, "big")
                ^ int.from_bytes(digest, "big")
            ).bit_count()

            changes.append(difference)

            print(
                f"\rAvalanche test: {bit + 1}/{len(data) * 8}",
                end="",
                flush=True
            )

        average = sum(changes) / len(changes)
        percentage = average / 256 * 100

        print()
        print(f"Minimum: {min(changes)} bits")
        print(f"Maximum: {max(changes)} bits")
        print(f"Average: {average:.2f}/256 bits")
        print(f"Avalanche: {percentage:.2f}%")

        self.assertTrue(
            45 <= percentage <= 55,
            "Weak average avalanche effect"
        )


def benchmark(function, name, data, count=10):
    start = time.perf_counter()

    for _ in range(count):
        function(data)

    elapsed = time.perf_counter() - start

    print(f"\n{name}")
    print(f"Operations: {count}")
    print(f"Total time: {elapsed:.6f}s")
    print(f"Average:    {elapsed / count:.6f}s")
    print(f"Hashes/s:   {count / max(elapsed, 1e-12):.2f}")


if __name__ == "__main__":

    print("=" * 70)
    print("THEHASHER - HASH TEST SYSTEM")
    print("=" * 70)

    data = b"Hello World"

    print("Input:  ", data)
    print("B256:   ", Hashs.b256(data).hex())
    print("SHA256: ", hashlib.sha256(data).hexdigest())

    print("=" * 70)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestHasher
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    print("=" * 70)
    print("PERFORMANCE BENCHMARK")
    print("=" * 70)

    benchmark(Hashs.b256, "THEHASHER B256", data)
    benchmark(hashlib.sha256, "SHA-256", data)

    print("=" * 70)

    raise SystemExit(0 if result.wasSuccessful() else 1)