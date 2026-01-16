#!/usr/bin/env python3
"""
Generate an .ics calendar file from a weekly schedule markdown file.

Usage:
    python schedule_to_ics.py "/path/to/weekly_schedule.md"

Output:
    ~/Downloads/weekly_schedule_reminders.ics
"""

import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    from icalendar import Calendar, Event, Alarm
    from icalendar.prop import vRecur
except ImportError:
    print("Error: icalendar library not found.")
    print("Install it with: pip install icalendar")
    sys.exit(1)


# Map day names to iCalendar day abbreviations and weekday numbers
DAYS = {
    "Monday": ("MO", 0),
    "Tuesday": ("TU", 1),
    "Wednesday": ("WE", 2),
    "Thursday": ("TH", 3),
    "Friday": ("FR", 4),
    "Saturday": ("SA", 5),
    "Sunday": ("SU", 6),
}


def parse_quick_checklist(markdown_text: str) -> dict[str, str]:
    """
    Extract the Quick Daily Checklist section and return a dict mapping
    day names to their bullet-point content.
    """
    schedules = {}

    # Find the Quick Daily Checklist section
    checklist_match = re.search(
        r"## Quick Daily Checklist.*?\n(.*?)(?=\n---|\n## (?!Quick)|\Z)",
        markdown_text,
        re.DOTALL
    )

    if not checklist_match:
        print("Warning: Could not find 'Quick Daily Checklist' section")
        return schedules

    checklist_content = checklist_match.group(1)

    # Parse each day's section
    day_pattern = r"### (\w+)\s*\([^)]*\)\s*\n(.*?)(?=\n### |\Z)"

    for match in re.finditer(day_pattern, checklist_content, re.DOTALL):
        day_name = match.group(1)
        content = match.group(2).strip()

        if day_name in DAYS:
            schedules[day_name] = content

    return schedules


def get_next_weekday(weekday_num: int, hour: int = 8, minute: int = 0) -> datetime:
    """
    Get the next occurrence of a given weekday (0=Monday, 6=Sunday).
    """
    today = datetime.now()
    days_ahead = weekday_num - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    next_day = today + timedelta(days=days_ahead)
    return next_day.replace(hour=hour, minute=minute, second=0, microsecond=0)


def create_calendar(schedules: dict[str, str]) -> Calendar:
    """
    Create an iCalendar with recurring weekly events for each day.
    """
    cal = Calendar()
    cal.add("prodid", "-//Weekly Schedule Reminders//EN")
    cal.add("version", "2.0")
    cal.add("x-wr-calname", "Weekly Schedule")
    cal.add("x-wr-caldesc", "Daily schedule reminders from weekly markdown")

    for day_name, (ical_day, weekday_num) in DAYS.items():
        if day_name not in schedules:
            continue

        event = Event()
        event.add("summary", f"\U0001F4CB {day_name} Schedule")
        event.add("description", schedules[day_name])

        # Set the start time to 8:00 AM on the next occurrence of this day
        start_time = get_next_weekday(weekday_num, hour=8, minute=0)
        event.add("dtstart", start_time)
        event.add("dtend", start_time + timedelta(minutes=15))

        # Add weekly recurrence
        event.add("rrule", {"freq": "weekly", "byday": ical_day})

        # Add a unique identifier
        event.add("uid", f"weekly-schedule-{day_name.lower()}@local")

        # Add an alarm (notification) 0 minutes before
        alarm = Alarm()
        alarm.add("action", "DISPLAY")
        alarm.add("description", f"{day_name} Schedule Reminder")
        alarm.add("trigger", timedelta(minutes=0))
        event.add_component(alarm)

        cal.add_component(event)

    return cal


def main():
    if len(sys.argv) < 2:
        print("Usage: python schedule_to_ics.py <markdown_file>")
        print("Example: python schedule_to_ics.py ~/Downloads/weekly_schedule.md")
        sys.exit(1)

    markdown_path = Path(sys.argv[1]).expanduser()

    if not markdown_path.exists():
        print(f"Error: File not found: {markdown_path}")
        sys.exit(1)

    # Read and parse the markdown file
    markdown_text = markdown_path.read_text(encoding="utf-8")
    schedules = parse_quick_checklist(markdown_text)

    if not schedules:
        print("Error: No schedule data found in the markdown file")
        sys.exit(1)

    print(f"Found schedules for {len(schedules)} days: {', '.join(schedules.keys())}")

    # Create the calendar
    cal = create_calendar(schedules)

    # Write to output file
    output_path = Path.home() / "Downloads" / "weekly_schedule_reminders.ics"
    output_path.write_bytes(cal.to_ical())

    print(f"\nGenerated: {output_path}")
    print("\nNext steps:")
    print("1. Import the .ics file into your calendar app")
    print("   - Google Calendar: Settings > Import & Export > Import")
    print("   - Apple Calendar: Double-click the .ics file")
    print("2. Enable notifications for the 'Weekly Schedule' calendar on your phone")


if __name__ == "__main__":
    main()
