
from helpers import DAYS
from models import FreeSlot


def collect_busy_slots(timetable, members, day):
    busy_slots = []
    for name in members:
        for slot in timetable[name]:
            if slot.day == day:
                busy_slots.append([slot.start, slot.end])
    return busy_slots


def merge_busy_slots(slots):
    if not slots:
        return []

    slots.sort()
    merged = [slots[0]]

    for slot in slots[1:]:
        last = merged[-1]
        if slot[0] <= last[1]:
            last[1] = max(last[1], slot[1])
        else:
            merged.append(slot)
    return merged


def find_free_slots(merged, min_length, day_start, day_end):
    free_slots = []
    start = day_start

    for busy_slot in merged:
        end = min(busy_slot[0], day_end)
        if end - start >= min_length:
            free_slots.append([start, end])
        start = max(start, busy_slot[1])

    if day_end - start >= min_length:
        free_slots.append([start, day_end])
    return free_slots


def common_free_slots(timetable, members, day, min_length, day_start, day_end):
    busy = collect_busy_slots(timetable, members, day)
    merged = merge_busy_slots(busy)
    gaps = find_free_slots(merged, min_length, day_start, day_end)

    result = []
    for start, end in gaps:
        result.append(FreeSlot(day, start, end, members, members))
    return result


def common_free_slots_week(timetable, members, days, min_length, day_start, day_end):
    result = []
    for day in days:
        daily_slots = common_free_slots(timetable, members, day, min_length, day_start, day_end)
        result.extend(daily_slots)
    return result
