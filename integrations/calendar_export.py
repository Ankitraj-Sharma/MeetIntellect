import uuid
from datetime import datetime, timedelta
from typing import List
from pathlib import Path
from core.models import ActionItem
from core.config import OUTPUTS_DIR

class CalendarExporter:
    """Generates standard iCalendar (.ics) files for action items."""

    @staticmethod
    def export_action_items(action_items: List[ActionItem], meeting_title: str) -> str:
        """
        Creates an iCalendar (.ics) file containing scheduled task events.
        Users can import directly into Google Calendar, Apple Calendar, or Outlook.
        """
        OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
        unique_id = uuid.uuid4().hex[:8]
        ics_filename = f"action_items_{unique_id}.ics"
        ics_path = str(OUTPUTS_DIR / ics_filename)

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//MeetIntellect//AI Meeting Assistant//EN",
            "CALSCALE:GREGORIAN",
            "METHOD:PUBLISH"
        ]

        now = datetime.utcnow()
        # Default deadline: 3 days from now
        default_due = now + timedelta(days=3)
        dtstamp = now.strftime("%Y%m%dT%H%M%SZ")

        for item in action_items:
            event_id = uuid.uuid4().hex
            due_str = default_due.strftime("%Y%m%dT%H%M%SZ")

            lines.extend([
                "BEGIN:VEVENT",
                f"UID:{event_id}@meetintellect.ai",
                f"DTSTAMP:{dtstamp}",
                f"DTSTART:{due_str}",
                f"DTEND:{(default_due + timedelta(hours=1)).strftime('%Y%m%dT%H%M%SZ')}",
                f"SUMMARY:[{item.priority}] {item.task} (Owner: {item.assignee})",
                f"DESCRIPTION:Action item assigned during '{meeting_title}'\\nAssignee: {item.assignee}\\nDeadline: {item.deadline}\\nPriority: {item.priority}",
                f"STATUS:CONFIRMED",
                f"PRIORITY:{'1' if item.priority == 'HIGH' else '5'}",
                "END:VEVENT"
            ])

        lines.append("END:VCALENDAR")

        with open(ics_path, "w", encoding="utf-8") as f:
            f.write("\r\n".join(lines))

        return ics_path
