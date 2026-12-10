from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components/svitlobot_reporter"))
from monitor import Monitor


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.m = Monitor()

    def test_available_states_and_partial_failure(self):
        for state in ("off", "idle", "docked", "45"):
            with self.subTest(state=state):
                monitor = Monitor()
                monitor.observe([state, "unavailable", None])
                self.assertEqual((monitor.available_devices, monitor.total_devices), (1, 3))
                self.assertEqual(monitor.take_request(0), "channelPing")

    def test_immediate_outage_after_heartbeat(self):
        self.m.observe(["on"])
        self.assertEqual(self.m.take_request(0), "channelPing")
        self.assertTrue(self.m.observe(["unavailable"]))
        self.assertIs(self.m.confirmed, False)
        self.assertEqual(self.m.take_request(1), "channelPingOff")
        self.m.off_sent = True
        self.assertFalse(self.m.observe(["unavailable"]))
        self.assertIsNone(self.m.take_request(600))

    def test_first_device_restores_power(self):
        self.m.observe(["unavailable"] * 2)
        self.assertEqual(self.m.take_request(0), "channelPingOff")
        self.m.off_sent = True
        self.assertTrue(self.m.observe(["off", "unavailable"]))
        self.assertEqual(self.m.take_request(1), "channelPing")
        self.assertFalse(self.m.off_sent)
        self.assertFalse(self.m.observe(["off", "on"]))
        self.assertIsNone(self.m.take_request(60))
        self.assertEqual(self.m.take_request(61), "channelPing")

    def test_unknown_suspends_reporting(self):
        for state in ("unknown", None, ""):
            self.m.observe([state, "unavailable"])
            self.assertIsNone(self.m.confirmed)
            self.assertIsNone(self.m.take_request(600))

    def test_failed_outage_retries(self):
        self.m.observe(["unavailable"])
        self.assertEqual(self.m.take_request(0), "channelPingOff")
        self.assertIsNone(self.m.take_request(59))
        self.assertEqual(self.m.take_request(60), "channelPingOff")

    def test_short_recovery_does_not_duplicate_outage(self):
        self.m.observe(["on"])
        self.m.take_request(0)
        self.m.observe(["unavailable"])
        self.m.take_request(1)
        self.m.off_sent = True
        self.m.observe(["on"])
        self.assertIs(self.m.confirmed, True)
        self.assertIsNone(self.m.take_request(10))
        self.m.observe(["unavailable"])
        self.assertIsNone(self.m.take_request(100))

    def test_server_backoff_uses_latest_state(self):
        self.m.retry_after = 120
        self.m.observe(["unavailable"])
        self.assertIs(self.m.confirmed, False)
        self.assertIsNone(self.m.take_request(10))
        self.m.observe(["on"])
        self.assertIsNone(self.m.take_request(119))
        self.assertEqual(self.m.take_request(120), "channelPing")

    def test_paused_start_tracks_local_changes_without_sending(self):
        monitor = Monitor(reporting=False)
        monitor.observe(["on"])
        self.assertEqual(monitor.available_devices, 1)
        self.assertIsNone(monitor.take_request(0))
        monitor.observe(["unavailable"])
        self.assertIs(monitor.confirmed, False)
        self.assertEqual(monitor.available_devices, 0)
        self.assertIsNone(monitor.take_request(120))
        monitor.set_reporting(True)
        self.assertEqual(monitor.take_request(120), "channelPingOff")

    def test_resume_keeps_limits_and_uses_current_state(self):
        self.m.observe(["on"])
        self.assertEqual(self.m.take_request(0), "channelPing")
        self.m.set_reporting(False)
        self.m.observe(["unavailable"])
        self.assertIsNone(self.m.take_request(4))
        self.m.observe(["off"])
        self.m.set_reporting(True)
        self.assertIsNone(self.m.take_request(5))
        self.assertEqual(self.m.take_request(60), "channelPing")

    def test_resume_after_outage_respects_retry_after(self):
        self.m.observe(["unavailable"])
        self.m.off_sent = True
        self.m.set_reporting(False)
        self.m.retry_after = 90
        self.m.set_reporting(True)
        self.assertIsNone(self.m.take_request(89))
        self.assertEqual(self.m.take_request(90), "channelPingOff")

    def test_resume_unknown_waits_for_observation(self):
        self.m.set_reporting(False)
        self.m.observe(["unknown"])
        self.m.set_reporting(True)
        self.assertIsNone(self.m.take_request(0))
        self.m.observe(["on"])
        self.assertEqual(self.m.take_request(1), "channelPing")
