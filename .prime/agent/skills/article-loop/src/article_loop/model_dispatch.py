"""Bound local runner dispatches of the same model across processes."""

from contextlib import ExitStack, contextmanager
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import stat
import time


def _open_lock(path: Path):
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    stream = os.fdopen(descriptor, "r+b")
    info = os.fstat(stream.fileno())
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.getuid():
        stream.close()
        raise ValueError("model dispatch lock is unsafe")
    return stream


@contextmanager
def wait_for_model(directory: Path, model: str, guard, *, on_wait=None, slots: int = 1):
    """Use a kernel lock so a terminated waiter cannot strand another process.

    ``slots`` is how many calls to this model may overlap (ADR-135). The first slot is
    the only one a serial runner uses, so both kinds of runner share the same queue.
    """
    if type(slots) is not int or slots < 1:
        raise ValueError("model dispatch slots must be a positive integer")
    guard()
    directory.mkdir(mode=0o700, exist_ok=True)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError("model dispatch directory is unsafe")
    model_name = model.casefold().removeprefix("chatgpt/")
    name = sha256(model_name.encode("utf-8")).hexdigest()
    with ExitStack() as stack:
        streams = [stack.enter_context(_open_lock(directory / f"{name}{suffix}.lock"))
                   for suffix in ("", *(f".{slot}" for slot in range(1, slots)))]
        waiting = False
        while True:
            guard()
            if any(_acquired(stream) for stream in streams):
                break
            if not waiting and on_wait is not None:
                on_wait()
            waiting = True
            time.sleep(0.1)
        guard()
        yield


def _acquired(stream) -> bool:
    try:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return False
    return True
