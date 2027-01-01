import thelib
import sys
thelib.clear


def execute(code):
    try:
        exec(code, globals())

    except thelib.Exceptions.ManageableException:
        pass

    except Exception as e:
        print(
            f"Unhandled exception: "
            f"{type(e).__name__}: {e}"
        )


commands = (
    "--version", "-v",
    "--help", "-h",
    "--load-optional", "-l",
    "--errors", "-e",
    "--exec", "-x",
    "--commands", "-c",
    "--info", "-i"
)


if len(sys.argv) > 3:
    print("Too many arguments.")
    sys.exit(1)


if len(sys.argv) > 1:
    if sys.argv[1] not in commands:
        print(f"Unknown argument: '{sys.argv[1]}'")
        print("Use --commands to display available commands.")
        sys.exit(2)


# Execute optional Python code before the command.

if len(sys.argv) == 3:
    execute(sys.argv[2])


# Command manager.

if len(sys.argv) == 1:
    thelib.info()


elif sys.argv[1] in ("--version", "-v"):
    print("THELIB version:", thelib.__version__)


elif sys.argv[1] in ("--help", "-h"):
    help(thelib)


elif sys.argv[1] in ("--load-optional", "-l"):
    thelib.load_optional()
    thelib.info()


elif sys.argv[1] in ("--errors", "-e"):

    print("\nMODULE ERRORS")

    for code, error in thelib.error_log:
        print(f"[{code}] {error}")

    print("\nMANAGEABLE EXCEPTIONS")

    for uuid, error in thelib.Exceptions.Exceptions.items():
        print(f"UUID: {uuid}")
        print(error)

    print("\n" + "=" * 75)

    print("Module errors:", len(thelib.error_log))

    print(
        "Manageable exceptions:",
        len(thelib.Exceptions.Exceptions)
    )

    print(
        "Total errors:",
        len(thelib.error_log)
        + len(thelib.Exceptions.Exceptions)
    )

    print("=" * 75)


elif sys.argv[1] in ("--exec", "-x"):
    if len(sys.argv) != 3:
        print("Missing Python code.")
        sys.exit(1)


elif sys.argv[1] in ("--commands", "-c"):
    print("""
THELIB COMMAND LINE INTERFACE

Usage:
    python -m thelib [option] [Python code]

Options:
  -v, --version         Display the library version
  -h, --help            Display library documentation
  -l, --load-optional   Load optional modules
  -e, --errors          Display recorded errors
  -x, --exec            Execute Python code
  -c, --commands        Display available commands
  -i, --info            Display library information

All options accept optional Python code executed
before the selected command.

Examples:
    python -m thelib -i "thelib.load_optional()"
    python -m thelib -e "thelib.TempDir('test?')"
    python -m thelib -x "print('Hello World')"

Without arguments, display library information.
""")


elif sys.argv[1] in ("--info", "-i"):
    thelib.info()
