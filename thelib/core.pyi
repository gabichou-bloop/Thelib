import thelib.Exceptions as Exceptions
import types
from _typeshed import Incomplete as Incomplete

class TheLibExpection(Exceptions.ManageableException): ...
class TempError(Exceptions.ManageableException): ...

class Tempfile:
    path: Incomplete
    mode: Incomplete
    file: Incomplete
    def __init__(self, path, mode) -> None: ...
    def __enter__(self) -> None: ...
    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: types.TracebackType | None): ...
    def delete(self) -> None: ...

class TempDir:
    path: Incomplete
    def __init__(self, path, hidden: bool = False, exist_ok: bool = False) -> None: ...
    def __call__(self, path, mode: str = 'r+'): ...
    def delete(self) -> None: ...

class Colors:
    BLACK: str
    RED: str
    GREEN: str
    YELLOW: str
    BLUE: str
    MAGENTA: str
    CYAN: str
    WHITE: str
    BOLD: str
    UNDERLINE: str
    RESET: str
