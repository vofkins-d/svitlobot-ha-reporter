from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/svitlobot_reporter"))
from monitor import Monitor


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.m = Monitor(5)

    def test_manual_off_and_partial_failure(self):
        self.m.observe(["off", "unavailable"], 0)
        self.assertEqual(self.m.due(0), "channelPing")

    def test_one_off_signal_then_recovery(self):
        self.m.observe(["on"], 0)
        self.m.observe(["unavailable"], 10)
        self.assertEqual(self.m.due(250), "channelPing")
        self.assertIsNone(self.m.due(309))
        self.assertEqual(self.m.due(310), "channelPingOff")
        self.m.off_sent = True
        self.assertIsNone(self.m.due(400))
        self.m.observe(["off"], 401)
        self.assertEqual(self.m.due(401), "channelPing")

    def test_recovery_resets_timer(self):
        for t, state in [(0,"unavailable"), (290,"on"), (295,"unavailable")]:
            self.m.observe([state], t)
        self.assertEqual(self.m.due(300), "channelPing")
        self.assertEqual(self.m.due(595), "channelPingOff")

    def test_startup_and_unknown(self):
        self.m.observe([None, "unavailable"], 0)
        self.assertIsNone(self.m.due(600))
        self.m.observe(["unavailable"] * 2, 610)
        self.assertIsNone(self.m.due(909))
        self.assertEqual(self.m.due(910), "channelPingOff")

    def test_non_switch_states(self):
        for state in ("docked", "idle", "45"):
            with self.subTest(state=state):
                self.m.observe(["unavailable"], 0)
                self.m.observe(["unavailable", state], 299)
                self.assertEqual(self.m.due(300), "channelPing")

    def test_unknown_interrupts_outage_confirmation(self):
        self.m.observe(["unavailable"], 0)
        self.m.observe(["unknown"], 299)
        self.assertIsNone(self.m.due(300))

    def test_first_device_back_bypasses_regular_interval(self):
        self.m.observe(["unavailable"] * 2, 0)
        self.assertEqual(self.m.due(300), "channelPingOff")
        self.m.next_request = 360
        self.assertTrue(self.m.observe(["off", "unavailable"], 301))
        self.assertEqual(self.m.due(301), "channelPing")
        self.m.next_request = 361
        self.assertFalse(self.m.observe(["off", "on"], 302))
        self.assertIsNone(self.m.due(302))

    def test_recovery_during_delay_respects_server_retry_after(self):
        self.m.observe(["on"], 0)
        self.m.next_request = 60
        self.m.observe(["unavailable"], 1)
        self.m.retry_after = 20
        self.assertTrue(self.m.observe(["on"], 2))
        self.assertIsNone(self.m.due(2))
        self.assertEqual(self.m.due(20), "channelPing")

    def test_local_power_and_count_during_server_backoff(self):
        self.m.retry_after = 1200
        self.m.observe(["on", "off", None], 0)
        self.assertEqual((self.m.confirmed, self.m.available_devices, self.m.total_devices), (True, 2, 3))
        self.m.observe(["unavailable"] * 3, 10)
        self.assertEqual(self.m.available_devices, 0)
        self.assertIsNone(self.m.due(309))
        self.assertIs(self.m.confirmed, True)
        self.assertIsNone(self.m.due(310))
        self.assertIs(self.m.confirmed, False)
        self.m.observe(["off", "unavailable", "unknown"], 311)
        self.assertEqual((self.m.confirmed, self.m.available_devices), (True, 1))
        self.m.observe(["unknown", "unavailable", None], 312)
        self.assertIsNone(self.m.confirmed)

    def test_request_spacing(self):
        self.m.observe(["on"], 0)
        self.m.next_request = 60
        self.assertIsNone(self.m.due(59))
        self.assertEqual(self.m.due(60), "channelPing")
