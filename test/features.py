import os
import time
import unittest
import tempfile
from pathlib import Path

os.environ["THELIB_QUIET"] = "1"

import thelib
from thelib import Exceptions

Exceptions.ASK = False

from thelib.core import TempDir, Tempfile
from thelib.Exceptions import ManageableException
from thelib.compressing._encodings import base_encoding, Chunk_encoding
from thelib.Terminal_maker.core import Terminal
from thelib.Shufler._encodings import sKey
from thelib.hasher._encodings import Hashs, HashsReversible


class TestCore(unittest.TestCase):

    def test_tempfile(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "test.txt"
            file = Tempfile(path, "w+")

            with file as f:
                f.write("Hello World")
                f.seek(0)
                self.assertEqual(f.read(), "Hello World")

            file.delete()
            self.assertFalse(path.exists())

    def test_tempdir(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "test"
            directory = TempDir(path)

            self.assertTrue(path.is_dir())

            directory.delete()
            self.assertFalse(path.exists())


class TestExceptionManager(unittest.TestCase):

    def setUp(self):
        Exceptions.clear_exceptions()

    def test_creation(self):
        e = ManageableException("Test", a=False)

        self.assertEqual(e.original_args, ("Test",))
        self.assertIsNotNone(e.id)

    def test_registry(self):
        e = ManageableException("Test", a=False)

        self.assertIs(
            Exceptions.get_exception(str(e.id)),
            e
        )

    def test_delete(self):
        e = ManageableException("Test", a=False)
        uuid = str(e.id)

        e.delete()

        self.assertIsNone(
            Exceptions.get_exception(uuid)
        )

    def test_destroy(self):
        e = ManageableException("Test", a=False)
        uuid = str(e.id)

        e.DESTROY()

        self.assertEqual(e.__dict__, {})
        self.assertEqual(e.args, ())

        # UUID volontairement conservé
        self.assertIs(
            Exceptions.get_exception(uuid),
            e
        )

    def test_destroy_all(self):
        for i in range(10):
            ManageableException(i, a=False)

        count = Exceptions.DESTROY_ALL()

        self.assertEqual(count, 10)
        self.assertEqual(
            Exceptions.count_exceptions(), 10
        )

        for e in Exceptions.Exceptions.values():
            self.assertEqual(e.__dict__, {})

    def test_no_registration(self):
        ManageableException("Test", a=False, r=False)

        self.assertEqual(
            Exceptions.count_exceptions(), 0
        )


class TestCompression(unittest.TestCase):

    DATA = [
        b"",
        b"A",
        b"Hello World",
        bytes(range(256)),
        b"A" * 10000,
        b"ABCDEF" * 1000,
        os.urandom(4096)
    ]

    def test_base_encoding(self):
        for data in self.DATA:
            with self.subTest(size=len(data)):
                encoded = base_encoding.encode(data)
                decoded = base_encoding.decode(encoded)

                self.assertEqual(decoded, data)

    def test_chunk_encoding(self):
        for data in self.DATA:
            with self.subTest(size=len(data)):
                encoded = Chunk_encoding.encode(data)
                decoded = Chunk_encoding.decode(encoded)

                self.assertEqual(decoded, data)

    def test_compression_ratio(self):
        data = b"A" * 10000
        encoded = base_encoding.encode(data)

        self.assertLess(len(encoded), len(data))

    def test_invalid_data(self):
        with self.assertRaises(ManageableException):
            base_encoding.decode(b"\xff")


class TestShufler(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.key = sKey(
            b"THELIB-Test-Password",
            b"1234567890123456"
        )

    def test_roundtrip(self):
        data = b"Hello World"

        encoded, nonce = self.key.shufle(data)
        decoded = self.key.unshufle(encoded, nonce)

        self.assertEqual(decoded, data)

    def test_binary_data(self):
        data = bytes(range(256))

        encoded, nonce = self.key.shufle(data)

        self.assertEqual(
            self.key.unshufle(encoded, nonce),
            data
        )

    def test_nonce(self):
        data = b"Hello World"

        encoded1, nonce1 = self.key.shufle(data)
        encoded2, nonce2 = self.key.shufle(data)

        self.assertNotEqual(nonce1, nonce2)
        self.assertNotEqual(encoded1, encoded2)

    def test_integrity(self):
        encoded, nonce = self.key.shufle(b"Test")

        with self.assertRaises(ValueError):
            self.key.unshufle(encoded + b"X", nonce)

    def test_invalid_nonce(self):
        encoded, nonce = self.key.shufle(b"Test")

        wrong_nonce = bytes([nonce[0] ^ 1]) + nonce[1:]

        with self.assertRaises(ValueError):
            self.key.unshufle(encoded, wrong_nonce)


class TestHasher(unittest.TestCase):

    def test_b1_deterministic(self):
        data = b"Hello World"

        h1 = HashsReversible.b1(data, nonce=False)
        h2 = HashsReversible.b1(data, nonce=False)

        self.assertEqual(h1, h2)

    def test_b1_reversible(self):
        data = b"Hello World"

        encoded = HashsReversible.b1(data)

        decoded = HashsReversible.b1ud(
            encoded, data
        )

        self.assertEqual(decoded, data)

    def test_b256_size(self):
        digest = Hashs.b256(b"Hello World")

        self.assertEqual(len(digest), 32)

    def test_b256_deterministic(self):
        data = b"Hello World"

        self.assertEqual(
            Hashs.b256(data),
            Hashs.b256(data)
        )

    def test_b256_difference(self):
        self.assertNotEqual(
            Hashs.b256(b"Hello"),
            Hashs.b256(b"hello")
        )


class TestTerminal(unittest.TestCase):

    def test_command_registration(self):
        terminal = Terminal()

        terminal.set_command("test", lambda: "OK")

        self.assertIsNotNone(
            terminal.get_command("test")
        )

    def test_command_execution(self):
        terminal = Terminal()

        terminal.set_command(
            "add",
            lambda a, b: int(a) + int(b)
        )

        self.assertEqual(
            terminal.run_command("add", "20", "22"),
            42
        )

    def test_unknown_command(self):
        terminal = Terminal()

        self.assertIsNone(
            terminal.run_command("unknown")
        )

    def test_quit(self):
        terminal = Terminal()

        terminal.quit()

        self.assertFalse(terminal.running)


if __name__ == "__main__":
    start = time.perf_counter()

    print("=" * 70)
    print("THELIB FEATURE TEST SYSTEM")
    print("=" * 70)

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        __import__(__name__)
    )

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("=" * 70)
    print("FEATURE TEST REPORT")
    print("=" * 70)

    total = result.testsRun
    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - errors - skipped

    print(f"Tests:   {total}")
    print(f"Passed:  {passed}")
    print(f"Failed:  {failed}")
    print(f"Errors:  {errors}")
    print(f"Skipped: {skipped}")
    print(f"Success: {passed / max(total, 1) * 100:.2f}%")
    print(f"Time:    {time.perf_counter() - start:.3f}s")

    print("=" * 70)

    raise SystemExit(0 if result.wasSuccessful() else 1)