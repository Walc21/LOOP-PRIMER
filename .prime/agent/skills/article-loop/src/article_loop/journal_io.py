"""Read local journals without following links or opening special files for data."""
from contextlib import ExitStack
import errno
import os
from pathlib import Path
import stat
from typing import Iterator


def journal_lines(root: Path, *parts: str, unsafe: type[Exception], missing_ok: bool = True) -> Iterator[bytes]:
    """Stream a regular journal under root, or yield nothing if it is absent."""
    if not parts or any(Path(part).name != part or part in {"", ".", ".."} for part in parts):
        raise unsafe("unsafe journal path component")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        directory = os.open(root, directory_flags)
        stack.callback(os.close, directory)
        try:
            for part in parts[:-1]:
                directory = os.open(part, directory_flags, dir_fd=directory)
                stack.callback(os.close, directory)
            entry = os.stat(parts[-1], dir_fd=directory, follow_symlinks=False)
            if not stat.S_ISREG(entry.st_mode):
                raise unsafe("journal must be a regular file")
            descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                 dir_fd=directory)
        except FileNotFoundError:
            if missing_ok:
                return
            raise
        except OSError as error:
            if error.errno in {errno.ELOOP, errno.ENOTDIR}:
                raise unsafe("unsafe journal path") from error
            raise
        with os.fdopen(descriptor, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise unsafe("journal must be a regular file")
            yield from stream
