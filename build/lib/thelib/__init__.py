import sys
import traceback
import thelib.Exceptions as Exceptions
import os
import shutil
import time


class Config:
    __version__ = "1.0.5"
    TRIGGER_CRASH = os.environ.get("THELIB_CRASH", "0") != "0"
    QUIET_LEVEL = os.environ.get("THELIB_QUIET", "0")

    QUIET = QUIET_LEVEL in ("1", "2")
    SILENT = QUIET_LEVEL == "2"
    ASK_USER = not SILENT

    error_log = []

    all = [
        "thelib.core"
    ]

    __optional__ = [
        "thelib.Shufler",
        "thelib.compressing",
        "thelib.Terminal_maker",
        "thelib.hasher",
        "thelib.Module_Maker",
        "thelib.CRASHDUMPER",
    ]

    Features = {"TempDir": "core.TempDir"}
    Feateures = Features  # Legacy spelling.

    __all__ = [
        "Config",
        "core",
        "ASK",
        "_exit",
        "pause",
        "load_optional"
    ]

    table = str.maketrans(
        "0123456789+-=()",
        "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾"
    )

    linge = "=" * shutil.get_terminal_size().columns
    EXIT_CODES = {
        "normal": 0,
        "unspecified": 1,
        "manual_crash": 700000,
    }

    EXIT_DESCRIPTIONS = {
        "normal": "Normal exit",
        "unspecified": "Unspecified error",
        "manual_crash": "Manual crash triggered",
    }

    # Prefix, Config attribute containing the names, label and tip.
    EXIT_GROUPS = {
        "feature": (
            101,
            "Features",
            "feature",
            "A required feature is missing or broken.\n"
            "Try reinstalling TheLib:\n"
            "  python -m pip install --force-reinstall thelib",
        ),
        "core": (
            404,
            "all",
            "core module",
            "A required core module failed to load.\n"
            "If you are using PyInstaller, make sure to include:\n"
            "  --collect-all thelib\n"
            "Otherwise, check your installation and dependencies.",
        ),
        "optional": (
            405,
            "__optional__",
            "optional module",
            "An optional module is missing or broken.\n"
            "Check its dependencies and packaging configuration.\n"
            "You can continue without this module.",
        ),
    }



def resolve_exit_code(code: int, detailed: bool = False) -> str:
    for name, value in Config.EXIT_CODES.items():
        if code == value:
            return Config.EXIT_DESCRIPTIONS[name]

    prefix, index = divmod(abs(code), 1000)

    for group_prefix, attribute, label, description in Config.EXIT_GROUPS.values():
        if prefix == group_prefix:
            if code < 0 and index == 0:
                return f"Unregistered {label}"

            names = tuple(getattr(Config, attribute))
            if code >= 0 and index < len(names):
                message = f"Failing {label}: {names[index]}"
                if detailed:
                    return f"{message}\nWhat to do next:\n{description}"
                return message


    return f"Unknown TheLib exit code {code}"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def exponent(value):
    return str(value).translate(Config.table)


__version__ = Config.__version__
linge = Config.linge


Banner = "\033[1;32m" + rf"""
{linge}
  ___________  _     _  _______  _        _____  ______ v.{exponent(__version__)}
       |       |     |  |        |          |    |     \
       |       |_____|  |_____   |          |    |_____/
       |       |     |  |        |          |    |     \
       |       |     |  |        |          |    |     |
       |       |     |  |______  |______  __|__  |_____/
    Simple to use. Powerful by design.
{linge}
""" + "\033[0m"


Info_Banner = rf'''
{linge}

  mmmmmm   mmm   mm  mmmmmmmm    mmmm
  ""##""   ###   ##  ##""""""   ##""##
    ##     ##"#  ##  ##        ##    ##
    ##     ## ## ##  #######   ##    ##
    ##     ##  #m##  ##        ##    ##
  mm##mm   ##   ###  ##         ##mm##
  """"""   ""   """  ""          """"

{linge}'''
EBANNER = rf"""
{linge}

█████▄ █████▄  ▄████▄  ▄████  █████▄  ▄████▄ ██▄  ▄██   ██████ ██  ██ ██ ██████
██▄▄█▀ ██▄▄██▄ ██  ██ ██  ▄▄▄ ██▄▄██▄ ██▄▄██ ██ ▀▀ ██   ██▄▄    ████  ██   ██
██     ██   ██ ▀████▀  ▀███▀  ██   ██ ██  ██ ██    ██   ██▄▄▄▄ ██  ██ ██   ██

{linge}
"""

Startup = (
    Banner
    + f"\n\033[1mThis script uses TheLib version {__version__}. "
    "Copyright © 2026 Gabriel Teston. All rights reserved.\n"
    "\033[32mThanks for using TheLib!\033[0m"
)


Config.Banner = Banner
Config.Info_Banner = Info_Banner
Config.Startup = Startup

__doc__ = Banner

if not Config.QUIET:
    clear()
    print(Startup)


class ExitException(BaseException):
    def __init__(self, e="", code=None, a=False):

        if code is None:
            code = 0

        super().__init__(e, code, a)

        if not a:
            print(f"""
STATUS : STOPPED
CODE : {code}
EXCEPTION : '{e}'
\033[0m""")

        try:
            exit(code)
        except Exception:
            pass

        try:
            raise ExitException(e, code, a=True)
        except RecursionError:
            print("Fallback mechanism activated.")

        raise SystemExit(code)


