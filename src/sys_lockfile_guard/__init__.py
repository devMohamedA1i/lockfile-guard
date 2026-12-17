"""Advisory file lock with stale detection."""

from .core import FileLock, LockHeldError, read_lock

__version__ = "0.1.0"
__all__ = ["FileLock", "LockHeldError", "read_lock"]
