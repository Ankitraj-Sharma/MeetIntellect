# 🎙️ MeetIntellect: AI Meeting Assistant & Action Planner

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://meetintellect.streamlit.app/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-blue?logo=github)](https://github.com/Ankitraj-Sharma/MeetIntellect)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

> **🚀 Live Web Application:** [meetintellect.streamlit.app](https://meetintellect.streamlit.app/)

An enterprise-grade Speech-to-Intelligence Copilot that ingests meeting audio recordings or live microphone streams, generates timestamped multi-speaker transcripts, ratifies key decisions, and syncs action items to Google Calendar & Slack.

---

## 🌟 Core Highlights
- **Multi-Speaker Diarization:** Delineates conversation turns between speakers with precise start and end timestamps.
- **Decision Log & Action Matrix:** Automatically extracts agreed decisions, task ownership, deadlines, and urgency priorities.
- **Participant Analytics:** Calculates talk-time share, participation metrics, and communication sentiment.
- **iCalendar (.ICS) Integration:** 1-Click calendar file download to import meeting tasks directly into Google Calendar, Apple Calendar, or Outlook.
- **Executive Communications:** Ready-to-dispatch follow-up emails and Slack snippets.
- **Interactive UI:** Audio player, interactive task completion checklist, and multi-format exports (.ics, .md, .json).

---

## 🚀 Quickstart

### 1. Requirements
Python 3.10+ (Tested on Python 3.14).

### 2. Launch Streamlit Application
```bash
cd meeting_assistant
streamlit run web/app.py
```
Open `http://localhost:8501` in your browser.

---

## 📂 Project Structure

```
meeting_assistant/
├── core/
│   ├── audio_processor.py      # Audio inspection and format normalizer
│   ├── transcriber.py          # STT & multi-speaker diarization
│   ├── extractor.py            # Decision & action item intelligence
│   ├── config.py               # Paths and configurations
│   └── models.py               # Pydantic data schemas
├── integrations/
│   ├── calendar_export.py      # iCalendar (.ics) event generator
│   └── email_drafter.py        # Executive email and Slack compiler
├── sample_meetings/
│   └── generator.py            # Built-in synthetic meeting fixtures
├── web/
│   └── app.py                  # Interactive Streamlit dashboard
├── tests/
│   └── test_pipeline.py        # End-to-end integration smoke test
├── requirements.txt
└── README.md
```

---

## 📜 License
MIT License. Created for high-impact AI/ML portfolios and production meeting intelligence workflows.
