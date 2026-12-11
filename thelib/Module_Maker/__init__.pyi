from _typeshed import Incomplete

class namespace:
    content: Incomplete
    root: Incomplete
    def __init__(self, content, root) -> None: ...
    def add(self, key, content) -> None: ...
    def getattr(self, name): ...

class module:
    path: Incomplete
    regpath: Incomplete
    banner: Incomplete
    sp: Incomplete
    sm: Incomplete
    def __init__(self, path, regpath, banner: str = '', sp: str = '', sm=None) -> None: ...
    def reg_g(self) -> None: ...
    def reg(self): ...

__version__: str
