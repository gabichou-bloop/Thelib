import os
import io
import json
import time
import uuid
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout

os.environ["THELIB_QUIET"] = "1"

from thelib import Exceptions
from thelib.Exceptions import ManageableException


class TestExceptionManager(unittest.TestCase):

    def setUp(self):
        Exceptions.ASK = False
        Exceptions.clear_exceptions()

    def tearDown(self):
        Exceptions.clear_exceptions()

    # ========================================
    # CREATION TESTS
    # ========================================

    def test_creation(self):
        e = ManageableException("Test", a=False)

        self.assertIsInstance(e, Exception)
        self.assertIsInstance(e.id, uuid.UUID)
        self.assertIsNotNone(e.timestamp)

    def test_arguments(self):
        e = ManageableException("Test", "Super", 404)

        self.assertEqual(
            e.original_args,
            ("Test", "Super", 404)
        )

    def test_description(self):
        e = ManageableException("Test description")

        self.assertIn("Test description", str(e))

    def test_unique_uuid(self):
        ids = set()

        for _ in range(100):
            e = ManageableException("Test")

            self.assertNotIn(e.id, ids)
            ids.add(e.id)

    def test_timestamp(self):
        e = ManageableException("Test")

        self.assertIsNotNone(e.timestamp.tzinfo)

    def test_raise(self):
        with self.assertRaises(ManageableException):
            raise ManageableException("Test")

    def test_inheritance(self):

        class CustomException(ManageableException):
            """Custom exception for testing."""

        e = CustomException("Custom error")

        self.assertIsInstance(e, ManageableException)
        self.assertIn("CustomException", str(e))

    # ========================================
    # REGISTRY TESTS
    # ========================================

    def test_registration(self):
        e = ManageableException("Test", r=True)

        self.assertIs(
            Exceptions.get_exception(str(e.id)),
            e
        )

    def test_no_registration(self):
        ManageableException("Test", r=False)

        self.assertEqual(
            Exceptions.count_exceptions(), 0
        )

    def test_count(self):
        for i in range(100):
            ManageableException(i)

        self.assertEqual(
            Exceptions.count_exceptions(), 100
        )

    def test_last_exception(self):
        ManageableException("First")
        ManageableException("Second")

        last = ManageableException("Third")

        self.assertIs(
            Exceptions.last_exception(),
            last
        )

    def test_empty_registry(self):
        self.assertIsNone(
            Exceptions.last_exception()
        )

    def test_unknown_uuid(self):
        self.assertIsNone(
            Exceptions.get_exception(str(uuid.uuid4()))
        )

    def test_delete(self):
        e = ManageableException("Test")
        eid = str(e.id)

        e.delete()

        self.assertIsNone(
            Exceptions.get_exception(eid)
        )

        # Deleting does not destroy the object
        self.assertEqual(
            e.original_args,
            ("Test",)
        )

    def test_delete_by_uuid(self):
        e = ManageableException("Test")
        eid = str(e.id)

        Exceptions.delete_exception(eid)

        self.assertIsNone(
            Exceptions.get_exception(eid)
        )

    def test_clear(self):
        for i in range(10):
            ManageableException(i)

        Exceptions.clear_exceptions()

        self.assertEqual(
            Exceptions.count_exceptions(), 0
        )

    # ========================================
    # DESTROY TESTS
    # ========================================

    def test_destroy_attributes(self):
        e = ManageableException("Test")

        e.DESTROY()

        self.assertEqual(e.__dict__, {})
        self.assertEqual(e.args, ())

    def test_destroy_traceback(self):
        try:
            raise ManageableException("Test")

        except ManageableException as e:
            self.assertIsNotNone(e.__traceback__)

            e.DESTROY()

            self.assertIsNone(e.__traceback__)
            self.assertIsNone(e.__cause__)
            self.assertIsNone(e.__context__)

    def test_destroy_uuid_retention(self):
        e = ManageableException("Test")
        eid = str(e.id)

        e.DESTROY()

        # Intentional UUID retention
        self.assertIs(
            Exceptions.get_exception(eid),
            e
        )

        self.assertEqual(
            Exceptions.count_exceptions(), 1
        )

    def test_destroy_automatic(self):
        e = ManageableException(
            "Test",
            a=False,
            d=True
        )

        self.assertEqual(e.__dict__, {})
        self.assertEqual(e.args, ())

    def test_destroy_without_registration(self):
        e = ManageableException(
            "Test",
            a=False,
            r=False,
            d=True
        )

        self.assertEqual(e.__dict__, {})

        self.assertEqual(
            Exceptions.count_exceptions(), 0
        )

    def test_destroy_twice(self):
        e = ManageableException("Test")

        e.DESTROY()
        e.DESTROY()

        self.assertEqual(e.__dict__, {})

    def test_destroy_all(self):
        for i in range(100):
            ManageableException(i)

        count = Exceptions.DESTROY_ALL()

        self.assertEqual(count, 100)

        self.assertEqual(
            Exceptions.count_exceptions(), 100
        )

        for e in Exceptions.Exceptions.values():
            self.assertEqual(e.__dict__, {})
            self.assertEqual(e.args, ())

    def test_destroy_all_empty(self):
        self.assertEqual(
            Exceptions.DESTROY_ALL(), 0
        )

    def test_is_destroyed(self):
        e = ManageableException("Test")

        self.assertFalse(e.is_destroyed())

        e.DESTROY()

        self.assertTrue(e.is_destroyed())

    def test_destroyed_attribute_access(self):
        e = ManageableException("Test")

        e.DESTROY()

        self.assertIsNone(e.id)
        self.assertIsNone(e.timestamp)
        self.assertIsNone(e.original_args)

    def test_destroyed_item_access(self):
        e = ManageableException("Test")

        e.DESTROY()

        self.assertIsNone(e["id"])
        self.assertIsNone(e[0])

    def test_destroyed_state(self):
        e = ManageableException("Test")

        e.DESTROY()

        self.assertIsNone(e.__getstate__())

    def test_destroy_global_reference(self):
        e = ManageableException("Test")

        name = "_THELIB_TEST_REFERENCE"

        setattr(Exceptions, name, e)

        try:
            e.DESTROY()

            self.assertNotIn(
                name,
                vars(Exceptions)
            )

        finally:
            vars(Exceptions).pop(name, None)

    # ========================================
    # EXPORT TESTS
    # ========================================

    def test_export_json(self):
        e = ManageableException("Test", 404)
        eid = str(e.id)

        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "exceptions.json"

            Exceptions.export_logs(path)

            self.assertTrue(path.exists())

            with open(path, encoding="utf-8") as file:
                data = json.load(file)

            self.assertIn(eid, data)

            self.assertEqual(
                data[eid]["type"],
                "ManageableException"
            )

            self.assertEqual(
                data[eid]["arguments"],
                ["Test", "404"]
            )

    def test_export_empty(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "exceptions.json"

            Exceptions.export_logs(path)

            with open(path, encoding="utf-8") as file:
                data = json.load(file)

            self.assertEqual(data, {})

    def test_export_destroyed(self):
        e = ManageableException("Test")
        eid = str(e.id)

        e.DESTROY()

        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "exceptions.json"

            Exceptions.export_logs(path)

            with open(path, encoding="utf-8") as file:
                data = json.load(file)

            self.assertIn(eid, data)

            self.assertEqual(
                data[eid]["status"],
                "DESTROYED"
            )

    # ========================================
    # INTERACTIVE TESTS
    # ========================================

    def test_interactive_mode(self):
        output = io.StringIO()

        with patch.object(Exceptions, "clear"):
            with patch("builtins.input", return_value=""):
                with redirect_stdout(output):
                    ManageableException(
                        "Interactive test",
                        a=True
                    )

        text = output.getvalue()

        self.assertIn("MANAGEABLE EXCEPTION", text)
        self.assertIn("Interactive test", text)
        self.assertIn("Documentation", text)
        self.assertIn("Timestamp", text)
        self.assertIn("Docstring", text)

    def test_silent_mode(self):
        output = io.StringIO()

        with redirect_stdout(output):
            ManageableException(
                "Silent test",
                a=False
            )

        self.assertEqual(output.getvalue(), "")

    def test_ask_configuration(self):
        Exceptions.ASK = False

        with patch("builtins.input") as mocked_input:
            ManageableException("Test")

            mocked_input.assert_not_called()


# ============================================
# PERFORMANCE BENCHMARK
# ============================================

def benchmark(count=10000):

    Exceptions.ASK = False
    Exceptions.clear_exceptions()

    print("\n" + "=" * 70)
    print("EXCEPTION MANAGER PERFORMANCE BENCHMARK")
    print("=" * 70)

    start = time.perf_counter()

    for i in range(count):
        ManageableException(i, a=False)

    creation_time = time.perf_counter() - start

    print(f"Exceptions:       {count:,}")
    print(f"Creation time:    {creation_time:.6f}s")
    print(f"Exceptions/sec:   {count / max(creation_time, 1e-12):,.2f}")

    # Registry lookup benchmark

    ids = list(Exceptions.Exceptions)

    start = time.perf_counter()

    for eid in ids:
        Exceptions.get_exception(eid)

    lookup_time = time.perf_counter() - start

    print(f"Lookup time:      {lookup_time:.6f}s")
    print(f"Lookups/sec:      {count / max(lookup_time, 1e-12):,.2f}")

    # Destruction benchmark

    start = time.perf_counter()

    destroyed = Exceptions.DESTROY_ALL()

    destroy_time = time.perf_counter() - start

    print(f"Destroyed:        {destroyed:,}")
    print(f"Destroy time:     {destroy_time:.6f}s")
    print(f"Destructions/sec: {destroyed / max(destroy_time, 1e-12):,.2f}")

    print(
        f"UUIDs retained:   "
        f"{Exceptions.count_exceptions():,}"
    )

    Exceptions.clear_exceptions()

    print("=" * 70)


# ============================================
# MAIN TEST SYSTEM
# ============================================

def main():

    start = time.perf_counter()

    print("=" * 70)
    print("THELIB - EXCEPTION MANAGER TEST SYSTEM")
    print("=" * 70)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestExceptionManager
    )

    result = unittest.TextTestRunner(
        verbosity=2
    ).run(suite)

    benchmark()

    total = result.testsRun
    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - errors - skipped

    print("\n" + "=" * 70)
    print("EXCEPTION MANAGER TEST REPORT")
    print("=" * 70)

    print(f"Tests:       {total}")
    print(f"Passed:      {passed}")
    print(f"Failed:      {failed}")
    print(f"Errors:      {errors}")
    print(f"Skipped:     {skipped}")
    print(f"Success:     {passed / max(total, 1) * 100:.2f}%")
    print(f"Total time:  {time.perf_counter() - start:.6f}s")

    print("=" * 70)

    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())