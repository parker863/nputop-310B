from __future__ import annotations

from datetime import datetime
import re

from .models import DeviceSnapshot, ParsedNpuSmi


TOP_ROW_RE = re.compile(
    r"\|\s*(?P<npu>\d+)\s+(?P<name>\S+)\s+\|\s*(?P<health>\S+)\s+\|\s*(?P<power>[\d.]+)\s+(?P<temp>\d+)\s+(?P<huge_used>\d+)\s*/\s*(?P<huge_total>\d+)"
)
BOTTOM_ROW_RE = re.compile(
    r"\|\s*(?P<chip>\d+)\s+(?P<device>\d+)\s+\|\s*(?P<bus>\S+)\s+\|\s*(?P<aicore>\d+)\s+(?P<mem_used>\d+)\s*/\s*(?P<mem_total>\d+)"
)


def parse_npu_smi_info(text: str) -> ParsedNpuSmi:
    lines = [line.rstrip() for line in text.splitlines()]
    devices: list[DeviceSnapshot] = []
    warnings: list[str] = []
    timestamp = _parse_timestamp(lines)

    for index, line in enumerate(lines):
        top_match = TOP_ROW_RE.search(line)
        if not top_match:
            continue
        if index + 1 >= len(lines):
            warnings.append("device row missing second line")
            continue

        bottom_match = BOTTOM_ROW_RE.search(lines[index + 1])
        if not bottom_match:
            warnings.append("device row missing parsed metrics")
            continue

        devices.append(
            DeviceSnapshot(
                npu_id=int(top_match["npu"]),
                chip_id=int(bottom_match["chip"]),
                name=top_match["name"],
                health=top_match["health"],
                power_w=float(top_match["power"]),
                temp_c=int(top_match["temp"]),
                aicore_percent=int(bottom_match["aicore"]),
                memory_used_mb=int(bottom_match["mem_used"]),
                memory_total_mb=int(bottom_match["mem_total"]),
                hugepages_used=int(top_match["huge_used"]),
                hugepages_total=int(top_match["huge_total"]),
            )
        )

    return ParsedNpuSmi(timestamp=timestamp, devices=devices, warnings=warnings)


def _parse_timestamp(lines: list[str]) -> datetime | None:
    merged = " ".join(line.strip() for line in lines[:2] if line.strip())
    match = re.search(r"([A-Z][a-z]{2} [A-Z][a-z]{2} \d+ \d+:\d+:\d+)\s+(\d{4})", merged)
    if not match:
        return None
    return datetime.strptime(
        f"{match.group(1)} {match.group(2)}",
        "%a %b %d %H:%M:%S %Y",
    )
