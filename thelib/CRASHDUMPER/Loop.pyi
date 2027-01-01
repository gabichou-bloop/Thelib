import threading
from _typeshed import Incomplete as Incomplete

_registry_lock: Incomplete
loops: Incomplete
_hooks: Incomplete

def _record(exc_type, exc_value, exc_tb) -> None: ...
def _register(loop) -> None: ...
def _restore_if_unused() -> None: ...

class DumpLoop(threading.Thread):
    INFO: int
    WARNING: int
    NON_FATAL_ERROR: int
    CRITICAL_ERROR: int
    CRASH: int
    PREFIXES: Incomplete
    DF: Incomplete
    DA: Incomplete
    logs: Incomplete
    running: bool
    lock: Incomplete
    def __init__(self, DF, DA=None, group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None, context=None) -> None: ...
    def log(self, type, message: str, code: int = 1): ...
    def dump(self) -> None: ...
    def crash(self, code: int = 1) -> None: ...
    def run(self) -> None: ...
