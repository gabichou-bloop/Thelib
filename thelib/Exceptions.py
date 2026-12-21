import shutil
from datetime import datetime
import uuid as id
import json
import os
__version__ = "1.0.6"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


"""
Manages exceptions in the core modules.

Provides optional interactive user feedback,
exception documentation and exception history.
"""

documented = {
    "ManageableException": "Base manageable exception.",
    "TheLibExpection": "Main library exception.",
    "TempError": "An error occurred while processing temporary files.",
    "CompressException": "Invalid data was used"
}
Banner = f"""\033[33m
{"=" * shutil.get_terminal_size().columns}
███████╗██╗  ██╗ ██████╗███████╗██████╗ ████████╗██╗ ██████╗ ███╗   ██╗    ███╗   ███╗ █████╗ ███╗   ██╗ █████╗  ██████╗ ███████╗██████╗  v{__version__}
██╔════╝╚██╗██╔╝██╔════╝██╔════╝██╔══██╗╚══██╔══╝██║██╔═══██╗████╗  ██║    ████╗ ████║██╔══██╗████╗  ██║██╔══██╗██╔════╝ ██╔════╝██╔══██╗
█████╗   ╚███╔╝ ██║     █████╗  ██████╔╝   ██║   ██║██║   ██║██╔██╗ ██║    ██╔████╔██║███████║██╔██╗ ██║███████║██║  ███╗█████╗  ██████╔╝
██╔══╝   ██╔██╗ ██║     ██╔══╝  ██╔═══╝    ██║   ██║██║   ██║██║╚██╗██║    ██║╚██╔╝██║██╔══██║██║╚██╗██║██╔══██║██║   ██║██╔══╝  ██╔══██╗
███████╗██╔╝ ██╗╚██████╗███████╗██║        ██║   ██║╚██████╔╝██║ ╚████║    ██║ ╚═╝ ██║██║  ██║██║ ╚████║██║  ██║╚██████╔╝███████╗██║  ██║
╚══════╝╚═╝  ╚═╝ ╚═════╝╚══════╝╚═╝        ╚═╝   ╚═╝ ╚═════╝ ╚═╝  ╚═══╝    ╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝
{"=" * shutil.get_terminal_size().columns}
"""
ASK = True
Exceptions = {}


class ManageableException(Exception):
    """
    Base exception with optional interactive feedback
    and automatic exception logging.
    """

    LINGE = "\n"
    LINGE_ESPACE = LINGE + "=" * shutil.get_terminal_size().columns + LINGE

    def __init__(self, *args, a=None, r=True, d=False):
        self.timestamp = datetime.now().astimezone()
        self.id = id.uuid4()
        if a is None:
            a = ASK

        ar = " ".join(map(str, args))
        ce = self.__class__.__name__

        self.original_args = args

        e = (
            self.LINGE_ESPACE
            + "A manageable exception has occurred.\n"
            + "Configure interactive feedback using:\n"
            + 'thelib.<module>.Exceptions.ASK = True/False\n'
            + "or thelib.ASK(boolean)\n"
            + f"\nException: {ce}\n"
            + f"Description: '{ar}'\n"
            + "Timestamp: " + self.timestamp.isoformat(timespec="seconds")
            + "\nuuid: " + self.id.__str__()
            + self.LINGE_ESPACE
        )

        super().__init__(e)

        if r:
            Exceptions[self.id.__str__()] = self

        if a:
            clear()
            print(Banner)
            print("uuid:", self.id.__str__())
            print("MANAGEABLE EXCEPTION")
            print("Type:", ce)
            print("Arguments:", ar)
            print("Timestamp:", self.timestamp.isoformat(timespec="seconds"))
            if ce in documented:
                print("\nDocumentation:")
                print(documented[ce])

            else:
                print("\nThis exception is not documented.")

            print("\nDocstring:")
            print(self.__doc__ or "No docstring available.")

            print(self.LINGE_ESPACE)

            input("Press Enter to continue: ")
            print("\033[0m")
        if d:
            self.DESTROY()
            del self

    def delete(self):
        try:
            Exceptions.pop(str(self.id), None)
        except AttributeError:
            pass

    def is_destroyed(self):
        return "id" not in self.__dict__

    def DESTROY(self):
        self.__dict__.clear()

        self.args = ()
        self.__traceback__ = None
        self.__cause__ = None
        self.__context__ = None
        self.__suppress_context__ = False
        for name, value in list(globals().items()):
            if value is self:
                del globals()[name]

    def __getattr__(self, name):
        return None

    def __getitem__(self, key):
        return None

    def __getstate__(self):
        return None


def get_exception(uuid: str):
    return Exceptions.get(str(uuid))


def delete_exception(uuid: str):
    return Exceptions.pop(str(uuid), None)


def clear_exceptions():
    Exceptions.clear()


def count_exceptions():
    return len(Exceptions)


def last_exception():
    if not Exceptions:
        return None

    return Exceptions[next(reversed(Exceptions))]


def export_logs(path="exceptions.json"):
    data = {}

    for uuid, e in Exceptions.items():
        if e.is_destroyed():
            continue
        data[uuid] = {
            "type": e.__class__.__name__,
            "timestamp": e.timestamp.isoformat(),
            "arguments": list(map(str, e.original_args)),
            "description": " ".join(map(str, e.original_args)),
            "documentation": documented.get(
                e.__class__.__name__
            ),
            "docstring": e.__doc__
        }

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def DESTROY_ALL():
    count = 0

    for value in Exceptions.values():
        value.DESTROY()
        count += 1

    return count


if __name__ == "__main__":

    try:
        raise ManageableException("Test", "Super", 404)

    except ManageableException:
        pass

    for uuid, e in Exceptions.items():
        print("uuid: ", uuid, " Exception: ", e)
    DESTROY_ALL()
    for uuid, e in Exceptions.items():
        print("uuid: ", uuid, " Exception: ", e)
    e = ManageableException("Test", a=False, d=True)

    print(type(e))
    print(e.__dict__)
    print(e.args)
