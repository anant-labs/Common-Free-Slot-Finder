
from helpers import DAYS


def read_time(text):
    """Check a time like 09:30. Gives minutes, or -1 if the time is wrong."""
    parts = text.strip().split(":")
    if len(parts) != 2:
        return -1
    if not parts[0].isdigit() or not parts[1].isdigit():
        return -1
    if len(parts[1]) != 2:
        return -1
    hours = int(parts[0])
    mins = int(parts[1])
    if hours > 23 or mins > 59:
        return -1
    return hours * 60 + mins


def check_length(text, day_length):
    """Check the meeting length. Gives an error message, or "" if it is fine."""
    text = text.strip()
    if not text.isdigit():
        return "Error: please enter a whole number like 30 or 60."
    number = int(text)
    if number > day_length:
        return "Error: the meeting is longer than the whole day."
    if number != 0 and number < 5:
        return "Error: the meeting should be at least 5 minutes."
    return ""


def check_name(text):
    """Check a member name. Gives an error message, or "" if it is fine."""
    name = text.strip()
    if name == "":
        return "Error: the name cannot be empty."
    if len(name) > 20:
        return "Error: the name is too long (maximum 20 letters)."
    for letter in name:
        if not (letter.isalpha() or letter == " "):
            return "Error: the name can have only letters and spaces."
    return ""


def check_slot_times(start, end):
    """Check start and end of a busy slot (in minutes)."""
    if end <= start:
        return "Error: the end time must be after the start time."
    if end - start > 12 * 60:
        return "Error: a busy slot cannot be longer than 12 hours."
    return ""


def read_day(text, allow_all):
    """Change the typed day (1-5, mon, Monday ...) into the full day name."""
    day_text = text.strip().lower()
    if allow_all and (day_text == "a" or day_text == "all"):
        return "all"
    if day_text.isdigit() and 1 <= int(day_text) <= 5:
        return DAYS[int(day_text) - 1]
    if len(day_text) >= 3:
        for day in DAYS:
            if day.lower().startswith(day_text):
                return day
    return ""


def find_conflict(timetable, member, day, start, end, skip_slot=None):
    """Return the busy slot of this member that overlaps start-end, else None."""
    for slot in timetable[member]:
        if slot is skip_slot:
            continue
        if slot.day == day and slot.overlaps(start, end):
            return slot
    return None



def ask_time(prompt, default=-1):
    while True:
        text = input(prompt)
        if text.strip() == "" and default != -1:
            return default
        value = read_time(text)
        if value == -1:
            print("Error: please type the time like 09:30 (24 hour format).")
        else:
            return value


def ask_day(allow_all=False):
    if allow_all:
        prompt = "Day (1=Mon 2=Tue 3=Wed 4=Thu 5=Fri, A=whole week): "
    else:
        prompt = "Day (1=Mon 2=Tue 3=Wed 4=Thu 5=Fri): "
    while True:
        day = read_day(input(prompt), allow_all)
        if day == "":
            print("Error: please choose a day from the list.")
        else:
            return day


def ask_length(day_length):
    """Ask the meeting length in minutes. Gives 0 if the user wants to go back."""
    while True:
        text = input("Minimum meeting length in minutes (0 to go back): ")
        message = check_length(text, day_length)
        if message == "":
            return int(text)
        print(message)


def ask_name(timetable):
    while True:
        name = input("Name of the new member: ").strip()
        message = check_name(name)
        if message != "":
            print(message)
            continue
        name = name.title()
        if name in timetable:
            print("Error: this member is already in the list.")
            continue
        return name


def ask_member(timetable, prompt="Choose a member (number or name, Enter to cancel): "):
    """Show the members and ask for one. Gives "" if the user cancels."""
    names = list(timetable.keys())
    for i in range(len(names)):
        print("  " + str(i + 1) + ". " + names[i])
    while True:
        text = input(prompt).strip()
        if text == "":
            return ""
        if text.isdigit() and 1 <= int(text) <= len(names):
            return names[int(text) - 1]
        for name in names:
            if name.lower() == text.lower():
                return name
        print("Error: no such member. Please try again.")


def ask_members(timetable):
    """Ask which members to include. Enter means everybody."""
    names = list(timetable.keys())
    for i in range(len(names)):
        print("  " + str(i + 1) + ". " + names[i])
    while True:
        text = input("Members to include (numbers like 1,3,4 - Enter for all): ").strip()
        if text == "":
            return names
        chosen = []
        valid = True
        try:
            for part in text.split(","):
                number = int(part)
                if number < 1 or number > len(names):
                    valid = False
                elif names[number - 1] not in chosen:
                    chosen.append(names[number - 1])
        except ValueError:
            valid = False
        if not valid:
            print("Error: please type member numbers from the list, like 1,3,4.")
        elif len(chosen) < 2:
            print("Error: choose at least two members.")
        else:
            return chosen


def ask_yes_no(prompt):
    while True:
        text = input(prompt).strip().lower()
        if text == "y" or text == "yes":
            return True
        if text == "n" or text == "no":
            return False
        print("Please type y or n.")
