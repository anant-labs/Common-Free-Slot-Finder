
import datetime
from helpers import DAYS, to_time, length_text
from slot_finder import collect_busy_slots, merge_busy_slots, find_free_slots, common_free_slots_week
from ranking import rank_slots, score_reason, partial_match_week


def slot_text(slot):
    """One line for a free slot, for example: Tuesday    11:00 - 13:00  (2 hr)"""
    return slot.day.ljust(10) + " " + slot.time_text() + "  (" + length_text(slot.length()) + ")"


def partial_text(slot):
    """One line for a partial match, with the free and the missing members"""
    free = ", ".join(sorted(slot.free_members))
    text = slot_text(slot) + "\n      free (" + str(len(slot.free_members)) + "): " + free
    text += "\n      missing: " + ", ".join(slot.missing)
    return text


def hours_text(minutes):
    return str(round(minutes / 60, 1))


def member_free_minutes(timetable, name, day, day_start, day_end):
    """Minutes in college hours when this member has no busy slot"""
    merged = merge_busy_slots(collect_busy_slots(timetable, [name], day))
    busy = 0
    for busy_slot in merged:
        start = max(busy_slot[0], day_start)
        end = min(busy_slot[1], day_end)
        if end > start:
            busy += (end - start)
    return (day_end - day_start) - busy


def common_free_per_day(timetable, members, day_start, day_end):
    """List with the common free minutes of every day (Monday to Friday)"""
    result = []
    for day in DAYS:
        merged = merge_busy_slots(collect_busy_slots(timetable, members, day))
        total = 0
        for gap in find_free_slots(merged, 1, day_start, day_end):
            total += (gap[1] - gap[0])
        result.append(total)
    return result


def best_and_busiest_day(per_day):
    """Day with most common free time and the day with least"""
    best = 0
    worst = 0
    for i in range(len(per_day)):
        if per_day[i] > per_day[best]:
            best = i
        if per_day[i] < per_day[worst]:
            worst = i
    return best, worst


def summary_lines(timetable, day_start, day_end):
    """The weekly summary as a list of text lines"""
    lines = []
    names = list(timetable.keys())
    lines.append("Free hours in college time (" + to_time(day_start) + " - " + to_time(day_end) + ")")
    lines.append("")
    header = "Member".ljust(12)
    for day in DAYS:
        header += day[:3].rjust(6)
    header += "Week".rjust(7)
    lines.append(header)
    lines.append("-" * len(header))

    week_totals = {}
    for name in names:
        row = name.ljust(12)
        total = 0
        for day in DAYS:
            minutes = member_free_minutes(timetable, name, day, day_start, day_end)
            total += minutes
            row += hours_text(minutes).rjust(6)
        week_totals[name] = total
        row += hours_text(total).rjust(7)
        lines.append(row)

    per_day = common_free_per_day(timetable, names, day_start, day_end)
    row = "Everyone".ljust(12)
    for minutes in per_day:
        row += hours_text(minutes).rjust(6)
    row += hours_text(sum(per_day)).rjust(7)
    lines.append("-" * len(header))
    lines.append(row)
    lines.append("")

    if len(names) >= 1:
        most = names[0]
        least = names[0]
        for name in names:
            if week_totals[name] > week_totals[most]:
                most = name
            if week_totals[name] < week_totals[least]:
                least = name
        best, worst = best_and_busiest_day(per_day)
        lines.append("Most free time in the week : " + most + " (" + hours_text(week_totals[most]) + " hours)")
        lines.append("Least free time in the week: " + least + " (" + hours_text(week_totals[least]) + " hours)")
        lines.append("Best day for the group     : " + DAYS[best] + " (" + hours_text(per_day[best]) + " hours common free time)")
        lines.append("Hardest day for the group  : " + DAYS[worst] + " (" + hours_text(per_day[worst]) + " hours common free time)")
    return lines


def write_report(filename, timetable, members, length, day_start, day_end):
    """Write the suggested meeting slots and the weekly summary to a text file"""
    free = common_free_slots_week(timetable, members, DAYS, length, day_start, day_end)
    lines = []
    lines.append("COMMON FREE SLOT FINDER - MEETING REPORT")
    lines.append("Generated on: " + datetime.datetime.now().strftime("%d-%m-%Y %H:%M"))
    lines.append("")
    lines.append("Members      : " + ", ".join(members))
    lines.append("College hours: " + to_time(day_start) + " - " + to_time(day_end))
    lines.append("Meeting length (minimum): " + str(length) + " minutes")
    lines.append("")

    if free:
        lines.append("TOP SUGGESTED MEETING TIMES")
        top = rank_slots(free, 3)
        for i in range(len(top)):
            slot = top[i]
            lines.append(str(i + 1) + ". " + slot_text(slot) + "  score " + str(slot.get_score()) + "/100 - " + score_reason(slot))
        lines.append("")
        lines.append("ALL COMMON FREE SLOTS (" + str(len(free)) + ")")
        for slot in free:
            lines.append("  " + slot_text(slot))
    else:
        lines.append("No common free slot of " + str(length) + " minutes found in the week.")
        lines.append("")
        lines.append("BEST PARTIAL MATCHES")
        partial = partial_match_week(timetable, members, DAYS, length, day_start, day_end)
        if not partial:
            lines.append("  No slot where at least two members are free.")
        for slot in partial:
            lines.append("  " + partial_text(slot))
    lines.append("")
    lines.append("WEEKLY SUMMARY")
    lines += summary_lines(timetable, day_start, day_end)

    try:
        with open(filename, "w") as file:
            file.write("\n".join(lines) + "\n")
        return True
    except OSError:
        print("Error: could not write the report file.")
        return False
