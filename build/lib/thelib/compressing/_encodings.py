"""RTL COMPRESSION system"""

import thelib.Exceptions

table = ["Char", "Chunk", "Repeat"]
complet_table = table


class CompressException(thelib.Exceptions.ManageableException):
    """Something went wrong during compression/decompression."""


class base_encoding():

    MAX_SIZE = 16 * 1024 * 1024

    @staticmethod
    def encode(data: bytes):
        if len(data) > base_encoding.MAX_SIZE:
            raise CompressException("Input size limit exceeded")

        e_bytes = data
        last = None
        finshed = bytearray()
        streak = 0

        char = complet_table.index("Char")
        repeat = complet_table.index("Repeat")

        def flush():
            if last is None:
                return

            if streak < 6:
                for _ in range(streak):
                    finshed.extend((char, last))
            else:
                finshed.extend((repeat, char, last))
                finshed.extend(streak.to_bytes(8, "big"))

        for x in e_bytes:
            if x == last:
                streak += 1
            else:
                flush()
                last = x
                streak = 1

        flush()

        return bytes(finshed)

    @staticmethod
    def decode(data: bytes):
        e_bytes = bytearray()
        index = 0

        char = complet_table.index("Char")
        repeat = complet_table.index("Repeat")

        while index < len(data):
            x = data[index]

            if x == char:
                if index + 2 > len(data):
                    raise CompressException("Incomplete Char instruction")

                if len(e_bytes) >= base_encoding.MAX_SIZE:
                    raise CompressException("Output size limit exceeded")

                e_bytes.append(data[index + 1])
                index += 2

            elif x == repeat:
                if index + 11 > len(data):
                    raise CompressException("Incomplete Repeat instruction")

                if data[index + 1] != char:
                    raise CompressException("Invalid Repeat instruction")

                value = data[index + 2]

                streak = int.from_bytes(
                    data[index + 3:index + 11],
                    "big"
                )

                if streak == 0:
                    raise CompressException("Invalid repetition count")

                if streak > base_encoding.MAX_SIZE - len(e_bytes):
                    raise CompressException("Output size limit exceeded")

                e_bytes.extend(bytes((value,)) * streak)

                index += 11

            else:
                raise CompressException(f"Invalid Data: {x}")

        return bytes(e_bytes)


class Chunk_encoding():

    WINDOW_SIZE = 100

    @staticmethod
    def find_pattern(data: bytes, index: int):
        last = data[max(0, index - Chunk_encoding.WINDOW_SIZE):index]

        max_length = min(len(last), len(data) - index)

        for length in range(max_length, 1, -1):
            pattern = data[index:index + length]
            position = last.rfind(pattern)

            if position != -1:
                return pattern, length, len(last) - position

        return None, 0, 0

    @staticmethod
    def encode(data: bytes):
        finshed = bytearray()

        for index in range(0, len(data), 65535):
            chunk = data[index:index + 65535]

            finshed.append(complet_table.index("Chunk"))
            finshed.extend(len(chunk).to_bytes(2, "big"))
            finshed.extend(chunk)

        return bytes(finshed)

    @staticmethod
    def decode(data: bytes):
        finshed = bytearray()
        index = 0

        while index < len(data):
            if index + 3 > len(data):
                raise CompressException("Incomplete Chunk")

            if data[index] != complet_table.index("Chunk"):
                raise CompressException("Invalid Chunk")

            size = int.from_bytes(data[index + 1:index + 3], "big")
            index += 3

            if index + size > len(data):
                raise CompressException("Incomplete Chunk data")

            if len(finshed) + size > 16 * 1024 * 1024:
                raise CompressException("Output size limit exceeded")

            finshed.extend(data[index:index + size])
            index += size

        return bytes(finshed)
