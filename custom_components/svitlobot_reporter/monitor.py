"""Aggregate mains availability and decide which signal is due."""


class Monitor:
    def __init__(self, reporting=True):
        self.reporting = reporting
        self.available_devices = None
        self.total_devices = 0
        self.last_success = None
        self.last_response = {}
        self.confirmed = None
        self.off_sent = False
        self.next_request = {}
        self.retry_after = 0.0

    def set_reporting(self, enabled):
        if enabled and not self.reporting:
            # Another client may have updated the channel during the pause.
            self.off_sent = False
        self.reporting = enabled

    def observe(self, states):
        previous = self.confirmed
        self.total_devices = len(states)
        self.available_devices = sum(
            state not in (None, "", "unknown", "unavailable") for state in states
        )
        if self.available_devices:
            self.confirmed = True
        elif states and all(state == "unavailable" for state in states):
            self.confirmed = False
        else:
            self.confirmed = None
        return self.confirmed != previous

    def take_request(self, now):
        """Reserve a request under the sender lock, using the latest state."""
        if not self.reporting or self.confirmed is None or now < self.retry_after:
            return None
        if not self.confirmed and self.off_sent:
            return None

        # A recent heartbeat must not postpone the first outage report.
        action = "channelPing" if self.confirmed else "channelPingOff"
        if now < self.next_request.get(action, 0):
            return None
        self.next_request[action] = now + 60
        if self.confirmed:
            # Only a transmitted heartbeat can bring the channel back online.
            self.off_sent = False
        return action
