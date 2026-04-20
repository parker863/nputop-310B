from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True)
class DeviceSnapshot:
    npu_id: int
    chip_id: int
    name: str
    health: str
    power_w: float
    temp_c: int
    aicore_percent: int
    memory_used_mb: int
    memory_total_mb: int
    hugepages_used: int
    hugepages_total: int


@dataclass(frozen=True)
class ParsedNpuSmi:
    timestamp: datetime | None
    devices: list[DeviceSnapshot] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class HostSnapshot:
    cpu_percent: int
    memory_percent: int
    memory_used_mb: int
    memory_total_mb: int


@dataclass(frozen=True)
class ProcessPanelSnapshot:
    processes: list[object] = field(default_factory=list)
    note: str = "NPU process provider not implemented yet"
