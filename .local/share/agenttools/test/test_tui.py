import unittest
from unittest import mock

from textual.app import ComposeResult
from textual.widgets import DataTable, Input

import tui


class ThemeTest(unittest.TestCase):
    def test_follows_appearance(self):
        with mock.patch.object(tui, "dark_mode", return_value=False):
            self.assertEqual(tui.ToolApp().theme, "ansi-light")
        with mock.patch.object(tui, "dark_mode", return_value=True):
            self.assertEqual(tui.ToolApp().theme, "ansi-dark")


class VimKeysTest(unittest.IsolatedAsyncioTestCase):
    async def test_j_k_move_the_focused_list_but_type_into_inputs(self):
        class Demo(tui.ToolApp):
            def compose(self) -> ComposeResult:
                yield DataTable(cursor_type="row")
                yield Input()

            def on_mount(self) -> None:
                table = self.query_one(DataTable)
                table.add_column("n")
                for i in range(5):
                    table.add_row(str(i))
                table.focus()

        app = Demo()
        async with app.run_test() as pilot:
            table = app.query_one(DataTable)
            await pilot.press("j", "j", "k")
            self.assertEqual(table.cursor_row, 1)
            app.query_one(Input).focus()
            await pilot.press("j", "k")
            self.assertEqual(app.query_one(Input).value, "jk")
