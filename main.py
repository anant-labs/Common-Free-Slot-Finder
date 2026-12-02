
from helpers import DAYS, TIMETABLE_FILE, SETTINGS_FILE, REPORT_FILE, to_time
from validation import (check_slot_times, find_conflict, ask_time, ask_day,
                        ask_length, ask_name, ask_member, ask_members, ask_yes_no)
from data_handler import (load_timetable, save_timetable, load_settings, save_settings,
                          add_member, delete_member, add_slot, edit_slot, delete_slot)
from slot_finder import (collect_busy_slots, merge_busy_slots,
                         common_free_slots_week)
from ranking import rank_slots, score_reason, partial_match_week
from report import slot_text, partial_text, summary_lines, write_report
from chart import draw_charts



def show_timetables(timetable, day):
    """Show the busy slots of all members for one day (or for the whole week)"""
    if not timetable:
        print("The timetable is empty. Add members first (option 4).")
        return
    if day == "all":
        days = DAYS
    else:
        days = [day]
    for current_day in days:
        print()
        print("Busy slots on " + current_day + ":")
        for name in timetable:
            text = ""
            for slot in timetable[name]:
                if slot.day == current_day:
                    text += to_time(slot.start) + "-" + to_time(slot.end) + " (" + slot.activity + ")  "
            if text == "":
                text = "free all day"
            print("  " + name.ljust(10) + " " + text)


def enough_members(timetable):
    if len(timetable) < 2:
        print("Please add at least two members first (option 4).")
        return False
    return True


def show_partial(timetable, members, days, length, day_start, day_end):
    results = partial_match_week(timetable, members, days, length, day_start, day_end)
    if not results:
        print("There is no slot where even two members are free.")
        return
    print("Best partial matches (most members free):")
    for i in range(len(results)):
        print("  " + str(i + 1) + ". " + partial_text(results[i]))



def option_show(timetable):
    day = ask_day(allow_all=True)
    show_timetables(timetable, day)


def option_find(timetable, day_start, day_end):
    """Option 2: all common free slots of a day or of the week"""
    if not enough_members(timetable):
        return
    day = ask_day(allow_all=True)
    length = ask_length(day_end - day_start)
    if length == 0:
        return
    members = ask_members(timetable)
    if day == "all":
        days = DAYS
    else:
        days = [day]

    print()
    print("Members:", ", ".join(members))
    if day != "all":
        merged = merge_busy_slots(collect_busy_slots(timetable, members, day))
        print("At least one member is busy on " + day + ":")
        if not merged:
            print("  nobody is busy")
        for busy_slot in merged:
            print("  " + to_time(busy_slot[0]) + " - " + to_time(busy_slot[1]))

    slots = common_free_slots_week(timetable, members, days, length, day_start, day_end)
    if not slots:
        print("No common free slot of " + str(length) + " minutes found.")
        show_partial(timetable, members, days, length, day_start, day_end)
    else:
        print("Everyone is free:")
        for slot in slots:
            print("  " + slot_text(slot))


def option_best(timetable, day_start, day_end):
    """Option 3: score all the common slots of the week and show the best three"""
    if not enough_members(timetable):
        return
    length = ask_length(day_end - day_start)
    if length == 0:
        return
    members = ask_members(timetable)
    slots = common_free_slots_week(timetable, members, DAYS, length, day_start, day_end)
    print()
    if not slots:
        print("No common free slot of " + str(length) + " minutes found in the week.")
        show_partial(timetable, members, DAYS, length, day_start, day_end)
        return
    top = rank_slots(slots, 3)
    print("Best times for a " + str(length) + " minute meeting:")
    for i in range(len(top)):
        slot = top[i]
        print("  " + str(i + 1) + ". " + slot_text(slot))
        print("      score " + str(slot.get_score()) + "/100 - " + score_reason(slot))
    if len(slots) > len(top):
        print("There are " + str(len(slots) - len(top)) + " more common slots in the week.")


def option_summary(timetable, day_start, day_end):
    if not timetable:
        print("The timetable is empty. Add members first (option 4).")
        return
    print()
    for line in summary_lines(timetable, day_start, day_end):
        print(line)


def option_report(timetable, day_start, day_end):
    if not enough_members(timetable):
        return
    length = ask_length(day_end - day_start)
    if length == 0:
        return
    members = ask_members(timetable)
    if write_report(REPORT_FILE, timetable, members, length, day_start, day_end):
        print("Report saved in", REPORT_FILE)


def option_chart(timetable, day_start, day_end):
    if draw_charts(timetable, day_start, day_end):
        print("Charts saved: free_hours_per_member.png and common_free_per_day.png")


def option_hours(day_start, day_end):
    """Option 8: change the college hours. Gives the new (start, end)."""
    print("Present college hours:", to_time(day_start), "-", to_time(day_end))
    start = ask_time("New start time (HH:MM): ")
    end = ask_time("New end time (HH:MM): ")
    if end - start < 60:
        print("Error: the college day should be at least 1 hour long. Nothing changed.")
        return day_start, day_end
    save_settings(SETTINGS_FILE, start, end)
    print("College hours changed to", to_time(start), "-", to_time(end))
    return start, end



