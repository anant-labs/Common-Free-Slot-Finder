<div align="center">

# Common Free Slot Finder

**Find a time that works for everyone.**

A Python-based meeting scheduler that helps groups find common free time without having to compare everyone's timetable manually.

![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-11557C?style=flat-square)
![Interface](https://img.shields.io/badge/Interface-CLI-555555?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-62%20passed-2EA44F?style=flat-square)

[About](#about-the-project) · [Features](#features) · [Getting Started](#getting-started) · [Demo](#project-demo) · [Testing](#testing) · [Team](#team)

</div>

---

## About the Project

Finding a suitable time for a group meeting can be difficult, especially when everyone has different classes, labs and other commitments. We wanted to make this process easier by building a program that compares the weekly schedules of group members and finds the time periods when everyone is available.

The program can also suggest the best meeting times based on the length of a free slot and the time of day. If there is no common slot, it suggests alternatives where as many members as possible can attend.

This project was developed as part of the **Computational Thinking and Programming (2026CSAE100)** course at Bennett University.

## Features

| Feature | What it does |
| :--- | :--- |
| Common free slots | Finds available time on a selected weekday or across the entire week. |
| Flexible scheduling | Lets users select members, set a minimum meeting duration and change college hours. |
| Meeting recommendations | Ranks the top three available slots using a score out of 100. |
| Partial matches | Suggests alternatives when everyone cannot attend and shows who would be missing. |
| Timetable management | Adds, edits and deletes members and their busy slots, with changes saved to a CSV file. |
| Input validation | Handles invalid times, conflicting appointments and incorrect menu choices. |
| Weekly summary | Shows individual free hours, common availability and the best and hardest days to meet. |
| Reports and charts | Saves a text report and generates charts to make availability easier to understand. |

## How It Works

The main scheduling algorithm uses **interval merging**. Instead of checking every minute of the day, it combines overlapping busy periods and looks for gaps between them.

```mermaid
flowchart TD
    A[Load weekly timetable] --> B[Select members, day and meeting duration]
    B --> C[Collect and sort busy time intervals]
    C --> D[Merge overlapping or touching intervals]
    D --> E[Find gaps within college hours]
    E --> F{Any suitable common slot?}
    F -->|Yes| G[Display available slots]
    G --> H[Rank slots when requested]
    F -->|No| I[Check partial matches]
    I --> J[Suggest alternatives and show missing members]
```

For example, if two members are busy from `09:00–10:30` and `10:00–11:30`, these intervals are merged into a single busy period from `09:00–11:30`. The program then checks the remaining time for possible meetings.

For a single day with `n` collected busy intervals, sorting and merging them takes **O(n log n)** time, followed by a linear scan to find the gaps. This excludes timetable collection and the optional ranking or partial-match search.

## Tech Stack

| Technology | Usage |
| :--- | :--- |
| Python 3 | Core application and scheduling logic |
| Matplotlib | Charts and data visualization |
| CSV | Local storage of weekly timetables |
| Object-oriented programming | Represents busy and free time slots using classes and inheritance |
| Python standard library | File handling, report timestamps and algorithm timing |

## Getting Started

### Prerequisites

- Python 3 installed on your system
- Git (if cloning the repository)
- Matplotlib for generating charts (optional for the core scheduler)

### Installation

Clone the repository and open the project directory:

```bash
git clone https://github.com/anant-labs/Common-Free-Slot-Finder.git
cd Common-Free-Slot-Finder
```

Alternatively, download the project ZIP from GitHub, extract it and open the folder containing `main.py`.

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

Run the program:

```bash
python main.py
```

Run the commands from the folder containing `main.py`, `timetable.csv` and `settings.txt`.

### Main Menu

```text
=========== MAIN MENU ===========
1. Show timetables
2. Find common free slots
3. Best meeting times (ranked)
4. Add / edit / delete members and busy slots
5. Weekly summary
6. Save meeting report
7. Draw free hours charts
8. Change college hours (now 09:00 - 18:00)
9. Save and exit
```

## Project Demo

The project includes a sample timetable for five members covering Monday to Friday. The default college hours are 09:00 to 18:00.

For a meeting of at least **60 minutes**, the sample timetable has **7 common free slots** during the week. The top three recommendations are:

| Rank | Day | Available time | Duration | Score |
| :---: | :--- | :--- | :--- | :---: |
| 1 | Tuesday | 11:00 – 13:00 | 2 hr | 90/100 |
| 2 | Friday | 16:15 – 18:00 | 1 hr 45 min | 76/100 |
| 3 | Tuesday | 16:30 – 18:00 | 1 hr 30 min | 72/100 |

<div align="center">
  <img src="screenshots/E_best.png" alt="Terminal showing ranked meeting recommendations" width="540" />
  <p><em>Meeting recommendations in the command-line interface</em></p>
</div>

<details>
<summary><b>View more application screenshots</b></summary>

<br />

| Finding free slots | Weekly summary |
| :---: | :---: |
| <img src="screenshots/B_find60.png" alt="Finding 60-minute free slots" width="380" /> | <img src="screenshots/H_summary.png" alt="Weekly availability summary" width="380" /> |
| Partial matches | Timetable management |
| <img src="screenshots/E2_none.png" alt="Alternative slots when no common time is found" width="380" /> | <img src="screenshots/G_manage_p1.png" alt="Timetable management menu" width="380" /> |

[View all screenshots](screenshots/) · [View sample meeting report](meeting_report.txt)

</details>

## Data Visualization

The charts help us see how much free time each member has and which days are better for group meetings.

| Individual availability | Common availability |
| :---: | :---: |
| <img src="free_hours_per_member.png" alt="Bar chart of weekly free hours for each member" width="430" /> | <img src="common_free_per_day.png" alt="Bar chart of common free hours by weekday" width="430" /> |

The project also looks at how the number of available slots changes as the required meeting duration increases.

<div align="center">
  <img src="slots_vs_length.png" alt="Bar chart showing common free slots for different meeting durations" width="550" />
</div>

Run the separate analysis script to generate the meeting-duration chart and related summary tables:

```bash
python data_analysis.py
```

## Project Structure

```text
Common-Free-Slot-Finder/
├── main.py                  # Main menu and application flow
├── slot_finder.py           # Interval merging and free slot search
├── ranking.py               # Slot scoring and partial matches
├── data_handler.py          # Loading, saving and updating timetables
├── validation.py            # Input checks and conflict detection
├── models.py                # Slot, BusySlot and FreeSlot classes
├── helpers.py               # Constants and time conversion functions
├── report.py                # Weekly summaries and meeting reports
├── chart.py                 # Availability charts
├── compare_approaches.py    # Comparison of two scheduling algorithms
├── data_analysis.py         # Availability analysis
├── test_cases.py            # Automated test cases
├── timetable.csv           # Sample weekly schedule
├── settings.txt            # College hours
├── requirements.txt        # Python dependency
├── meeting_report.txt      # Sample generated report
├── *.png                   # Generated charts
├── screenshots/            # Application and test screenshots
└── README.md
```

## Timetable Format

Busy time periods are stored in `timetable.csv`. Each row represents one activity, and all times use the 24-hour format.

```csv
name,day,start,end,activity
Member A,Monday,09:00,10:00,Lecture
Member A,Monday,11:00,12:00,Lab
Member B,Monday,09:30,10:30,Tutorial
```

The example above uses placeholder names. Members and busy slots can also be managed directly through option 4 in the main menu.

## Testing

The project includes 62 automated checks covering time conversion, input validation, interval merging, slot ranking, partial matches, file handling and object-oriented models.

To run the tests:

```bash
python test_cases.py
```

Verified result:

```text
62 tests run, 62 passed, 0 failed
```

The project also compares interval merging with a minute-by-minute availability approach. Both approaches returned the same results for the supplied timetable across all five weekdays and the tested meeting durations of 30, 60, 90 and 120 minutes.

```bash
python compare_approaches.py
```

[View test screenshots](screenshots/) 

## What We Learned

Working on this project helped us understand how an everyday problem can be broken down into smaller programming tasks. We applied sorting, interval merging, object-oriented programming, file handling and input validation in a single application. We also learned how to compare two approaches to a problem and use test cases to check whether the results are correct.

## Future Improvements

The current version works through a local command-line interface and uses a weekday timetable. Some ideas for extending the project are:

- A graphical or web-based interface for easier timetable management.
- Support for weekends and date-specific schedules.
- Calendar import and export to reduce manual data entry.
- Custom scoring preferences for meeting times.

## Team

Developed as a group project by B.Tech students at **Bennett University**.

| Team members |
| :--- |
| [Anant Mathur](https://github.com/anant-labs) |
| Manan Rana |
| Shivendra Singh |
| Sushant Singh |
| Daksh Sharma |

**Course:** Computational Thinking and Programming (2026CSAE100)

---

<div align="center">
  <sub>Built as a student project to make group scheduling a little easier.</sub>
</div>
