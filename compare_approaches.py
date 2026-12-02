
import time
from helpers import DAYS, DEFAULT_DAY_START, DEFAULT_DAY_END
from data_handler import load_timetable
from slot_finder import collect_busy_slots, merge_busy_slots, find_free_slots


def approach_merge(timetable, members, day, length):
    merged = merge_busy_slots(collect_busy_slots(timetable, members, day))
    return find_free_slots(merged, length, DEFAULT_DAY_START, DEFAULT_DAY_END)


def approach_minutes(timetable, members, day, length):
    busy = [False] * 1440
    for name in members:
        for slot in timetable[name]:
            if slot.day == day:
                for minute in range(slot.start, slot.end):
                    busy[minute] = True
    free = []
    start = -1
    for minute in range(DEFAULT_DAY_START, DEFAULT_DAY_END + 1):
        is_free = minute < DEFAULT_DAY_END and not busy[minute]
        if is_free and start == -1:
            start = minute
        if (not is_free) and start != -1:
            if minute - start >= length:
                free.append([start, minute])
            start = -1
    return free


timetable = load_timetable("timetable.csv")
members = list(timetable.keys())
RUNS = 200

same = True
for day in DAYS:
    for length in (30, 60, 90, 120):
        if approach_merge(timetable, members, day, length) != approach_minutes(timetable, members, day, length):
            same = False
            print("Different answer on", day, "for", length, "minutes")
print("Both approaches give the same answer for all days and lengths:", same)

for name, function in (("A: sort and merge slots", approach_merge), ("B: True/False for every minute", approach_minutes)):
    begin = time.perf_counter()
    for i in range(RUNS):
        for day in DAYS:
            function(timetable, members, day, 60)
    seconds = (time.perf_counter() - begin) / (RUNS * len(DAYS))
    print(name.ljust(34), round(seconds * 1000, 3), "ms for one day")
