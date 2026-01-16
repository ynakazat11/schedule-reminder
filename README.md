# Schedule Reminder

Generate an `.ics` calendar file from a weekly schedule markdown file. Get daily morning notifications (8:00 AM) with your day's tasks.

## Features

- Parses a markdown file with a "Quick Daily Checklist" section
- Generates 7 recurring weekly calendar events (one per day)
- Each event contains the bullet-point checklist for that day
- Events are grouped under a "Weekly Schedule" calendar for easy management

## Requirements

- Python 3
- `icalendar` library

```bash
pip install icalendar
```

## Usage

```bash
python schedule_to_ics.py "/path/to/your/schedule.md"
```

Output: `~/Downloads/weekly_schedule_reminders.ics`

### Import into Calendar

- **Google Calendar**: Settings → Import & Export → Import
- **Apple Calendar**: Double-click the .ics file

### Update Schedule

1. Edit your markdown file
2. Re-run the script
3. Delete the old "Weekly Schedule" calendar
4. Import the new .ics file

### Pause Reminders (Vacation)

Delete the "Weekly Schedule" calendar from your calendar app. Re-import when ready to resume.

## Markdown Format

See `schedule_template.md` for the expected format. The script parses the "Quick Daily Checklist" section:

```markdown
## Quick Daily Checklist (At-a-Glance)

### Monday (Theme)

* Task 1
* Task 2: **30 min**

### Tuesday (Theme)

* Task 1
* Task 2
```

Each day needs a header like `### DayName (Optional Theme)` followed by bullet points.
