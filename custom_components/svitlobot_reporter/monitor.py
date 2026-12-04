"""Aggregate mains availability and decide which signal is due."""


class Monitor:
    def __init__(self, minutes):
        self.available_devices = None
        self.total_devices = 0
        self.last_success = None
        self.last_response = {}
        self.delay = minutes * 60
        self.missing_since = None
        self.confirmed = None
        self.off_sent = False
        self.next_request = 0.0
        self.retry_after = 0.0

    def observe(self, states, now):
        self.total_devices = len(states)
        self.available_devices = sum(state not in (None, "", "unknown", "unavailable") for state in states)
        if self.available_devices:
            became_available = self.confirmed is not True or self.missing_since is not None
            self.confirmed = True
            self.missing_since = None
            self.off_sent = False
            if became_available:
                self.next_request = now
            return became_available
        elif states and all(state == "unavailable" for state in states):
            if self.missing_since is None:
                self.missing_since = now
        else:
            self.missing_since = None
            self.confirmed = None

        return False

    def due(self, now):
        if self.missing_since is not None and now - self.missing_since >= self.delay:
            self.confirmed = False
        if now < max(self.next_request, self.retry_after) or self.confirmed is None:
            return None
        if self.confirmed:
            # Reserve the final minute for the outage signal.
            if self.missing_since is not None and now + 60 > self.missing_since + self.delay:
                return None
            return "channelPing"
        return None if self.off_sent else "channelPingOff"
