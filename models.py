
from helpers import to_time


class Slot:
    """A block of time. start and end are stored in minutes."""

    def __init__(self, start, end):
        if end <= start:
            raise ValueError("end time must be after start time")
        self.start = start
        self.end = end

    def length(self):
        return self.end - self.start

    def overlaps(self, start, end):
        """True if this slot shares some time with start-end"""
        return self.start < end and self.end > start

    def time_text(self):
        return to_time(self.start) + " - " + to_time(self.end)


class BusySlot(Slot):
    """Time when one member is busy (class, lab, club work ...)"""

    def __init__(self, member, day, start, end, activity="Busy"):
        super().__init__(start, end)
        self.member = member
        self.day = day
        self.activity = activity


class FreeSlot(Slot):
    """Time when some or all members are free"""

    def __init__(self, day, start, end, free_members, all_members):
        super().__init__(start, end)
        self.day = day
        self.free_members = set(free_members)
        self.missing = sorted(set(all_members) - self.free_members)
        self._score = 0

    def everyone_free(self):
        return not self.missing

    def set_score(self, value):
        if value < 0:
            value = 0
        if value > 100:
            value = 100
        self._score = value

    def get_score(self):
        return self._score
