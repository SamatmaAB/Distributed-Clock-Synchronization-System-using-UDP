import time

class SoftwareClock:
    def __init__(self, base_time, avg_offset, drift_rate):
        """
        Initializes a software clock that applies both static offset and continuous drift correction.
        :param base_time: The local time when synchronization completed (in seconds)
        :param avg_offset: The average network offset from the server (in seconds)
        :param drift_rate: The clock drift rate (sec/sec)
        """
        self.base_time = base_time
        self.avg_offset = avg_offset
        self.drift_rate = drift_rate

    def get_time(self):
        """Returns the synchronized current time, correcting for both offset and drift."""
        current_local_time = time.time()
        elapsed = current_local_time - self.base_time
        corrected_time = current_local_time + self.avg_offset + (elapsed * self.drift_rate)
        return corrected_time
