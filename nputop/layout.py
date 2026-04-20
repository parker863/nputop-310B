from dataclasses import dataclass


@dataclass(frozen=True)
class Rect:
    top: int
    left: int
    height: int
    width: int


def compute_layout(height: int, width: int) -> dict[str, object]:
    compact = height < 24 or width < 90
    header = Rect(0, 0, 3, width)
    body_top = header.top + header.height
    top_panel_height = 7
    summary_width = max(30, width // 2)
    summary = Rect(body_top, 0, top_panel_height, summary_width)
    gauges = Rect(body_top, summary_width, top_panel_height, width - summary_width)

    remaining = max(0, height - (body_top + top_panel_height))
    process_height = max(4, remaining // 3)
    device_height = max(6, remaining - process_height)
    devices = Rect(body_top + top_panel_height, 0, device_height, width)
    processes = Rect(devices.top + devices.height, 0, max(0, height - (devices.top + devices.height)), width)

    return {
        "header": header,
        "summary": summary,
        "gauges": gauges,
        "devices": devices,
        "processes": processes,
        "meta": {"compact": compact},
    }
