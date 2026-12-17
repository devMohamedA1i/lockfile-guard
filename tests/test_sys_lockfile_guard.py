import json

from sys_lockfile_guard import FileLock, LockHeldError, read_lock
from sys_lockfile_guard.cli import main


def test_mutual_exclusion(tmp_path):
    lock_path = tmp_path / "app.lock"
    first = FileLock(lock_path)
    first.acquire()
    try:
        second = FileLock(lock_path, timeout=0.1)
        import pytest

        with pytest.raises(LockHeldError):
            second.acquire()
    finally:
        first.release()
    assert read_lock(lock_path) is None


def test_stale_dead_pid_reclaimed(tmp_path):
    lock_path = tmp_path / "stale.lock"
    lock_path.write_text(json.dumps({"pid": 999999, "created_at": 0}))
    lock = FileLock(lock_path, timeout=1.0)
    with lock:
        assert read_lock(lock_path)["pid"] > 0


def test_cli(tmp_path, capsys):
    lock = str(tmp_path / "cli.lock")
    assert main(["--lock", lock, "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["held"] is True and payload["released"] is True
