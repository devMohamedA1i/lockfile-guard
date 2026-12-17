# sys-lockfile-guard

Cross-platform advisory file lock using exclusive-create semantics, with stale-PID/time-based reclamation and a context-manager API. Built with Python for systems utilities, schedulers, and process management, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Concurrent runs corrupt shared state when they race. This lock file records pid/creation time, rejects contenders (or waits with timeout), and reclaims locks from dead holders.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo lock cycle:

```bash
sys-lockfile-guard --json
```

3. Python API:

```bash
python3 -c "from sys_lockfile_guard import FileLock; l=FileLock('app.lock'); l.acquire(); l.release(); print('ok')"
```

## Architecture

Acquisition uses `O_CREAT|O_EXCL|O_WRONLY` so exactly one contender wins. Contenders read the holder JSON: dead pid or expired age ⇒ stale (unlink and retry); otherwise poll until the timeout raises `LockHeldError`.

## Usage

```python
from sys_lockfile_guard import FileLock

with FileLock("app.lock", timeout=5):
    run_once()
```

CLI flags: `--lock PATH` and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
