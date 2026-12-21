import os
import importlib
import time

os.environ["THELIB_QUIET"] = "1"

passed = 0
failed = 0

GREEN = "\033[92m"
RED = "\033[91m"
CYAN = "\033[96m"
RESET = "\033[0m"


def test(name, function):
    global passed, failed

    start = time.perf_counter()

    try:
        function()
        elapsed = time.perf_counter() - start
        passed += 1

        print(
            f"{GREEN}[PASS]{RESET} {name} "
            f"({elapsed:.4f}s)"
        )

    except Exception as e:
        failed += 1
        print(f"{RED}[FAIL]{RESET} {name}")
        print(f"       {type(e).__name__}: {e}")


def test_import(name):
    importlib.import_module(name)


def test_exception():
    from thelib.Exceptions import ManageableException

    e = ManageableException("Test", a=False)

    assert e.original_args == ("Test",)
    assert e.id is not None
    assert e.timestamp is not None


def test_registry():
    from thelib.Exceptions import (
        ManageableException,
        get_exception,
        delete_exception
    )

    e = ManageableException("Registry test", a=False)
    uuid = str(e.id)

    assert get_exception(uuid) is e

    delete_exception(uuid)

    assert get_exception(uuid) is None


def test_destroy():
    from thelib.Exceptions import ManageableException

    e = ManageableException("Destroy test", a=False)

    e.DESTROY()

    assert e.__dict__ == {}
    assert e.args == ()
    assert e.__traceback__ is None


def test_destroy_init():
    from thelib.Exceptions import ManageableException

    e = ManageableException(
        "Automatic destroy test",
        a=False,
        d=True
    )

    assert e.__dict__ == {}
    assert e.args == ()


def main():
    start = time.perf_counter()

    print(CYAN + "=" * 70)
    print("THELIB AUTOMATED TEST SYSTEM")
    print("=" * 70 + RESET)

    modules = [
        "thelib",
        "thelib.core",
        "thelib.Exceptions",
        "thelib.Shufler",
        "thelib.hasher",
        "thelib.compressing",
        "thelib.Terminal_maker"
    ]

    for module in modules:
        test(
            f"Import {module}",
            lambda m=module: test_import(m)
        )

    test("Exception creation", test_exception)
    test("Exception registry", test_registry)
    test("Exception DESTROY", test_destroy)
    test("Automatic destruction", test_destroy_init)

    total = passed + failed

    print("=" * 70)
    print(f"Tests:   {total}")
    print(f"Passed:  {GREEN}{passed}{RESET}")
    print(f"Failed:  {RED}{failed}{RESET}")
    print(f"Success: {passed / total * 100:.2f}%")
    print(f"Time:    {time.perf_counter() - start:.4f}s")
    print("=" * 70)

    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
