"""Exercise the Tk callbacks without opening a window or testing visual rendering."""

import unittest
from importlib.util import find_spec
from unittest.mock import MagicMock, patch


@unittest.skipUnless(find_spec("tkinter"), "Tk not available")
class DesktopCallbacks(unittest.TestCase):
    def test_review_and_normalize_target_only(self):
        import desktop_app

        source, target = MagicMock(), MagicMock()
        source.get.return_value = "£2"
        target.get.return_value = "  يك  €۳ "
        with (
            patch.object(desktop_app, "tk") as tk,
            patch.object(desktop_app, "ttk") as ttk,
        ):
            tk.Text.side_effect = [source, target]
            desktop_app.main()
            check, clean, review = [
                call.kwargs["command"] for call in ttk.Button.call_args_list
            ]
            with patch.object(desktop_app, "review_file") as file_review:
                review()
                file_review.assert_called_once_with(tk.StringVar.return_value)
            check()
            message = tk.StringVar.return_value.set.call_args.args[0]
            self.assertIn("اختلاف اعداد", message)
            self.assertIn("Currency", message)
            clean()
            target.insert.assert_called_once_with("1.0", "یک €۳")
            source.delete.assert_not_called()
            target.get.return_value = "۲ پوند"
            check()
            self.assertIn(
                "No heuristic warnings", tk.StringVar.return_value.set.call_args.args[0]
            )
