
import os
from helpers import to_minutes, to_time, length_text
from models import Slot, BusySlot, FreeSlot
from validation import (read_time, check_length, check_name, check_slot_times,
                        read_day, find_conflict)
from slot_finder import (merge_busy_slots, find_free_slots, common_free_slots,
                         common_free_slots_week)
from ranking import score_slot, rank_slots, best_partial_match, partial_match_week
from report import member_free_minutes, common_free_per_day, best_and_busiest_day
from data_handler import (load_timetable, save_timetable, load_settings,
                          save_settings, add_member, add_slot, edit_slot, delete_slot)

DAY_START = 9 * 60
DAY_END = 18 * 60

MONDAY = {
    "Anant": [["09:00", "10:00"], ["11:00", "12:00"], ["14:00", "15:00"]],
    "Manan": [["09:30", "10:30"], ["12:00", "13:00"], ["15:30", "16:30"]],
    "Shivendra": [["09:00", "09:45"], ["11:30", "12:30"], ["14:30", "15:30"]],
    "Sushant": [["10:00", "10:30"], ["12:00", "12:30"], ["16:00", "17:00"]],
    "Daksh": [["09:00", "10:00"], ["11:00", "11:45"], ["14:00", "15:00"]],
}


def make_timetable(data, day="Monday"):
    timetable = {}
    for name in data:
        timetable[name] = []
        for s in data[name]:
            timetable[name].append(BusySlot(name, day, to_minutes(s[0]), to_minutes(s[1]), "Class"))
    return timetable


results = []


def check(group, description, actual, expected):
    if actual == expected:
        outcome = "Pass"
    else:
        outcome = "FAIL"
    results.append([group, description, str(expected), str(actual), outcome])


def slots_as_text(slots):
    """Free slots as a simple list of text, for comparing"""
    return [s.time_text() for s in slots]


timetable = make_timetable(MONDAY)
names = list(timetable.keys())

check("Slot finder", "60 minute meeting", slots_as_text(common_free_slots(timetable, names, "Monday", 60, DAY_START, DAY_END)), ["13:00 - 14:00", "17:00 - 18:00"])
check("Slot finder", "30 minute meeting (gap is exactly 30)", slots_as_text(common_free_slots(timetable, names, "Monday", 30, DAY_START, DAY_END)), ["10:30 - 11:00", "13:00 - 14:00", "17:00 - 18:00"])
check("Slot finder", "90 minute meeting (no slot)", slots_as_text(common_free_slots(timetable, names, "Monday", 90, DAY_START, DAY_END)), [])
check("Slot finder", "540 minute meeting (whole day)", slots_as_text(common_free_slots(timetable, names, "Monday", 540, DAY_START, DAY_END)), [])
check("Slot finder", "overlapping slots are joined", merge_busy_slots([[540, 600], [570, 630]]), [[540, 630]])
check("Slot finder", "touching slots are joined", merge_busy_slots([[900, 930], [930, 960]]), [[900, 960]])
check("Slot finder", "slot inside a bigger slot", merge_busy_slots([[540, 600], [540, 585]]), [[540, 600]])
check("Slot finder", "no busy slots at all", find_free_slots([], 60, DAY_START, DAY_END), [[540, 1080]])
check("Slot finder", "busy slot after the college day", find_free_slots([[1140, 1200]], 60, DAY_START, DAY_END), [[540, 1080]])
check("Slot finder", "only two selected members (60 min)", slots_as_text(common_free_slots(timetable, ["Anant", "Manan"], "Monday", 60, DAY_START, DAY_END)), ["13:00 - 14:00", "16:30 - 18:00"])

check("Validation", "time 09:30", read_time("09:30"), 570)
check("Validation", "time 9:30 (one digit hour)", read_time("9:30"), 570)
check("Validation", "time 25:00 (wrong hour)", read_time("25:00"), -1)
check("Validation", "time 10:75 (wrong minutes)", read_time("10:75"), -1)
check("Validation", "time abc", read_time("abc"), -1)
check("Validation", "time 10-30 (wrong separator)", read_time("10-30"), -1)
check("Validation", "empty time", read_time(""), -1)
check("Validation", "length abc", check_length("abc", 540), "Error: please enter a whole number like 30 or 60.")
check("Validation", "length -30", check_length("-30", 540), "Error: please enter a whole number like 30 or 60.")
check("Validation", "length 600 (longer than day)", check_length("600", 540), "Error: the meeting is longer than the whole day.")
check("Validation", "length 3 (too short)", check_length("3", 540), "Error: the meeting should be at least 5 minutes.")
check("Validation", "length 60 (correct)", check_length("60", 540), "")
check("Validation", "length 0 (go back)", check_length("0", 540), "")
check("Validation", "empty name", check_name("   "), "Error: the name cannot be empty.")
check("Validation", "name with digits", check_name("Anant2"), "Error: the name can have only letters and spaces.")
check("Validation", "correct name", check_name("Rahul Kumar"), "")
check("Validation", "end before start", check_slot_times(600, 540), "Error: the end time must be after the start time.")
check("Validation", "start same as end", check_slot_times(600, 600), "Error: the end time must be after the start time.")
check("Validation", "correct slot times", check_slot_times(540, 600), "")
check("Validation", "day typed as 'tue'", read_day("tue", False), "Tuesday")
check("Validation", "day typed as 7", read_day("7", False), "")
check("Validation", "day 'a' when all is allowed", read_day("A", True), "all")
clash = find_conflict(timetable, "Anant", "Monday", to_minutes("09:30"), to_minutes("10:30"))
check("Validation", "new slot clashes with old slot", clash is not None, True)
check("Validation", "new slot touches old slot only", find_conflict(timetable, "Anant", "Monday", to_minutes("10:00"), to_minutes("11:00")), None)

