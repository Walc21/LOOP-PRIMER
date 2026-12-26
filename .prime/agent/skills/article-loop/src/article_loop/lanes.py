"""Overlap the network waits of independent calls; keep all local work exclusive (ADR-135).

Each lane is a thread, but only one lane at a time runs local code: journals, ledger,
receipts and prompts are read and written exactly as in a serial run. A lane gives up
its turn only while it waits for a model slot or for the HTTP answer.

* Lanes start in the given order, each one when the previous reaches the network or ends.
* An answer is persisted and reconciled by its own lane as soon as it arrives.
* ``settle`` holds the lane until no call is in flight and every earlier lane has ended,
  so results are delivered in the serial order.
* The first failure stops lanes that have not sent their call and later deliveries.
  Calls already sent finish and keep their receipts.
"""
from __future__ import annotations

from contextlib import contextmanager
import threading
from typing import Any, Callable, Sequence


class LaneCancelled(BaseException):
    """Another lane failed. Not an ``Exception``, so no handler mistakes it for an answer."""


class Lanes:
    def __init__(self, width: int):
        if type(width) is not int or width < 1:
            raise ValueError("lane width must be a positive integer")
        self.width = width
        self._turn = threading.Condition()
        self._local = threading.local()
        self._reset(0)

    def _reset(self, count: int) -> None:
        self._busy = False
        self._started = 0
        self._ended = [False] * count
        self._settling = [False] * count
        self._failures: list[tuple[int, BaseException]] = []

    @property
    def _index(self) -> int | None:
        return getattr(self._local, "index", None)

    def _take(self, ready: Callable[[], bool] = lambda: True) -> None:
        with self._turn:
            self._turn.wait_for(lambda: not self._busy and ready())
            self._busy = True

    def _give(self) -> None:
        with self._turn:
            self._busy = False
            self._turn.notify_all()

    def check(self) -> None:
        """Stop a lane that has nothing in flight after another lane failed."""
        if self._index is not None and self._failures:
            raise LaneCancelled

    @contextmanager
    def waiting(self):
        """Wait for a model slot without holding the turn; nothing was sent yet."""
        if self._index is None or self._settling[self._index]:
            yield
            return
        self._give()
        try:
            yield
        finally:
            self._take()
        self.check()

    @contextmanager
    def sending(self):
        """Wait for an answer without holding the turn; the lane always gets it back."""
        if self._index is None or self._settling[self._index]:
            yield
            return
        self._give()
        try:
            yield
        finally:
            self._take()

    def settle(self) -> None:
        """Continue only when every call has settled and the earlier lanes have ended."""
        index = self._index
        if index is None or self._settling[index]:
            return
        with self._turn:
            self._settling[index] = True
            self._busy = False
            self._turn.notify_all()
        self._take(lambda: all(ended or settling for ended, settling in zip(self._ended, self._settling))
                   and all(self._ended[:index]))
        if any(failed < index for failed, _ in self._failures):
            raise LaneCancelled

    def run(self, tasks: Sequence[Callable[[], Any]]) -> list[Any]:
        """Run the tasks, at most ``width`` at once, and return results in task order."""
        if self._index is not None:
            raise RuntimeError("lanes cannot be nested")
        results: list[Any] = []
        for first in range(0, len(tasks), self.width):
            results.extend(self._batch(tasks[first:first + self.width]))
        return results

    def _batch(self, tasks: Sequence[Callable[[], Any]]) -> list[Any]:
        if len(tasks) == 1:
            return [tasks[0]()]
        self._reset(len(tasks))
        results: list[Any] = [None] * len(tasks)

        def lane(index: int) -> None:
            self._local.index = index
            self._take(lambda: self._started == index)
            self._started += 1
            try:
                self.check()
                results[index] = tasks[index]()
            except LaneCancelled:
                pass
            except BaseException as error:
                self._failures.append((index, error))
            finally:
                self._ended[index] = True
                self._give()

        threads = [threading.Thread(target=lane, args=(index,), name=f"lane-{index}")
                   for index in range(len(tasks))]
        for thread in threads:
            thread.start()
        for thread in threads:
            while thread.is_alive():
                thread.join(0.2)  # Bounded, so the main thread still runs the SIGINT handler.
        if self._failures:
            raise self._failures[0][1]
        return results
