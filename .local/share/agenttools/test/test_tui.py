import os
import unittest
from unittest import mock

import tui


class TuiTest(unittest.TestCase):
    def test_env_overrides_theme(self):
        with mock.patch.dict(os.environ, {"AGENTTOOLS_THEME": "solarized-light"}):
            self.assertEqual(tui.theme_name(), "solarized-light")
            self.assertEqual(tui.ToolApp().theme, "solarized-light")

    def test_follows_appearance(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("AGENTTOOLS_THEME", None)
            with mock.patch.object(tui, "dark_mode", return_value=False):
                self.assertEqual(tui.ToolApp().theme, "textual-light")
            with mock.patch.object(tui, "dark_mode", return_value=True):
                self.assertEqual(tui.ToolApp().theme, "textual-dark")
