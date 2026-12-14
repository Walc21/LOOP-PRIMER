"""Serialize local runner dispatches of the same model across processes."""

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import stat
import time


@contextmanager
def wait_for_model(directory: Path, model: str, guard, *, on_wait=None):
    """Use a kernel lock so a terminated waiter cannot strand another process."""
    guard()
    directory.mkdir(mode=0o700, exist_ok=True)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("model dispatch directory is unsafe")
    model_name = model.casefold().removeprefix("chatgpt/")
    path = directory / (sha256(model_name.encode("utf-8")).hexdigest() + ".lock")
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(descriptor, "r+b") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid():
            raise ValueError("model dispatch lock is unsafe")
        waiting = False
        while True:
            guard()
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if not waiting and on_wait is not None:
                    on_wait()
                waiting = True
                time.sleep(0.1)
        guard()
        yield
