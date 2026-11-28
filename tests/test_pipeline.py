import os
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.audio_processor import AudioProcessor
from core.transcriber import AudioTranscriber
from core.extractor import MeetingExtractor
from integrations.calendar_export import CalendarExporter
from sample_meetings.generator import SampleMeetingManager

def test_meeting_pipeline():
    print("==================================================")
    print("Testing MeetIntellect Pipeline End-to-End...")
    print("==================================================")

    # 1. Test sample meeting generation
    samples = SampleMeetingManager.ensure_samples()
    sample_name = list(samples.keys())[0]
    wav_path = samples[sample_name]
    assert os.path.exists(wav_path), f"Sample audio missing at {wav_path}"
    print(f"[OK] Sample audio verified: {sample_name} ({wav_path})")

    # 2. Test audio inspection
    meta = AudioProcessor.inspect_audio(wav_path)
    assert meta["is_valid"], "Audio inspection failed!"
    print(f"[OK] Audio inspected: Duration={meta['duration_str']} ({meta['duration_seconds']}s)")

    # 3. Test transcriber & diarization
    transcriber = AudioTranscriber(api_key=None)
    turns = transcriber.transcribe(wav_path, meeting_type="product")
    assert len(turns) > 0, "Transcription produced no turns!"
    print(f"[OK] Transcribed {len(turns)} conversational turns.")

    # 4. Test intelligence extraction
    extractor = MeetingExtractor(api_key=None)
    dossier = extractor.analyze(turns, meeting_title=sample_name, duration_str=meta["duration_str"])
    assert len(dossier.action_items) > 0, "No action items extracted!"
    assert len(dossier.decisions) > 0, "No decisions extracted!"
    print(f"[OK] Extracted {len(dossier.action_items)} action items & {len(dossier.decisions)} decisions.")

    # 5. Test iCalendar export
    ics_path = CalendarExporter.export_action_items(dossier.action_items, dossier.meeting_title)
    assert os.path.exists(ics_path), "Calendar ICS export failed!"
    print(f"[OK] Calendar ICS generated at: {ics_path}")

    print("\n>>> ALL MEETING ASSISTANT PIPELINE TESTS PASSED! <<<\n")

if __name__ == "__main__":
    test_meeting_pipeline()
