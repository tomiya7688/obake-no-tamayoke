"""Thread-safe in-process bridge. Only the game loop may call drain/publish."""

from concurrent.futures import Future
from dataclasses import dataclass
from queue import Empty, Queue
from threading import Lock

from game_actions import Control, ControlRequest


@dataclass(frozen=True)
class ControlSnapshot:
    generation: int
    controls: tuple[Control, ...]

    def request(
        self, control_id: str, value: str | None = None
    ) -> ControlRequest | None:
        for control in self.controls:
            if control.id == control_id and control.actionable:
                if control.selectable == (value is not None):
                    return ControlRequest(self.generation, control_id, value)
        return None


class ControlBridge:
    def __init__(self) -> None:
        self._lock = Lock()
        self._pending: Queue[tuple[ControlRequest, Future[bool]]] = Queue(maxsize=64)
        self._snapshot: ControlSnapshot | None = None
        self._closed = False

    def publish(self, snapshot: ControlSnapshot) -> None:
        with self._lock:
            if not self._closed:
                self._snapshot = snapshot

    def snapshot(self) -> ControlSnapshot | None:
        with self._lock:
            return self._snapshot

    def submit(self, request: ControlRequest) -> Future[bool]:
        future: Future[bool] = Future()
        with self._lock:
            if self._closed or self._pending.full():
                future.set_result(False)
            else:
                self._pending.put_nowait((request, future))
        return future

    def drain(self, apply) -> None:
        """Apply a bounded batch on the game loop thread."""
        for _ in range(64):
            try:
                request, future = self._pending.get_nowait()
            except Empty:
                break
            if future.set_running_or_notify_cancel():
                try:
                    result = apply(request)
                except Exception as exc:
                    future.set_exception(exc)
                else:
                    future.set_result(result)

    def close(self) -> None:
        """Close on the game loop thread and reject pending requests."""
        with self._lock:
            self._closed = True
            self._snapshot = None
        while True:
            try:
                _, future = self._pending.get_nowait()
            except Empty:
                break
            if future.set_running_or_notify_cancel():
                future.set_result(False)
