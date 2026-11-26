from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class TranscriptTurn(BaseModel):
    speaker: str
    start_time: str   # "MM:SS" or "HH:MM:SS"
    end_time: str     # "MM:SS"
    text: str

class ActionItem(BaseModel):
    id: str
    task: str
    assignee: str
    priority: str = "MEDIUM"  # "HIGH", "MEDIUM", "LOW"
    deadline: str = "Next Sync"
    status: str = "Pending"   # "Pending", "In Progress", "Completed"

class MeetingDecision(BaseModel):
    decision: str
    rationale: str
    stakeholders: List[str] = Field(default_factory=list)

class SpeakerMetric(BaseModel):
    speaker: str
    talk_time_pct: float
    total_words: int
    sentiment: str = "Constructive"

class MeetingDossier(BaseModel):
    meeting_title: str
    meeting_date: str = Field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    duration_str: str = "00:00"
    executive_summary: str
    key_objectives: List[str] = Field(default_factory=list)
    decisions: List[MeetingDecision] = Field(default_factory=list)
    action_items: List[ActionItem] = Field(default_factory=list)
    speaker_analytics: List[SpeakerMetric] = Field(default_factory=list)
    transcript: List[TranscriptTurn] = Field(default_factory=list)
    follow_up_email: str = ""
    slack_summary: str = ""
    raw_audio_path: Optional[str] = None
