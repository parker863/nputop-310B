from __future__ import annotations

import curses

from .layout import Rect


def make_gauge(label: str, percent: int, width: int) -> str:
    bounded = max(0, min(percent, 100))
    inner = max(4, width - len(label) - 8)
    filled = round(inner * bounded / 100)
    bar = "█" * filled + "░" * (inner - filled)
    return f"{label:<7} [{bar}] {bounded:>3}%"


def truncate_cell(value: str, width: int) -> str:
    if len(value) <= width:
        return value
    if width <= 3:
        return value[:width]
    return value[: width - 3] + "..."


def safe_addstr(stdscr, y: int, x: int, text: str, attr: int = 0) -> None:
    max_y, max_x = stdscr.getmaxyx()
    if y < 0 or x < 0 or y >= max_y or x >= max_x:
        return
    width = max_x - x
    if width <= 0:
        return
    try:
        stdscr.addnstr(y, x, text, width, attr)
    except curses.error:
        pass


def draw_panel(stdscr, rect: Rect, title: str) -> None:
    if rect.height < 3 or rect.width < 4:
        return

    top = rect.top
    left = rect.left
    bottom = rect.top + rect.height - 1
    right = rect.left + rect.width - 1

    try:
        stdscr.addch(top, left, curses.ACS_ULCORNER)
        stdscr.addch(top, right, curses.ACS_URCORNER)
        stdscr.addch(bottom, left, curses.ACS_LLCORNER)
        stdscr.addch(bottom, right, curses.ACS_LRCORNER)
        for x in range(left + 1, right):
            stdscr.addch(top, x, curses.ACS_HLINE)
            stdscr.addch(bottom, x, curses.ACS_HLINE)
        for y in range(top + 1, bottom):
            stdscr.addch(y, left, curses.ACS_VLINE)
            stdscr.addch(y, right, curses.ACS_VLINE)
    except curses.error:
        return

    label = f" {truncate_cell(title, max(0, rect.width - 4))} "
    safe_addstr(stdscr, top, left + 2, label, curses.A_BOLD)


def draw_lines(stdscr, rect: Rect, lines: list[str], attr: int = 0) -> None:
    inner_width = max(0, rect.width - 2)
    max_lines = max(0, rect.height - 2)
    for index, line in enumerate(lines[:max_lines]):
        safe_addstr(stdscr, rect.top + 1 + index, rect.left + 1, truncate_cell(line, inner_width), attr)
