# MeetIntellect Architecture & Deep-Dive Specification

## 1. System Pipeline
The Voice-to-Voice AI Meeting Assistant operates across 4 coordinated stages:

1. **Ingestion & Waveform Pre-Processing:**
   - Normalizes uploaded audio (`.wav`, `.mp3`, `.m4a`) or live microphone stream into 16kHz mono audio.
   - Computes duration, channel counts, and frame rates.

2. **Speech-to-Text & Diarization:**
   - Multimodal transcription passes audio to Gemini Multimodal Audio or the offline synthetic dialogue engine.
   - Segments conversational turns with speaker labels and start/end timestamps.

3. **Structured Meeting Intelligence:**
   - Evaluates conversational consensus.
   - Extracts discrete decision objects.
   - Formulates action items matrix with owner, priority, and deadline.
   - Computes speaker participation metrics (talk time percentage, word count, dominant tone).

4. **Integration & Calendar Export:**
   - Generates standard RFC 5545 iCalendar (`.ics`) events for every action item.
   - Compiles executive email and Slack notifications.
