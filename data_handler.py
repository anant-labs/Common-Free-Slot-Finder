
import csv
from helpers import DAYS, DEFAULT_DAY_START, DEFAULT_DAY_END, to_time
from models import BusySlot
from validation import read_time


def slot_order(slot):
    """Used for sorting: first by day, then by start time"""
    return DAYS.index(slot.day) * 1440 + slot.start


def load_timetable(filename):
    """Read the CSV file and give a dictionary: name -> list of BusySlot"""
    timetable = {}
    try:
        with open(filename, "r", newline="") as file:
            reader = csv.reader(file)
            for row_number, row in enumerate(reader, start=1):
                if row_number == 1 or len(row) == 0:
                    continue
                if len(row) < 4 or row[0].strip() == "":
                    print("Skipping row", row_number, "of", filename, "(not enough data)")
                    continue
                name = row[0].strip()
                if name not in timetable:
                    timetable[name] = []
                if row[1].strip() == "":
                    continue
                day = row[1].strip().title()
                start = read_time(row[2])
                end = read_time(row[3])
                if day not in DAYS or start == -1 or end == -1 or end <= start:
                    print("Skipping row", row_number, "of", filename, "(wrong day or time)")
                    continue
                activity = "Busy"
                if len(row) > 4 and row[4].strip() != "":
                    activity = row[4].strip()
                timetable[name].append(BusySlot(name, day, start, end, activity))
    except FileNotFoundError:
        print("File", filename, "was not found. Starting with an empty timetable.")
        return {}
    except OSError:
        print("Could not read", filename, ". Starting with an empty timetable.")
        return {}
    for name in timetable:
        timetable[name].sort(key=slot_order)
    return timetable


def save_timetable(timetable, filename):
    """Write the whole timetable to the CSV file. Gives True if it worked."""
    try:
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["name", "day", "start", "end", "activity"])
            for name in timetable:
                if len(timetable[name]) == 0:
                    writer.writerow([name, "", "", "", ""])
                for slot in sorted(timetable[name], key=slot_order):
                    writer.writerow([name, slot.day, to_time(slot.start), to_time(slot.end), slot.activity])
        return True
    except OSError:
        print("Error: could not save the file", filename)
        return False


def load_settings(filename):
    """Read the college hours from settings.txt. Gives (day_start, day_end)."""
    day_start = DEFAULT_DAY_START
    day_end = DEFAULT_DAY_END
    try:
        with open(filename, "r") as file:
            for line in file:
                if "=" not in line:
                    continue
                key, value = line.strip().split("=")
                minutes = read_time(value)
                if minutes == -1:
                    continue
                if key == "day_start":
                    day_start = minutes
                elif key == "day_end":
                    day_end = minutes
    except OSError:
        pass
    if day_end <= day_start:
        return DEFAULT_DAY_START, DEFAULT_DAY_END
    return day_start, day_end


def save_settings(filename, day_start, day_end):
    try:
        with open(filename, "w") as file:
            file.write("day_start=" + to_time(day_start) + "\n")
            file.write("day_end=" + to_time(day_end) + "\n")
    except OSError:
        print("Error: could not save the settings.")



def add_member(timetable, name):
    timetable[name] = []


def delete_member(timetable, name):
    del timetable[name]


def add_slot(timetable, member, day, start, end, activity):
    slot = BusySlot(member, day, start, end, activity)
    timetable[member].append(slot)
    timetable[member].sort(key=slot_order)
    return slot


def edit_slot(timetable, member, slot, start, end, activity):
    slot.start = start
    slot.end = end
    slot.activity = activity
    timetable[member].sort(key=slot_order)


def delete_slot(timetable, member, slot):
    timetable[member].remove(slot)
