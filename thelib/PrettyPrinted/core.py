import string
import sys
import time
import os
charset = string.ascii_letters + " " + string.punctuation + string.digits
from io import TextIOWrapper
from contextlib import contextmanager


class Terminal:
    """Coordinates start at (1, 1) in the upper left. Use one screen at a time."""

    _styles = dict(bold=1, dim=2, italic=3, underline=4, blink=5,
                   reverse=7, hidden=8, strike=9, normal=22,
                   no_italic=23, no_underline=24, no_blink=25,
                   no_reverse=27, visible=28, no_strike=29)
    _colors = "black red green yellow blue magenta cyan white".split()
    _active = False

    @staticmethod
    def write(*values, sep=" ", end=""):
        """Write immediately, without a newline by default."""
        print(*values, sep=sep, end=end, flush=True)

    @staticmethod
    def _csi(code):
        Terminal.write("\x1b[" + code)

    @staticmethod
    def _positive(value):
        if type(value) is not int or value < 1:
            raise ValueError("Expected a positive integer")
        return value

    @staticmethod
    def enable():
        """Enable ANSI on Windows. Return a function to restore the console mode."""
        if not sys.stdout.isatty():
            raise RuntimeError("Run in an interactive terminal")
        if os.name != "nt":
            return lambda: None
        import ctypes
        import msvcrt
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdout.fileno()))
        mode = wintypes.DWORD()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            raise ctypes.WinError(ctypes.get_last_error())

        def set_mode(value):
            if not kernel.SetConsoleMode(handle, value):
                raise ctypes.WinError(ctypes.get_last_error())

        set_mode(mode.value | 5)
        return lambda: set_mode(mode.value)

    @staticmethod
    @contextmanager
    def screen(hide_cursor=True):
        """Use the alternate screen until the with block exits, even on Ctrl+C."""
        if Terminal._active:
            raise RuntimeError("Alternate screens cannot be nested")
        restore = Terminal.enable()
        Terminal._active = True
        try:
            Terminal.enter()
            Terminal.reset()
            Terminal.clear()
            if hide_cursor:
                Terminal.hide_cursor()
            yield Terminal
        finally:
            try:
                Terminal.write("\x1b[0m\x1b[?25h\x1b[?1049l")
            finally:
                Terminal._active = False
                restore()

    @staticmethod
    def enter():
        Terminal._csi("?1049h")

    @staticmethod
    def leave():
        Terminal._csi("?1049l")

    @staticmethod
    def size():
        """Return (columns, rows)."""
        return shutil.get_terminal_size()

    @staticmethod
    def move(x=1, y=1):
        Terminal._csi(f"{Terminal._positive(y)};{Terminal._positive(x)}H")

    @staticmethod
    def at(x, y, *values, **kwargs):
        Terminal.move(x, y)
        Terminal.write(*values, **kwargs)

    @staticmethod
    def shift(dx=0, dy=0):
        """Positive values move right and down."""
        for n, positive, negative in ((dx, "C", "D"), (dy, "B", "A")):
            if n:
                Terminal._csi(str(Terminal._positive(abs(n))) + (positive if n > 0 else negative))

    @staticmethod
    def save_cursor():
        Terminal.write("\x1b7")

    @staticmethod
    def restore_cursor():
        Terminal.write("\x1b8")

    @staticmethod
    def hide_cursor():
        Terminal._csi("?25l")

    @staticmethod
    def show_cursor():
        Terminal._csi("?25h")

    @staticmethod
    def clear(part="all"):
        """Clear all and go home, or erase from cursor toward 'start' or 'end'."""
        Terminal._csi({"all": "2J", "start": "1J", "end": "0J"}[part])
        if part == "all":
            Terminal.move()

    @staticmethod
    def clear_line(part="all"):
        """Erase 'all', 'start' or 'end' of the line without moving."""
        Terminal._csi({"all": "2K", "start": "1K", "end": "0K"}[part])

    @staticmethod
    def scroll(lines=1):
        """Scroll up, or down for negative values."""
        if lines:
            Terminal._csi(str(Terminal._positive(abs(lines))) + ("S" if lines > 0 else "T"))

    @staticmethod
    def reset():
        """Reset colors and text styles."""
        Terminal._csi("0m")

    @staticmethod
    def style(*names):
        """Combine styles, e.g. style('bold', 'underline'). No arguments resets."""
        Terminal._csi(";".join(str(Terminal._styles[n]) for n in names) + "m")

    @staticmethod
    def _color(value, base):
        if isinstance(value, str):
            name = value.lower().replace(" ", "_")
            if name == "default":
                return str(base + 9)
            if name.startswith("bright_"):
                base += 60
                name = name[7:]
            return str(base + Terminal._colors.index(name))
        rgb = isinstance(value, (tuple, list))
        channels = value if rgb else (value,)
        if len(channels) != (3 if rgb else 1) or any(
                type(c) is not int or not 0 <= c <= 255 for c in channels):
            raise ValueError("Use a color name, index 0–255, or (r, g, b)")
        return f"{base + 8};{2 if rgb else 5};" + ";".join(map(str, channels))

    @staticmethod
    def color(fg=None, bg=None):
        """Use names like 'bright_blue', 'default', indexes 0–255, or RGB tuples."""
        codes = [Terminal._color(v, b) for v, b in ((fg, 30), (bg, 40)) if v is not None]
        if codes:
            Terminal._csi(";".join(codes) + "m")

    @staticmethod
    def key():
        """Read one key without Enter or echo. Unix escape sequences arrive in parts."""
        if os.name == "nt":
            import msvcrt
            ch = msvcrt.getwch()
            return ch + msvcrt.getwch() if ch in ("\0", "\xe0") else ch
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setcbreak(fd, termios.TCSANOW)
            return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSANOW, old)


class HistoryWriteFile(TextIOWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.history = []

    def write(self, data):
        result = super().write(data)
        self.history.append(data[:result])
        return result

    def read(self):
        return "".join(self.history)

    def readline(self):
        return self.read().split("\n")[-1]

    def clear_history(self):
        self.history.clear()
class HistoryWriteWrapper:
    def __init__(self, file):
        self.file = file
        self.history = []

    def write(self, data):
        result = self.file.write(data)
        self.history.append(data[:result])
        return result

    def read(self):
        return "".join(self.history)

    def readline(self):
        return self.read().split("\n")[-1]

    def clear_history(self):
        self.history.clear()

    def __getattr__(self, name):
        return getattr(self.file, name)

def matrxprn(*args, sep="", end="\n\033[0m", file=sys.stdout,
             septime=0.02, subseptime=0.001,
             eachend="\r", start="\033[32m"):

    did = ""
    print(file=file, end=start,flush=True)

    for l in sep.join(map(str, args)):
        if l in charset:
            chars = charset
        else:
            chars = "".join(
                chr(i)
                for i in range(max(0, ord(l) - 20), ord(l))
                if chr(i).isprintable()
            ) + l

        for c in chars:
            print(did + c, file=file, flush=True, end=eachend)

            if c == l:
                break

            time.sleep(subseptime)

        time.sleep(septime)
        did += l

    print(did, end=end, file=file, flush=True)
