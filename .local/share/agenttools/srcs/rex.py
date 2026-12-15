"""Rex helpers: open tabs for the tools, close the tool's own tab, type into an agent's pane."""
from __future__ import annotations

import json
import os
import subprocess

from proc import run


def session_args() -> list[str] | None:
    """Rex args for the target session: the caller's (REX_BLOCK) or the only session, else None."""
    if os.environ.get("REX_BLOCK"):
        return []
    try:
        sessions = [s["session_id"] for s in json.loads(run("rex", "ls", "--json"))]
    except Exception:
        return None
    return ["-s", sessions[0]] if len(sessions) == 1 else None


def open_tab(title: str, cwd: str, command: list[str], focus: bool = True,
             right: list[str] | None = None, ratio: int = 45, keep_open: bool = False) -> str:
    """Open a tab running command, optionally with a second command split off to the right.

    Returns the window id. keep_open keeps the left pane visible after its command exits.
    RuntimeError if there's no Rex session.
    """
    session = session_args()
    if session is None:
        raise RuntimeError("no Rex session found")
    focus_flag = f"--focus={'true' if focus else 'false'}"
    created = json.loads(run("rex", "window", "new", *session, title, "-c", cwd, focus_flag,
                             *(["--keep-open"] if keep_open else []), "--json", "--", *command))
    if right:
        run("rex", "split", *session, "-b", created["block_ids"][0], "--split=right", "--ratio", str(ratio),
            "-c", cwd, focus_flag, "--json", "--", *right)
    return created["window_id"]


def close_own_tab() -> None:
    """Close the tab this process runs in (no-op outside Rex)."""
    block = os.environ.get("REX_BLOCK")
    info = run("rex", "block", "inspect", block, "--json", check=False) if block else ""
    if info:
        subprocess.run(["rex", "window", "close", json.loads(info)["block"]["window_id"]], capture_output=True)


def type_into(block: str, text: str) -> str:
    """Type text plus Enter into another pane (used for requests to an agent). Returns a status line."""
    try:
        run("rex", "send", "-b", block, text)
        run("rex", "send-key", "-b", block, "enter")
        return f"sent: {text}"
    except RuntimeError as e:
        return f"could not reach the pane: {e}"
