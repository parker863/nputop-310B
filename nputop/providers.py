from __future__ import annotations

import subprocess

import psutil

from .models import HostSnapshot, ParsedNpuSmi, ProcessPanelSnapshot
from .parsers import parse_npu_smi_info


class NpuSmiProvider:
    def __init__(self, command_runner=None) -> None:
        self._command_runner = command_runner or self._run_command

    def collect(self) -> ParsedNpuSmi:
        return parse_npu_smi_info(self._command_runner())

    @staticmethod
    def _run_command() -> str:
        completed = subprocess.run(
            ["npu-smi", "info"],
            check=True,
            capture_output=True,
            text=True,
        )
        return completed.stdout


class HostMetricsProvider:
    def collect(self) -> HostSnapshot:
        memory = psutil.virtual_memory()
        return HostSnapshot(
            cpu_percent=round(psutil.cpu_percent(interval=None)),
            memory_percent=round(memory.percent),
            memory_used_mb=round(memory.used / (1024 * 1024)),
            memory_total_mb=round(memory.total / (1024 * 1024)),
        )


class NpuProcessProvider:
    def collect(self) -> ProcessPanelSnapshot:
        return ProcessPanelSnapshot()
