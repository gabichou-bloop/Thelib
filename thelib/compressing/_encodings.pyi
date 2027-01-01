import thelib.Exceptions
from _typeshed import Incomplete as Incomplete

table: Incomplete
complet_table = table

class CompressException(thelib.Exceptions.ManageableException): ...

class base_encoding:
    MAX_SIZE: Incomplete
    @staticmethod
    def encode(data: bytes): ...
    @staticmethod
    def decode(data: bytes): ...

class Chunk_encoding:
    WINDOW_SIZE: int
    @staticmethod
    def find_pattern(data: bytes, index: int): ...
    @staticmethod
    def encode(data: bytes): ...
    @staticmethod
    def decode(data: bytes): ...
