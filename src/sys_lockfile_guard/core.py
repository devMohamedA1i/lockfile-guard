"""Cross-platform advisory file lock with stale-PID detection."""

from __future__ import annotations

import contextlib
import json
import os
import time
from pathlib import Path


class LockHeldError(RuntimeError):
    pass


def _pid_alive(pid):
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def read_lock(path):
    target = Path(path)
    if not target.exists():
        return None
    try:
        return json.loads(target.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"corrupt": True}


class FileLock:
    def __init__(self, path, timeout=0.0, poll_interval=0.05, stale_after=None, clock=time.time):
        self.path = Path(path)
        self.timeout = float(timeout)
        self.poll_interval = float(poll_interval)
        self.stale_after = stale_after
        self._clock = clock
        self._acquired = False

    def _is_stale(self, info):
        if not isinstance(info, dict) or info.get("corrupt"):
            return True
        pid = info.get("pid")
        if isinstance(pid, int) and not _pid_alive(pid):
            return True
        if self.stale_after is not None:
            created = info.get("created_at")
            if isinstance(created, (int, float)) and self._clock() - created > self.stale_after:
                return True
        return False

    def acquire(self):
        deadline = self._clock() + self.timeout
        self.path.parent.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                info = read_lock(self.path)
                if self._is_stale(info):
                    with contextlib.suppress(FileNotFoundError):
                        self.path.unlink()
                    continue
                if self._clock() >= deadline:
                    raise LockHeldError(f"lock held: {self.path} ({info})") from None
                time.sleep(self.poll_interval)
                continue
            payload = json.dumps(
                {
                    "pid": os.getpid(),
                    "created_at": self._clock(),
                    "path": str(self.path),
                }
            )
            os.write(fd, payload.encode("utf-8"))
            os.close(fd)
            self._acquired = True
            return self

    def release(self):
        if not self._acquired:
            return False
        info = read_lock(self.path)
        if isinstance(info, dict) and info.get("pid") == os.getpid():
            with contextlib.suppress(FileNotFoundError):
                self.path.unlink()
        self._acquired = False
        return True

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
        return False

    @property
    def acquired(self):
        return self._acquired
