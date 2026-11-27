from core.models import MeetingDossier

class EmailDrafter:
    """Generates formatted Executive Follow-Up Emails and Slack notifications."""

    @staticmethod
    def format_email_markdown(dossier: MeetingDossier) -> str:
        decisions_bullets = "\n".join(f"• **{d.decision}** ({', '.join(d.stakeholders)})" for d in dossier.decisions)
        
        tasks_bullets = "\n".join(
            f"{i+1}. **{a.task}** — Assigned to *{a.assignee}* (Due: {a.deadline}) [{a.priority}]"
            for i, a in enumerate(dossier.action_items)
        )

        return (
            f"**Subject:** Executive Meeting Summary & Action Items: {dossier.meeting_title}\n\n"
            f"Hi Team,\n\n"
            f"Here is the executive recap of our sync on **{dossier.meeting_date}** (Duration: {dossier.duration_str}):\n\n"
            f"### 📌 Executive Overview\n"
            f"{dossier.executive_summary}\n\n"
            f"### 📋 Ratified Decisions\n"
            f"{decisions_bullets if decisions_bullets else 'No formal decisions logged.'}\n\n"
            f"### 🎯 Action Items & Ownership\n"
            f"{tasks_bullets if tasks_bullets else 'All existing tasks remain on track.'}\n\n"
            f"Best regards,\n"
            f"**MeetIntellect AI Chief of Staff**"
        )