long_slot = FreeSlot("Tuesday", 660, 780, names, names)
lunch_slot = FreeSlot("Monday", 780, 840, names, names)
late_slot = FreeSlot("Monday", 1020, 1080, names, names)
check("Ranking", "long slot in the morning scores 90", score_slot(long_slot), 90)
check("Ranking", "lunch time slot scores 50", score_slot(lunch_slot), 50)
check("Ranking", "late evening slot scores 45", score_slot(late_slot), 45)
ranked = rank_slots([late_slot, lunch_slot, long_slot], 3)
check("Ranking", "best slot comes first", [s.day + " " + s.time_text() for s in ranked][0], "Tuesday 11:00 - 13:00")
check("Ranking", "only top 2 are returned", len(rank_slots([late_slot, lunch_slot, long_slot], 2)), 2)
partial = best_partial_match(timetable, names, "Monday", 90, DAY_START, DAY_END)
best_partial = sorted(partial, key=lambda s: -len(s.free_members))[0]
check("Partial match", "most free members when 90 min is asked", len(best_partial.free_members), 4)
check("Partial match", "shows who is missing", len(best_partial.missing), 1)
check("Partial match", "no full match exists on Monday for 90 min", [s for s in partial if s.everyone_free()], [])

check("Summary", "free minutes of Anant on Monday", member_free_minutes(timetable, "Anant", "Monday", DAY_START, DAY_END), 360)
per_day = common_free_per_day(timetable, names, DAY_START, DAY_END)
check("Summary", "common free minutes on Monday", per_day[0], 150)
check("Summary", "best and hardest day (only Monday has busy slots)", best_and_busiest_day(per_day), (1, 0))

test_file = "test_temp.csv"
file_table = make_timetable({"Anant": [["09:00", "10:00"]], "Manan": []})
save_timetable(file_table, test_file)
loaded = load_timetable(test_file)
check("File handling", "save and load keeps the members", list(loaded.keys()), ["Anant", "Manan"])
check("File handling", "save and load keeps the slots", [s.time_text() for s in loaded["Anant"]], ["09:00 - 10:00"])
with open(test_file, "w") as f:
    f.write("name,day,start,end,activity\nAnant,Monday,09:00,10:00,Lecture\nManan,Funday,09:00,10:00,Lab\nSushant,Monday,11:00,10:00,Lab\nbad line\n")
loaded = load_timetable(test_file)
check("File handling", "wrong rows are skipped", [len(loaded["Anant"]), len(loaded.get("Manan", [])), len(loaded.get("Sushant", []))], [1, 0, 0])
os.remove(test_file)
check("File handling", "missing file gives empty timetable", load_timetable("no_such_file.csv"), {})
save_settings("test_settings.txt", 8 * 60, 17 * 60)
check("File handling", "settings are saved and loaded", load_settings("test_settings.txt"), (480, 1020))
os.remove("test_settings.txt")
check("File handling", "missing settings give default hours", load_settings("no_such_settings.txt"), (540, 1080))

t = {"Anant": []}
slot = add_slot(t, "Anant", "Monday", 540, 600, "Lecture")
check("Edit data", "add a slot", len(t["Anant"]), 1)
edit_slot(t, "Anant", slot, 570, 630, "Lab")
check("Edit data", "edit a slot", t["Anant"][0].time_text(), "09:30 - 10:30")
delete_slot(t, "Anant", slot)
check("Edit data", "delete a slot", len(t["Anant"]), 0)

try:
    Slot(600, 540)
    wrong_slot_made = True
except ValueError:
    wrong_slot_made = False
check("Classes", "Slot with end before start is not allowed", wrong_slot_made, False)
check("Classes", "BusySlot is also a Slot (inheritance)", isinstance(BusySlot("A", "Monday", 540, 600), Slot), True)
s = FreeSlot("Monday", 540, 600, ["A"], ["A", "B"])
s.set_score(150)
check("Classes", "score is never above 100", s.get_score(), 100)
s.set_score(-5)
check("Classes", "score is never below 0", s.get_score(), 0)
check("Classes", "missing members are found", s.missing, ["B"])
check("Helpers", "to_time(630)", to_time(630), "10:30")
check("Helpers", "to_time(540)", to_time(540), "09:00")
check("Helpers", "length_text(90)", length_text(90), "1 hr 30 min")

print("No.  Area             Test                                              Result")
print("-" * 80)
fails = 0
for i in range(len(results)):
    r = results[i]
    print(str(i + 1).rjust(3) + "  " + r[0].ljust(16) + r[1].ljust(50) + r[4])
    if r[4] == "FAIL":
        fails = fails + 1
        print("       expected:", r[2])
        print("       actual  :", r[3])
print("-" * 80)
print(str(len(results)) + " tests run, " + str(len(results) - fails) + " passed, " + str(fails) + " failed")
