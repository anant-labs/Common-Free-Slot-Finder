
from helpers import DAYS
from models import FreeSlot

LUNCH_START = 13 * 60
LUNCH_END = 14 * 60
LATE_TIME = 17 * 60
GOOD_START = 10 * 60
GOOD_END = 16 * 60

STEP = 5


def score_slot(slot):
    """Score from 0 to 100. Longer slots score higher. Lunch time and late
    evening score lower. Slots in the middle of the day get a small bonus."""
    score = 50
    score += min(slot.length(), 120) // 4
    in_lunch = slot.overlaps(LUNCH_START, LUNCH_END)
    if in_lunch:
        score = score - 15
    if slot.start >= LATE_TIME:
        score = score - 20
    if (not in_lunch) and GOOD_START <= slot.start <= GOOD_END:
        score += 10
    slot.set_score(score)
    return slot.get_score()


def score_reason(slot):
    """A short sentence that tells why the slot got its score"""
    reasons = []
    if slot.length() >= 90:
        reasons.append("long slot")
    elif slot.length() < 45:
        reasons.append("short slot")
    if slot.overlaps(LUNCH_START, LUNCH_END):
        reasons.append("falls in lunch time")
    if slot.start >= LATE_TIME:
        reasons.append("late evening")
    if (not slot.overlaps(LUNCH_START, LUNCH_END)) and GOOD_START <= slot.start <= GOOD_END:
        reasons.append("good time of the day")
    if not reasons:
        return "normal slot"
    return ", ".join(reasons)


def rank_key(slot):
    """Higher score first. If the score is same, the earlier day and time first."""
    return (-slot.get_score(), DAYS.index(slot.day), slot.start)


def rank_slots(slots, how_many=3):
    for slot in slots:
        score_slot(slot)
    ranked = sorted(slots, key=rank_key)
    return ranked[:how_many]



def who_is_free(timetable, members, day, start, end):
    """Set of the members who have no busy slot between start and end"""
    free = set()
    for name in members:
        busy = False
        for slot in timetable[name]:
            if slot.day == day and slot.overlaps(start, end):
                busy = True
                break
        if not busy:
            free.add(name)
    return free


def best_partial_match(timetable, members, day, length, day_start, day_end):
    """Check the day in small steps. For every step find who is free for the
    whole meeting, then join the following steps that have the same members."""
    windows = []
    current = None
    start = day_start
    while start + length <= day_end:
        free = who_is_free(timetable, members, day, start, start + length)
        if current is not None and free == current[2]:
            current[1] = start
        else:
            if current is not None:
                windows.append(current)
            current = [start, start, free]
        start += STEP
    if current is not None:
        windows.append(current)

    result = []
    for first_start, last_start, free_members in windows:
        if len(free_members) >= 2:
            result.append(FreeSlot(day, first_start, last_start + length, free_members, members))
    return result


def partial_key(slot):
    """More free members first, then the better score, then the earlier time"""
    return (-len(slot.free_members), -slot.get_score(), DAYS.index(slot.day), slot.start)


def partial_match_week(timetable, members, days, length, day_start, day_end, how_many=3):
    windows = []
    for day in days:
        windows += best_partial_match(timetable, members, day, length, day_start, day_end)
    for window in windows:
        score_slot(window)
    return sorted(windows, key=partial_key)[:how_many]
