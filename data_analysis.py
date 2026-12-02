
from helpers import DAYS, DEFAULT_DAY_START, DEFAULT_DAY_END, to_time
from data_handler import load_timetable
from slot_finder import common_free_slots_week
from report import member_free_minutes, common_free_per_day

timetable = load_timetable("timetable.csv")
names = list(timetable.keys())
day_start = DEFAULT_DAY_START
day_end = DEFAULT_DAY_END

print("Table 1: common slots in the week for different meeting lengths")
print("Length (min)   Slots   Longest slot (min)")
lengths = [30, 45, 60, 90, 120, 150, 180]
counts = []
for length in lengths:
    slots = common_free_slots_week(timetable, names, DAYS, length, day_start, day_end)
    longest = 0
    for slot in slots:
        if slot.length() > longest:
            longest = slot.length()
    counts.append(len(slots))
    print(str(length).rjust(12) + str(len(slots)).rjust(8) + str(longest).rjust(14))

print()
print("Table 2: common free hours in the week if one member is left out")
all_minutes = sum(common_free_per_day(timetable, names, day_start, day_end))
print("All 5 members".ljust(22) + str(round(all_minutes / 60, 1)))
for left_out in names:
    others = []
    for name in names:
        if name != left_out:
            others.append(name)
    minutes = sum(common_free_per_day(timetable, others, day_start, day_end))
    print(("Without " + left_out).ljust(22) + str(round(minutes / 60, 1)) + "   (+" + str(round((minutes - all_minutes) / 60, 1)) + ")")

print()
total_college = (day_end - day_start) * len(DAYS)
print("Table 3: free time of each member (college time = " + str(total_college // 60) + " hours in the week)")
for name in names:
    free = 0
    for day in DAYS:
        free += member_free_minutes(timetable, name, day, day_start, day_end)
    print(name.ljust(12) + str(round(free / 60, 1)).rjust(6) + " hours  " + str(round(free * 100 / total_college)) + "% free")
common = all_minutes
print("Everyone".ljust(12) + str(round(common / 60, 1)).rjust(6) + " hours  " + str(round(common * 100 / total_college)) + "% free")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.figure(figsize=(7, 4))
    plt.bar([str(length) for length in lengths], counts, color="#ED7D31")
    for i in range(len(lengths)):
        plt.text(i, counts[i] + 0.15, str(counts[i]), ha="center")
    plt.title("Common slots in the week for different meeting lengths")
    plt.xlabel("Meeting length (minutes)")
    plt.ylabel("Number of common slots")
    plt.tight_layout()
    plt.savefig("slots_vs_length.png", dpi=120)
    plt.close()
    print()
    print("Chart saved: slots_vs_length.png")
except ImportError:
    print("Matplotlib is not installed, chart not drawn.")
