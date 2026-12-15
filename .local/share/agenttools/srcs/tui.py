"""Shared Textual helpers: a base App that follows the system light/dark appearance."""
from __future__ import annotations

import os
import subprocess
import sys

from textual.app import App


def dark_mode() -> bool:
    """True if macOS is in dark mode (the AppleInterfaceStyle key only exists then)."""
    if sys.platform != "darwin":
        return False
    r = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True, text=True)
    return r.stdout.strip() == "Dark"


def theme_name() -> str:
    """AGENTTOOLS_THEME if set (any Textual theme), else textual-light / textual-dark by appearance."""
    return os.environ.get("AGENTTOOLS_THEME") or ("textual-dark" if dark_mode() else "textual-light")


class ToolApp(App):
    """Base class for the skill TUIs: light or dark like the system."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.theme = theme_name()
