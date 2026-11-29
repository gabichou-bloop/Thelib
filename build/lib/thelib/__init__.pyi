from typing import Any, NoReturn, ClassVar
from collections.abc import Iterable
from types import ModuleType

from . import core as core
from . import Exceptions as Exceptions
from . import Shufler as Shufler
from . import compressing as compressing
from . import Terminal_maker as Terminal_maker

from .core import TempDir as TempDir


class Config:
    __version__: ClassVar[str]

    ASK_USER: ClassVar[bool]
    QUIET: ClassVar[bool]

    error_log: ClassVar[list[list[Any]]]

    all: ClassVar[list[str]]
    __optional__: ClassVar[list[str]]
    __all__: ClassVar[list[str]]

    Feateures: ClassVar[dict[str, Any]]

    table: ClassVar[dict[int, int]]
    linge: ClassVar[str]

    Banner: ClassVar[str]
    Info_Banner: ClassVar[str]
    Startup: ClassVar[str]


class ExitException(BaseException):
    def __init__(
        self,
        e: Any = ...,
        code: int | None = ...,
        a: bool = ...
    ) -> NoReturn: ...


__version__: str
__optional__: list[str]
__all__: list[str]

all: list[str]
Feateures: dict[str, Any]
error_log: list[list[Any]]

ASK_USER: bool

Banner: str
Info_Banner: str
Startup: str

linge: str
table: dict[int, int]


def clear() -> None: ...

def exponent(value: Any) -> str: ...

def info() -> None: ...

def _exist(name: str) -> bool: ...

def _status(
    value: Any,
    positive: str = ...,
    negative: str = ...
) -> str: ...

def _exit(
    c: int = ...,
    e: Any = ...,
    banner: str | None = ...,
    clears: bool = ...
) -> NoReturn: ...

def pause(
    c: int = ...,
    e: Any = ...,
    banner: str | None = ...
) -> None: ...

def eid(
    module: str,
    front: int = ...,
    listt: Iterable[str] | None = ...
) -> int: ...

def _load_module(name: str) -> ModuleType: ...

def _load_core() -> None: ...

def _load_features() -> None: ...

def load_optional(*modules: str) -> None: ...

def ASK(value: bool = ...) -> None: ...