def _exist(name):
    return name in globals() or name in sys.modules


def _status(value, positive="LOADED", negative="NOT LOADED"):
    if value:
        return f"\033[1;32m[{positive}]\033[0m"

    return f"\033[1;33m[{negative}]\033[0m"


def info():
    print(Config.Info_Banner)

    print(f"Version          : {Config.__version__}")
    print(f"Core modules     : {len(Config.all)}")
    print(f"Optional modules : {len(Config.__optional__)}")
    print(f"Features         : {len(Config.Features)}")
    print(f"Error count      : {len(Config.error_log)}")
    print(f"Interactive mode : {Config.ASK_USER}")

    print("\nCORE MODULES")

    for x in Config.all:
        status = _status(_exist(x))
        print(f"  {x:<30} {status}")

    print("\nOPTIONAL MODULES")

    for x in Config.__optional__:
        status = _status(_exist(x))
        print(f"  {x:<30} {status}")

    print("\nFEATURES")

    for x in Config.Features:
        status = _status(_exist(x))
        print(f"  {x:<30} {status}")

    print("=" * 75)


def _exit(c=1, e="undefined", banner=None, clears=True):

    if banner is None:
        banner = EBANNER

    if clears:
        clear()

    print(
        banner,
        "\033[31m",
        "Stopping code:", c,
        "Description: '", e, "'",
        "\nPress Enter to continue. " if Config.ASK_USER else "\n",
        end=""
    )

    try:
        if Config.ASK_USER:
            input()
    except EOFError:
        pass

    raise ExitException(e, c)


def pause(c=1, e="undefined", banner=None):

    if banner is None:
        banner = Config.Banner

    print(
        f"{banner}The script paused execution "
        f"due to an error: {e} (code: {c})"
    )

    try:
        input("Press Enter to continue: ")
    except EOFError:
        pass


def eid(module, front=404, listt=None):

    if listt is None:
        listt = Config.all

    try:
        return int(f"{front}{tuple(listt).index(module):03d}")

    except ValueError:
        return -int(f"{front}000")


def _load_module(name):

    module = __import__(name, fromlist=["*"])

    globals()[name] = module
    globals()[name.rsplit(".", 1)[-1]] = module

    return module


def _load_core():

    for x in Config.all:
        try:
            _load_module(x)

        except Exception as e:
            _exit(
                eid(x),
                f"Failing core module: {x}\n"
                f"Error: {e}\n"
                f"Traceback: {traceback.format_exc()}\n"
            )


def _load_features():

    for feature_name, path in Config.Features.items():

        try:
            globals()[feature_name] = path

            if feature_name not in Config.__all__:
                Config.__all__.append(feature_name)

        except Exception as e:
            _exit(
                eid(feature_name, 101, Config.Features),
                f"Failing feature: {feature_name}\n"
                f"Error: {e}\n"
                f"Traceback: {traceback.format_exc()}\n"
            )


def load_optional(*modules):

    if Config.ASK_USER:
        print("LOADING OPTIONAL MODULES...")
        ts = time.perf_counter()

    if not modules:
        modules = Config.__optional__

    for name in modules:

        x = (
            name
            if name.startswith("thelib.")
            else f"thelib.{name}"
        )

        if x not in Config.__optional__:

            if Config.ASK_USER:
                print(f"{x} UNKNOWN MODULE")

            continue

        if x in globals():

            if Config.ASK_USER:
                print(f"{x} ALREADY LOADED")

            continue

        try:
            t = time.perf_counter()

            if Config.ASK_USER:
                print(f"LOADING {x}...", end="", flush=True)

            _load_module(x)

            if Config.ASK_USER:
                print(
                    f"DONE in "
                    f"{time.perf_counter() - t:.5f}s\n"
                )

        except Exception as e:

            code = eid(x, 405, Config.__optional__)

            Config.error_log.append([code, e])

            if Config.ASK_USER:
                print("FAILED")
                pause(code, e)
    if Config.ASK_USER:

        print("Total loading time: ", time.perf_counter() - ts)


def ASK(value=False):

    Config.ASK_USER = bool(value)

    Exceptions.ASK = Config.ASK_USER


# Manual crash test
if Config.TRIGGER_CRASH:
    _exit(
        700000,
        """
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
!!!! MANUAL CRASH WAS TRIGGERED !!!!
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

The manual crash test is enabled because THELIB_CRASH is set.
This is a diagnostic feature.

To disable the test, add these lines before importing TheLib:

    import os
    os.environ["THELIB_CRASH"] = "0"

Then import TheLib normally:

    import thelib
""",
    )
# CORE INITIALIZATION

core = None

_load_core()


# Feature registration

Config.Features = Config.Feateures = {
    "TempDir": core.TempDir
}

_load_features()


# BACKWARD COMPATIBILITY

all = Config.all
__optional__ = Config.__optional__
__all__ = Config.__all__
Features = Config.Features
Feateures = Features  # Legacy spelling.
error_log = Config.error_log
table = Config.table


def __getattr__(name):

    if name == "ASK_USER":
        return Config.ASK_USER

    raise AttributeError(
        f"module 'thelib' has no attribute '{name}'"
    )


if __name__ == "__main__":
    info()
