"""Shared Textual helpers: a base App that follows the system light/dark appearance."""
from __future__ import annotations

import subprocess
import sys

from textual.app import App
from textual.binding import Binding


def dark_mode() -> bool:
    """True if macOS is in dark mode (the AppleInterfaceStyle key only exists then)."""
    if sys.platform != "darwin":
        return False
    r = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True, text=True)
    return r.stdout.strip() == "Dark"


def theme_name() -> str:
    """ansi-light / ansi-dark by appearance: the terminal's own background, foreground and palette."""
    return "ansi-dark" if dark_mode() else "ansi-light"


class ToolApp(App):
    """Base class for the skill TUIs: terminal colors, light or dark like the system, no popups, j/k."""

    ENABLE_COMMAND_PALETTE = False
    BINDINGS = [  # vim-style movement for whatever has focus (lists, scroll panes)
        Binding("j", "vim('down')", show=False),
        Binding("k", "vim('up')", show=False),
    ]

    def action_vim(self, key: str) -> None:
        self.simulate_key(key)

    def notify(self, *args, **kwargs) -> None:
        """No toast notifications."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.theme = theme_name()
