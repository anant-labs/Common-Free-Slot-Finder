
from helpers import DAYS
from report import member_free_minutes, common_free_per_day


def draw_charts(timetable, day_start, day_end):
    """Save two bar charts as PNG files. Gives True if it worked."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("Matplotlib is not installed. Please run: pip install matplotlib")
        return False

    names = list(timetable.keys())
    if not names:
        print("There are no members to draw.")
        return False

    week_hours = []
    for name in names:
        total = 0
        for day in DAYS:
            total += member_free_minutes(timetable, name, day, day_start, day_end)
        week_hours.append(round(total / 60, 1))

    plt.figure(figsize=(7, 4))
    plt.bar(names, week_hours, color="#2E75B6")
    for i in range(len(names)):
        plt.text(i, week_hours[i] + 0.4, str(week_hours[i]), ha="center")
    plt.title("Free hours of each member in the week")
    plt.ylabel("Free hours")
    plt.tight_layout()
    plt.savefig("free_hours_per_member.png", dpi=120)
    plt.close()

    per_day = common_free_per_day(timetable, names, day_start, day_end)
    day_hours = []
    for minutes in per_day:
        day_hours.append(round(minutes / 60, 1))

    plt.figure(figsize=(7, 4))
    plt.bar(DAYS, day_hours, color="#70AD47")
    for i in range(len(DAYS)):
        plt.text(i, day_hours[i] + 0.05, str(day_hours[i]), ha="center")
    plt.title("Hours when everyone is free, day by day")
    plt.ylabel("Common free hours")
    plt.tight_layout()
    plt.savefig("common_free_per_day.png", dpi=120)
    plt.close()
    return True
