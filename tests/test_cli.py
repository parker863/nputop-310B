import unittest
from unittest.mock import patch

from nputop.cli import build_parser, main


class CliTests(unittest.TestCase):
    def test_parser_accepts_refresh_interval(self) -> None:
        args = build_parser().parse_args(["--refresh", "2.0"])

        self.assertEqual(args.refresh, 2.0)

    @patch("nputop.cli.run_app")
    def test_main_invokes_run_app(self, run_app) -> None:
        exit_code = main(["--refresh", "1.5"])

        self.assertEqual(exit_code, 0)
        run_app.assert_called_once()

    @patch("nputop.app.curses.wrapper", side_effect=RuntimeError("no terminal"))
    def test_main_returns_non_zero_when_app_fails(self, _wrapper) -> None:
        self.assertNotEqual(main([]), 0)
