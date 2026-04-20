from pathlib import Path
import unittest

from nputop.parsers import parse_npu_smi_info


FIXTURE = Path(__file__).with_name("fixtures") / "npu_smi_info.txt"


class ParseNpuSmiInfoTests(unittest.TestCase):
    def test_parse_single_device_sample(self) -> None:
        text = FIXTURE.read_text(encoding="utf-8")

        snapshot = parse_npu_smi_info(text)

        self.assertEqual(len(snapshot.devices), 1)
        device = snapshot.devices[0]
        self.assertEqual(device.npu_id, 0)
        self.assertEqual(device.chip_id, 0)
        self.assertEqual(device.name, "310B4")
        self.assertEqual(device.health, "Alarm")
        self.assertEqual(device.power_w, 0.0)
        self.assertEqual(device.temp_c, 53)
        self.assertEqual(device.aicore_percent, 0)
        self.assertEqual(device.memory_used_mb, 6525)
        self.assertEqual(device.memory_total_mb, 15609)
        self.assertEqual(device.hugepages_used, 15)
        self.assertEqual(device.hugepages_total, 15)
