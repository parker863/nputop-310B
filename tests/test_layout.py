import unittest

from nputop.layout import compute_layout
from nputop.widgets import make_gauge, truncate_cell


class LayoutTests(unittest.TestCase):
    def test_layout_assigns_process_panel_below_device_table(self) -> None:
        layout = compute_layout(height=40, width=120)

        self.assertLess(layout["devices"].top, layout["processes"].top)
        self.assertGreater(layout["processes"].height, 3)

    def test_layout_marks_small_terminal_as_compact(self) -> None:
        layout = compute_layout(height=20, width=70)

        self.assertTrue(layout["meta"]["compact"])


class WidgetFormattingTests(unittest.TestCase):
    def test_make_gauge_renders_fixed_width_bar(self) -> None:
        gauge = make_gauge(label="AICore", percent=55, width=20)

        self.assertIn("55%", gauge)
        self.assertIn("[", gauge)
        self.assertIn("]", gauge)

    def test_truncate_cell_adds_ellipsis(self) -> None:
        self.assertEqual(truncate_cell("very-long-command", 10), "very-lo...")
