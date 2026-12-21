from thelib.Terminal_maker.core import Terminal
import os
import time
import unittest
import io
import ctypes

from unittest.mock import patch, MagicMock
from contextlib import redirect_stdout

os.environ["THELIB_QUIET"] = "1"


class TestTerminal(unittest.TestCase):

    def setUp(self):
        self.terminal = Terminal()

    # ==============================
    # CORE TESTS
    # ==============================

    def test_initialization(self):
        self.assertTrue(self.terminal.running)
        self.assertIsInstance(self.terminal.commands, dict)

    def test_default_commands(self):
        self.assertIn("help", self.terminal.commands)
        self.assertIn("quit", self.terminal.commands)

    def test_custom_title(self):
        self.terminal.title = "THELIB TEST TERMINAL"
        self.assertEqual(
            self.terminal.title,
            "THELIB TEST TERMINAL"
        )

    def test_custom_prefix(self):
        self.terminal.prefix = "TEST >>> "
        self.assertEqual(
            self.terminal.prefix,
            "TEST >>> "
        )

    def test_custom_banner(self):
        self.terminal.banner = "Welcome to THELIB"
        self.assertEqual(
            self.terminal.banner,
            "Welcome to THELIB"
        )

    # ==============================
    # COMMAND TESTS
    # ==============================

    def test_register_command(self):
        def func(): return "OK"

        self.terminal.set_command("test", func)

        self.assertIs(
            self.terminal.get_command("test"),
            func
        )

    def test_execute_command(self):
        self.terminal.set_command(
            "hello",
            lambda: "Hello World"
        )

        self.assertEqual(
            self.terminal.run_command("hello"),
            "Hello World"
        )

    def test_command_arguments(self):
        self.terminal.set_command(
            "add",
            lambda a, b: int(a) + int(b)
        )

        self.assertEqual(
            self.terminal.run_command("add", "20", "22"),
            42
        )

    def test_multiple_arguments(self):
        self.terminal.set_command(
            "echo",
            lambda *args: " ".join(args)
        )

        self.assertEqual(
            self.terminal.run_command(
                "echo", "Hello", "World", "123"
            ),
            "Hello World 123"
        )

    def test_override_command(self):
        self.terminal.set_command("test", lambda: 1)
        self.terminal.set_command("test", lambda: 2)

        self.assertEqual(
            self.terminal.run_command("test"),
            2
        )

    def test_unknown_command(self):
        self.assertIsNone(
            self.terminal.get_command("unknown")
        )

        self.assertIsNone(
            self.terminal.run_command("unknown")
        )

    def test_command_exception(self):
        def error():
            raise ValueError("Test error")

        self.terminal.set_command("error", error)

        with self.assertRaises(ValueError):
            self.terminal.run_command("error")

    def test_quit(self):
        self.terminal.quit()
        self.assertFalse(self.terminal.running)

    # ==============================
    # INTERACTIVE TERMINAL TESTS
    # ==============================

    def simulate(self, commands):
        output = io.StringIO()

        with patch.object(
            ctypes,
            "windll",
            MagicMock(),
            create=True
        ):
            with patch(
                "builtins.input",
                side_effect=commands
            ):
                with redirect_stdout(output):
                    self.terminal.run()

        return output.getvalue()

    def test_interactive_command(self):
        self.terminal.set_command(
            "hello",
            lambda: "Hello World!"
        )

        output = self.simulate([
            "hello",
            "quit"
        ])

        self.assertIn("Hello World!", output)
        self.assertFalse(self.terminal.running)

    def test_interactive_arguments(self):
        self.terminal.set_command(
            "multiply",
            lambda a, b: int(a) * int(b)
        )

        output = self.simulate([
            "multiply 6 7",
            "quit"
        ])

        self.assertIn("42", output)

    def test_interactive_invalid_command(self):
        self.terminal.wcm = "COMMAND NOT FOUND"

        output = self.simulate([
            "invalid_command",
            "quit"
        ])

        self.assertIn("COMMAND NOT FOUND", output)

    def test_interactive_error(self):
        self.terminal.error_message = "TERMINAL ERROR"

        def error():
            raise ValueError("Test exception")

        self.terminal.set_command("error", error)

        output = self.simulate([
            "error",
            "quit"
        ])

        self.assertIn("TERMINAL ERROR", output)
        self.assertIn("Test exception", output)

    def test_interactive_empty_input(self):
        output = self.simulate([
            "",
            "   ",
            "quit"
        ])

        self.assertNotIn(self.terminal.wcm, output)

    def test_interactive_banner(self):
        self.terminal.banner = "THELIB TERMINAL TEST"

        output = self.simulate(["quit"])

        self.assertIn("THELIB TERMINAL TEST", output)

    def test_interactive_quit_message(self):
        self.terminal.quit_message = "TERMINAL CLOSED"

        output = self.simulate(["quit"])

        self.assertIn("TERMINAL CLOSED", output)

    def test_interactive_help(self):
        output = self.simulate([
            "help",
            "quit"
        ])

        self.assertIn(
            "Help is not available",
            output
        )

    def test_interactive_multiple_commands(self):
        self.terminal.set_command(
            "add",
            lambda a, b: int(a) + int(b)
        )

        self.terminal.set_command(
            "echo",
            lambda *args: " ".join(args)
        )

        output = self.simulate([
            "add 15 27",
            "echo Hello THELIB",
            "unknown",
            "quit"
        ])

        self.assertIn("42", output)
        self.assertIn("Hello THELIB", output)
        self.assertIn(self.terminal.wcm, output)


# ==============================
# PERFORMANCE BENCHMARK
# ==============================

def benchmark():
    terminal = Terminal()

    terminal.set_command(
        "add",
        lambda a, b: a + b
    )

    count = 100000

    start = time.perf_counter()

    for _ in range(count):
        terminal.run_command("add", 20, 22)

    elapsed = time.perf_counter() - start

    print("\n" + "=" * 70)
    print("TERMINAL PERFORMANCE BENCHMARK")
    print("=" * 70)

    print(f"Commands:       {count:,}")
    print(f"Total time:     {elapsed:.6f}s")
    print(f"Average:        {elapsed / count:.9f}s")
    print(f"Commands/sec:   {count / max(elapsed, 1e-12):,.2f}")


# ==============================
# MAIN TEST SYSTEM
# ==============================

def main():
    start = time.perf_counter()

    print("=" * 70)
    print("THELIB - TERMINAL MAKER TEST SYSTEM")
    print("=" * 70)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestTerminal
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
    print("TERMINAL MAKER TEST REPORT")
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
