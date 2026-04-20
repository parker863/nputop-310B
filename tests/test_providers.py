from pathlib import Path
import unittest
from unittest.mock import patch

from nputop.providers import HostMetricsProvider, NpuProcessProvider, NpuSmiProvider


FIXTURE = Path(__file__).with_name("fixtures") / "npu_smi_info.txt"


class ProviderTests(unittest.TestCase):
    def test_npu_smi_provider_uses_runner_output(self) -> None:
        provider = NpuSmiProvider(command_runner=lambda: FIXTURE.read_text(encoding="utf-8"))

        snapshot = provider.collect()

        self.assertEqual(snapshot.devices[0].name, "310B4")

    @patch("nputop.providers.psutil.virtual_memory")
    @patch("nputop.providers.psutil.cpu_percent")
    def test_host_provider_collects_cpu_and_memory(self, cpu_percent, virtual_memory) -> None:
        cpu_percent.return_value = 37.5
        virtual_memory.return_value = type(
            "vmem",
            (),
            {"percent": 61.2, "used": 4 * 1024**3, "total": 8 * 1024**3},
        )()

        snapshot = HostMetricsProvider().collect()

        self.assertEqual(snapshot.cpu_percent, 38)
        self.assertEqual(snapshot.memory_percent, 61)
        self.assertGreater(snapshot.memory_total_mb, snapshot.memory_used_mb)

    def test_process_provider_returns_placeholder_status(self) -> None:
        snapshot = NpuProcessProvider().collect()

        self.assertEqual(snapshot.processes, [])
        self.assertIn("not implemented", snapshot.note.lower())

    def test_npu_smi_provider_surfaces_missing_binary(self) -> None:
        provider = NpuSmiProvider(
            command_runner=lambda: (_ for _ in ()).throw(FileNotFoundError("npu-smi"))
        )

        with self.assertRaises(FileNotFoundError):
            provider.collect()
