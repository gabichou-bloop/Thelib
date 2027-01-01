"""
Core module of thelib.

This module provides the library's core functionality
and essential functions.
"""

import os
import pathlib
import subprocess
import shutil

import thelib.Exceptions as Exceptions


class TheLibExpection(Exceptions.ManageableException):
    """Basic CORE error."""
    pass


class TempError(Exceptions.ManageableException):
    """Temporary file or directory error."""
    pass


class Tempfile:

    def __init__(self, path, mode):
        self.path = pathlib.Path(path)
        self.mode = mode
        self.file = None

        try:
            self.path.touch(exist_ok=True)

        except OSError as e:
            raise TempError(
                "Unable to create temporary file:",
                self.path,
                e
            ) from e

    def __enter__(self):
        try:
            self.file = open(self.path, self.mode)
            return self.file

        except (OSError, ValueError) as e:
            raise TempError(
                "Unable to open temporary file:",
                self.path,
                e
            ) from e

    def __exit__(self, exc_type, exc, tb):
        if self.file is not None:
            self.file.close()

        return False

    def delete(self):
        try:
            if self.file is not None:
                self.file.close()

            self.path.unlink()

        except OSError as e:
            raise TempError(
                "Unable to delete temporary file:",
                self.path,
                e
            ) from e


class TempDir:

    def __init__(
        self,
        path,
        hidden=False,
        exist_ok=False
    ):
        self.path = pathlib.Path(path)

        try:
            os.makedirs(
                self.path,
                exist_ok=exist_ok
            )

            if hidden:
                if os.name == "nt":
                    subprocess.run(
                        ["attrib", "+h", str(self.path)],
                        check=True
                    )
                else:
                    raise TempError(
                        "Hidden attribute is not supported "
                        "on this operating system."
                    )

        except (OSError, subprocess.SubprocessError) as e:
            raise TempError(
                "Unable to create temporary directory:",
                self.path,
                e
            ) from e

    def __call__(self, path, mode="r+"):
        root = self.path.resolve()
        target = (root / path).resolve()

        if not target.is_relative_to(root):
            raise TempError(
                "File path is outside the temporary directory:",
                target
            )

        return Tempfile(target, mode)

    def delete(self):
        try:
            shutil.rmtree(self.path)

        except OSError as e:
            raise TempError(
                "Unable to delete temporary directory:",
                self.path,
                e
            ) from e


class Colors:
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"

    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    RESET = "\033[0m"
