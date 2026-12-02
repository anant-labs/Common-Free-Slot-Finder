
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

DEFAULT_DAY_START = 9 * 60
DEFAULT_DAY_END = 18 * 60

TIMETABLE_FILE = "timetable.csv"
SETTINGS_FILE = "settings.txt"
REPORT_FILE = "meeting_report.txt"


def to_minutes(t):
    hours, minutes = t.split(":")
    return int(hours) * 60 + int(minutes)


def to_time(m):
    hours = m // 60
    minutes = m % 60
    return f"{hours:02d}:{minutes:02d}"


def length_text(minutes):
    hours = minutes // 60
    remaining = minutes % 60
    if hours == 0:
        return f"{remaining} min"
    if remaining == 0:
        return f"{hours} hr"
    return f"{hours} hr {remaining} min"
