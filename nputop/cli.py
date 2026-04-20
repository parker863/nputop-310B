from __future__ import annotations

import argparse

from .app import AppConfig, run_app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="nvitop-like TUI for Ascend NPUs")
    parser.add_argument(
        "--refresh",
        type=float,
        default=1.0,
        help="Refresh interval in seconds",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        run_app(AppConfig(refresh=args.refresh))
    except Exception:
        return 1
    return 0
