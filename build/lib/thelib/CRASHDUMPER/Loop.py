import os
import sys
import threading
import traceback
import weakref


_registry_lock = threading.RLock()
loops = weakref.WeakSet()
_hooks = None

def _record(exc_type, exc_value, exc_tb):
    if issubclass(exc_type, SystemExit):
        return
    message = "[CRASH] UNHANDLED EXCEPTION\n" + "".join(
        traceback.format_exception(exc_type, exc_value, exc_tb)
    )
    with _registry_lock:
        active = list(loops)
    for loop in active:
        try:
            with loop.lock:
                loop.code = 1
                loop.logs.append(message)
            loop.dump()
        except Exception as error:
            print(f"[CRASHDUMPER] Dump failed: {error}", file=sys.stderr)
    print("[CRASH] PROGRAM CRASHED", file=sys.stderr)


def _register(loop):
    global _hooks
    with _registry_lock:
        if _hooks is None:
            previous_main = sys.excepthook
            previous_thread = threading.excepthook

            def main_hook(kind, value, tb):
                try:
                    _record(kind, value, tb)
                finally:
                    previous_main(kind, value, tb)

            def thread_hook(args):
                try:
                    _record(args.exc_type, args.exc_value, args.exc_traceback)
                finally:
                    previous_thread(args)

            _hooks = (main_hook, thread_hook, previous_main, previous_thread)
            sys.excepthook = main_hook
            threading.excepthook = thread_hook
        loops.add(loop)
        weakref.finalize(loop, _restore_if_unused)


def _restore_if_unused():
    global _hooks
    with _registry_lock:
        # A finalizer can run before WeakSet removes its dead reference.
        if _hooks is None or any(True for _ in loops):
            return
        main, thread, previous_main, previous_thread = _hooks
        if sys.excepthook is main:
            sys.excepthook = previous_main
        if threading.excepthook is thread:
            threading.excepthook = previous_thread
        _hooks = None


class DumpLoop(threading.Thread):
    INFO = 0
    WARNING = 1
    NON_FATAL_ERROR = 2
    CRITICAL_ERROR = 3
    CRASH = 4

    PREFIXES = {
        INFO: "[INFO]",
        WARNING: "[WARNING]",
        NON_FATAL_ERROR: "[ERROR]",
        CRITICAL_ERROR: "[CRITICAL]",
        CRASH: "[CRASH]",
    }

    def __init__(self, DF, DA=None, group=None, target=None,
                 name=None, args=(), kwargs=None, *,
                 daemon=None, context=None):

        options = {}
        if context is not None:
            options["context"] = context

        super().__init__(
            group=group,
            target=target,
            name=name,
            args=(*args, self),
            kwargs=kwargs,
            daemon=daemon,
            **options
        )
        self.code = 0
        self.DF = DF
        self.DA = DA
        self.logs = []
        self.running = True
        self.lock = threading.RLock()

        _register(self)

    def log(self, type, message: str, code=1):
        if not isinstance(message, str):
            raise TypeError("Invalid message", message)

        if type not in self.PREFIXES:
            raise ValueError("Invalid message type", type)

        text = f"{self.PREFIXES[type]} {message}"

        stream = sys.stderr if type >= 2 else sys.stdout

        with self.lock:
            self.logs.append(text)
            print(text, file=stream)

        if type == self.CRASH:
            self.crash(code)

    def dump(self):
        with self.lock:
            with open(self.DF, "w", encoding="utf-8") as f:
                f.write("\n".join(self.logs))

        if self.DA is not None:
            self.DA(self)

    def crash(self, code=1):
        self.running = False
        self.dump()
        if threading.current_thread() is threading.main_thread():
            sys.exit(code)

        # SystemExit alone would leave the rest of the process running.
        for stream in (sys.stdout, sys.stderr):
            try:
                stream.flush()
            except Exception:
                pass
        os._exit(0 if code is None else code if isinstance(code, int) else 1)

    def run(self):
        self.running = True
        try:
            super().run()
        except SystemExit as error:
            if self.running and error.code not in (0, None):
                self.log(self.CRITICAL_ERROR, f"Exited with code {error.code}")
                self.code = error.code                
                self.dump()
            raise
        finally:
            self.running = False
    def join(self, timeout = None):
        super().join(timeout)
        return self.code
