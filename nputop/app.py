from __future__ import annotations

import curses
from dataclasses import dataclass
from datetime import datetime

from .layout import Rect, compute_layout
from .models import HostSnapshot, ParsedNpuSmi, ProcessPanelSnapshot
from .providers import HostMetricsProvider, NpuProcessProvider, NpuSmiProvider
from .widgets import draw_lines, draw_panel, make_gauge, safe_addstr, truncate_cell


MIN_HEIGHT = 16
MIN_WIDTH = 60


@dataclass(frozen=True)
class AppConfig:
    refresh: float = 1.0


def run_app(config: AppConfig) -> None:
    curses.wrapper(lambda stdscr: _main_loop(stdscr, config))


def _main_loop(stdscr, config: AppConfig) -> None:
    npu_provider = NpuSmiProvider()
    host_provider = HostMetricsProvider()
    process_provider = NpuProcessProvider()

    curses.curs_set(0)
    stdscr.nodelay(False)
    stdscr.timeout(max(100, int(config.refresh * 1000)))

    last_npu = ParsedNpuSmi(timestamp=None)
    last_host = HostSnapshot(0, 0, 0, 0)
    last_process = process_provider.collect()
    last_warning = ""

    while True:
        try:
            last_npu = npu_provider.collect()
            last_warning = ""
        except Exception as exc:
            last_warning = f"npu-smi unavailable: {exc}"

        try:
            last_host = host_provider.collect()
        except Exception as exc:
            last_warning = f"host metrics unavailable: {exc}"

        try:
            last_process = process_provider.collect()
        except Exception as exc:
            last_process = ProcessPanelSnapshot(note=f"process panel unavailable: {exc}")

        _draw_screen(stdscr, config, last_npu, last_host, last_process, last_warning)
        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break


def _draw_screen(
    stdscr,
    config: AppConfig,
    npu: ParsedNpuSmi,
    host: HostSnapshot,
    process_panel: ProcessPanelSnapshot,
    warning: str,
) -> None:
    stdscr.erase()
    height, width = stdscr.getmaxyx()
    if height < MIN_HEIGHT or width < MIN_WIDTH:
        safe_addstr(
            stdscr,
            0,
            0,
            f"Terminal too small: need at least {MIN_WIDTH}x{MIN_HEIGHT}, got {width}x{height}.",
            curses.A_BOLD,
        )
        safe_addstr(stdscr, 2, 0, "Resize the terminal and rerun nputop.", 0)
        stdscr.refresh()
        return

    layout = compute_layout(height, width)
    _draw_header(stdscr, layout["header"], config, npu, warning)
    _draw_summary(stdscr, layout["summary"], npu)
    _draw_gauges(stdscr, layout["gauges"], npu, host)
    _draw_devices(stdscr, layout["devices"], npu, bool(layout["meta"]["compact"]))
    _draw_process_panel(stdscr, layout["processes"], process_panel)
    stdscr.refresh()


def _draw_header(stdscr, rect: Rect, config: AppConfig, npu: ParsedNpuSmi, warning: str) -> None:
    primary_name = npu.devices[0].name if npu.devices else "Ascend310B"
    status = "WARN" if warning else "OK"
    timestamp = npu.timestamp or datetime.now()
    title = f"nputop  {primary_name}  refresh: {config.refresh:.1f}s  status: {status}"
    safe_addstr(stdscr, rect.top, rect.left, truncate_cell(title, rect.width), curses.A_BOLD)
    safe_addstr(
        stdscr,
        rect.top + 1,
        rect.left,
        truncate_cell(timestamp.strftime("%a %b %d %H:%M:%S %Y"), rect.width),
    )
    detail = warning or "Press q to quit."
    safe_addstr(stdscr, rect.top + 2, rect.left, truncate_cell(detail, rect.width))


def _draw_summary(stdscr, rect: Rect, npu: ParsedNpuSmi) -> None:
    draw_panel(stdscr, rect, "Device Summary")
    if not npu.devices:
        draw_lines(stdscr, rect, ["No NPU data yet.", *npu.warnings[: rect.height - 3]])
        return

    device = npu.devices[0]
    lines = [
        f"NPU/Chip: {device.npu_id}/{device.chip_id}",
        f"Name: {device.name}",
        f"Health: {device.health}",
        f"Power: {device.power_w:.1f} W   Temp: {device.temp_c} C",
        f"Memory: {device.memory_used_mb} / {device.memory_total_mb} MB",
        f"HugePages: {device.hugepages_used} / {device.hugepages_total}",
    ]
    draw_lines(stdscr, rect, lines)


def _draw_gauges(stdscr, rect: Rect, npu: ParsedNpuSmi, host: HostSnapshot) -> None:
    draw_panel(stdscr, rect, "Live Gauges")
    aicore = npu.devices[0].aicore_percent if npu.devices else 0
    lines = [
        make_gauge("AICore", aicore, max(10, rect.width - 4)),
        make_gauge("CPU", host.cpu_percent, max(10, rect.width - 4)),
        make_gauge("Memory", host.memory_percent, max(10, rect.width - 4)),
    ]
    if host.memory_total_mb:
        lines.append(f"Host RAM: {host.memory_used_mb} / {host.memory_total_mb} MB")
    draw_lines(stdscr, rect, lines)


def _draw_devices(stdscr, rect: Rect, npu: ParsedNpuSmi, compact: bool) -> None:
    draw_panel(stdscr, rect, "Devices")
    if rect.height < 4:
        return

    if compact:
        header = "ID  Name        AI%  Temp  Mem Used/Total  Health"
        rows = [
            f"{device.npu_id:<3} {truncate_cell(device.name, 10):<10} {device.aicore_percent:>3}%  {device.temp_c:>3}C  "
            f"{device.memory_used_mb}/{device.memory_total_mb:<11} {truncate_cell(device.health, 8)}"
            for device in npu.devices
        ]
    else:
        header = "ID  Chip  Name         AI%  Temp   Memory(MB)       Health"
        rows = [
            f"{device.npu_id:<3} {device.chip_id:<4} {truncate_cell(device.name, 12):<12} "
            f"{device.aicore_percent:>3}%  {device.temp_c:>3}C   "
            f"{device.memory_used_mb:>5}/{device.memory_total_mb:<5}       "
            f"{truncate_cell(device.health, 10)}"
            for device in npu.devices
        ]

    lines = [header]
    if rows:
        lines.extend(rows[: max(0, rect.height - 3)])
    else:
        lines.append("No device rows available.")
    draw_lines(stdscr, rect, lines)


def _draw_process_panel(stdscr, rect: Rect, process_panel: ProcessPanelSnapshot) -> None:
    draw_panel(stdscr, rect, "NPU Processes")
    lines = [
        process_panel.note,
        "reserved columns: PID | USER | CPU% | MEM% | CMD | NPU_MEM | AICore%",
    ]
    draw_lines(stdscr, rect, lines)
