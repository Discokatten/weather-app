from threading import Lock
from time import monotonic


class FixedWindowRateLimiter:
    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self._windows: dict[str, tuple[float, int]] = {}
        self._lock = Lock()
        self._checks = 0

    def allow(self, key: str, now: float | None = None) -> bool:
        current_time = monotonic() if now is None else now
        with self._lock:
            start, count = self._windows.get(key, (current_time, 0))
            if current_time - start >= self.window_seconds:
                start, count = current_time, 0

            if count >= self.limit:
                return False

            self._windows[key] = (start, count + 1)
            self._checks += 1
            if self._checks % 128 == 0:
                cutoff = current_time - self.window_seconds
                self._windows = {
                    stored_key: window
                    for stored_key, window in self._windows.items()
                    if window[0] > cutoff
                }
            return True
