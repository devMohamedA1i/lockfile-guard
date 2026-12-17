"""CLI for sys-lockfile-guard."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path

from . import __version__
from .core import FileLock, read_lock


def build_parser():
    p = argparse.ArgumentParser(prog="sys-lockfile-guard", description="File lock demo.")
    p.add_argument("--lock", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    lock_path = args.lock or str(Path(tempfile.gettempdir()) / "sys-lockfile-demo.lock")
    with FileLock(lock_path):
        held = read_lock(lock_path)
        result = {"held": held is not None, "pid": held.get("pid") if held else None}
    result["released"] = read_lock(lock_path) is None
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