def choose_slot(timetable, member):
    slots = timetable[member]
    if not slots:
        print(member + " has no busy slots.")
        return None
    for i in range(len(slots)):
        slot = slots[i]
        print("  " + str(i + 1) + ". " + slot.day.ljust(10) + slot.time_text() + "  (" + slot.activity + ")")
    while True:
        text = input("Slot number (Enter to cancel): ").strip()
        if text == "":
            return None
        if text.isdigit() and 1 <= int(text) <= len(slots):
            return slots[int(text) - 1]
        print("Error: please choose a number from the list.")


def ask_slot_times(timetable, member, day, skip_slot=None, old_start=-1, old_end=-1):
    """Ask start and end of a slot until they are correct and do not clash.
    Gives (start, end), or None if the user gives up."""
    while True:
        start = ask_time("Start time (HH:MM): ", old_start)
        end = ask_time("End time (HH:MM): ", old_end)
        message = check_slot_times(start, end)
        if message == "":
            clash = find_conflict(timetable, member, day, start, end, skip_slot)
            if clash is None:
                return start, end
            message = ("Error: this overlaps with " + clash.time_text() +
                       " (" + clash.activity + ") of " + member + ".")
        print(message)
        if not ask_yes_no("Try again? (y/n): "):
            return None


def option_manage(timetable):
    while True:
        print()
        print("--- Members and busy slots ---")
        print("1. Add a member")
        print("2. Delete a member")
        print("3. Add a busy slot")
        print("4. Edit a busy slot")
        print("5. Delete a busy slot")
        print("0. Back to main menu")
        choice = input("Enter your choice: ").strip()

        if choice == "0":
            return
        elif choice == "1":
            name = ask_name(timetable)
            add_member(timetable, name)
            print(name + " added. Now add the busy slots of " + name + ".")
        elif choice == "2":
            if not timetable:
                print("There are no members.")
                continue
            member = ask_member(timetable)
            if member != "" and ask_yes_no("Delete " + member + " and all the slots? (y/n): "):
                delete_member(timetable, member)
                print(member + " deleted.")
        elif choice in ("3", "4", "5"):
            if not timetable:
                print("There are no members. Add a member first.")
                continue
            member = ask_member(timetable)
            if member == "":
                continue
            if choice == "3":
                day = ask_day()
                times = ask_slot_times(timetable, member, day)
                if times is None:
                    continue
                activity = input("Activity (Enter for Class): ").strip()
                if activity == "":
                    activity = "Class"
                add_slot(timetable, member, day, times[0], times[1], activity)
                print("Busy slot added.")
            else:
                slot = choose_slot(timetable, member)
                if slot is None:
                    continue
                if choice == "4":
                    print("Press Enter to keep the old value.")
                    times = ask_slot_times(timetable, member, slot.day, slot, slot.start, slot.end)
                    if times is None:
                        continue
                    activity = input("Activity (Enter to keep '" + slot.activity + "'): ").strip()
                    if activity == "":
                        activity = slot.activity
                    edit_slot(timetable, member, slot, times[0], times[1], activity)
                    print("Busy slot changed.")
                else:
                    delete_slot(timetable, member, slot)
                    print("Busy slot deleted.")
        else:
            print("Error: please choose a number from the menu.")
            continue
        save_timetable(timetable, TIMETABLE_FILE)



def print_menu(day_start, day_end):
    print()
    print("=========== MAIN MENU ===========")
    print("1. Show timetables")
    print("2. Find common free slots")
    print("3. Best meeting times (ranked)")
    print("4. Add / edit / delete members and busy slots")
    print("5. Weekly summary")
    print("6. Save meeting report")
    print("7. Draw free hours charts")
    print("8. Change college hours (now " + to_time(day_start) + " - " + to_time(day_end) + ")")
    print("9. Save and exit")


def main():
    print("=== Common Free Slot Finder ===")
    timetable = load_timetable(TIMETABLE_FILE)
    day_start, day_end = load_settings(SETTINGS_FILE)
    print(str(len(timetable)) + " members loaded from " + TIMETABLE_FILE)

    while True:
        print_menu(day_start, day_end)
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            option_show(timetable)
        elif choice == "2":
            option_find(timetable, day_start, day_end)
        elif choice == "3":
            option_best(timetable, day_start, day_end)
        elif choice == "4":
            option_manage(timetable)
        elif choice == "5":
            option_summary(timetable, day_start, day_end)
        elif choice == "6":
            option_report(timetable, day_start, day_end)
        elif choice == "7":
            option_chart(timetable, day_start, day_end)
        elif choice == "8":
            day_start, day_end = option_hours(day_start, day_end)
        elif choice == "9":
            save_timetable(timetable, TIMETABLE_FILE)
            print("Timetable saved. Thank you. Bye!")
            break
        else:
            print("Error: please enter a number from 1 to 9.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Program stopped.")
