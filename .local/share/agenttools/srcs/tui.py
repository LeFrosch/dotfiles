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
    """AGENTTOOLS_THEME if set (any Textual theme), else ansi-light / ansi-dark by appearance.

    The ansi themes keep the terminal's own background and foreground and take all other colors
    from the terminal's palette, so the apps look like the rest of the terminal.
    """
    return os.environ.get("AGENTTOOLS_THEME") or ("ansi-dark" if dark_mode() else "ansi-light")


class ToolApp(App):
    """Base class for the skill TUIs: terminal colors, light or dark like the system, no popups."""

    ENABLE_COMMAND_PALETTE = False

    def notify(self, *args, **kwargs) -> None:
        """No toast notifications."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.theme = theme_name()
