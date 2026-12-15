"""Small subprocess helpers."""
from __future__ import annotations

import subprocess


def run(*args: str, cwd=None, check: bool = True) -> str:
    """Run a command and return its stripped stdout. Raise RuntimeError on failure if check."""
    r = subprocess.run(args, capture_output=True, text=True, cwd=cwd)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def ok(*args: str, cwd=None) -> bool:
    """Run a command quietly and return whether it succeeded."""
    return subprocess.run(args, capture_output=True, cwd=cwd).returncode == 0
