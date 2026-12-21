from thelib.compressing._encodings import (
    base_encoding,
    Chunk_encoding
)
from thelib import Exceptions
import thelib
import os
import time
import unittest
import zlib

os.environ["THELIB_QUIET"] = "1"


Exceptions.ASK = False


class TestCompression(unittest.TestCase):

    def roundtrip(self, encoder, data):
        compressed = encoder.encode(data)
        decompressed = encoder.decode(compressed)

        self.assertIsInstance(compressed, bytes)
        self.assertEqual(decompressed, data)

    def test_base_empty(self):
        self.roundtrip(base_encoding, b"")

    def test_base_single_byte(self):
        self.roundtrip(base_encoding, b"A")

    def test_base_text(self):
        self.roundtrip(
            base_encoding,
            b"Hello World! THELIB Compression System"
        )

    def test_base_repeated(self):
        self.roundtrip(base_encoding, b"A" * 10000)

    def test_base_binary(self):
        self.roundtrip(base_encoding, bytes(range(256)))

    def test_base_random(self):
        self.roundtrip(base_encoding, os.urandom(4096))

    def test_base_compression(self):
        data = b"A" * 10000
        compressed = base_encoding.encode(data)

        self.assertLess(len(compressed), len(data))

    def test_base_repeat_limits(self):
        for size in (1, 5, 6, 7, 255, 256, 65535):
            with self.subTest(size=size):
                self.roundtrip(
                    base_encoding,
                    b"A" * size
                )

    def test_chunk_empty(self):
        self.roundtrip(Chunk_encoding, b"")

    def test_chunk_text(self):
        self.roundtrip(
            Chunk_encoding,
            b"Hello World"
        )

    def test_chunk_binary(self):
        self.roundtrip(
            Chunk_encoding,
            bytes(range(256))
        )

    def test_chunk_random(self):
        self.roundtrip(
            Chunk_encoding,
            os.urandom(4096)
        )

    def test_chunk_patterns(self):
        for pattern in (
            b"AB",
            b"ABC",
            b"Hello World",
            bytes(range(128))
        ):
            with self.subTest(pattern=pattern):
                self.roundtrip(
                    Chunk_encoding,
                    pattern * 100
                )

    def test_chunk_size_limits(self):
        for size in (
            65534,
            65535,
            65536,
            65537,
            131070,
            131071
        ):
            with self.subTest(size=size):
                self.roundtrip(
                    Chunk_encoding,
                    b"A" * size
                )

    def test_base_invalid_data(self):
        with self.assertRaises(
            (Exceptions.ManageableException, ValueError)
        ):
            base_encoding.decode(b"\xff")

    def test_chunk_invalid_data(self):
        with self.assertRaises(
            (Exceptions.ManageableException, ValueError)
        ):
            Chunk_encoding.decode(b"\xff")


def benchmark(name, encode, decode, data):
    print(f"\n{name}")

    try:
        start = time.perf_counter()
        compressed = encode(data)
        encode_time = time.perf_counter() - start

        start = time.perf_counter()
        decompressed = decode(compressed)
        decode_time = time.perf_counter() - start

        ratio = len(compressed) / max(len(data), 1)
        saving = (1 - ratio) * 100

        valid = decompressed == data

        print(f"Original:     {len(data):,} bytes")
        print(f"Compressed:   {len(compressed):,} bytes")
        print(f"Ratio:        {ratio * 100:.4f}%")
        print(f"Space saved:  {saving:.4f}%")
        print(f"Encode time:  {encode_time:.6f}s")
        print(f"Decode time:  {decode_time:.6f}s")

        print(
            f"Encode speed: "
            f"{len(data) / max(encode_time, 1e-12) / 1024**2:.2f} MiB/s"
        )

        print(
            f"Decode speed: "
            f"{len(data) / max(decode_time, 1e-12) / 1024**2:.2f} MiB/s"
        )

        print(f"Valid:        {valid}")

        return valid

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        return False


def main():
    print("=" * 70)
    print("THELIB - RTL COMPRESSION TEST SYSTEM")
    print("=" * 70)

    start = time.perf_counter()

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestCompression
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    datasets = {
        "Repeated bytes": b"A" * 100000,
        "Repeated patterns": b"ABCDEF" * 10000,
        "Text": b"Hello World! THELIB Compression System. " * 1000,
        "Binary": bytes(range(256)) * 100,
        "Random": os.urandom(10000)
    }

    benchmark_valid = True

    for name, data in datasets.items():

        print("\n" + "=" * 70)
        print(f"DATASET: {name}")
        print("=" * 70)

        benchmark_valid &= benchmark(
            "RTL BASE ENCODING",
            base_encoding.encode,
            base_encoding.decode,
            data
        )

        benchmark_valid &= benchmark(
            "RTL CHUNK ENCODING",
            Chunk_encoding.encode,
            Chunk_encoding.decode,
            data
        )

        benchmark_valid &= benchmark(
            "ZLIB DEFLATE",
            zlib.compress,
            zlib.decompress,
            data
        )

    total = result.testsRun
    errors = len(result.errors)
    failed = len(result.failures)
    skipped = len(result.skipped)
    passed = total - errors - failed - skipped

    print("\n" + "=" * 70)
    print("COMPRESSION TEST REPORT")
    print("=" * 70)

    print(f"Tests:       {total}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")
    print(f"Errors:      {errors}")
    print(f"Skipped:     {skipped}")
    print(f"Success:     {passed / max(total, 1) * 100:.2f}%")
    print(f"Benchmarks:  {'PASS' if benchmark_valid else 'FAIL'}")
    print(f"Total time:  {time.perf_counter() - start:.4f}s")

    print("=" * 70)

    return int(
        not result.wasSuccessful()
        or not benchmark_valid
    )


if __name__ == "__main__":
    raise SystemExit(main())
