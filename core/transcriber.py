import os
import json
import logging
from typing import List, Optional
from core.models import TranscriptTurn
from core.config import DEFAULT_MODEL

logger = logging.getLogger(__name__)

def detect_mime_type(file_path: str) -> str:
    """Detects MIME type from file header bytes."""
    try:
        with open(file_path, "rb") as f:
            header = f.read(16)
        if header.startswith(b"RIFF"):
            return "audio/wav"
        elif header.startswith(b"\x1a\x45\xdf\xa3"):
            return "audio/webm"
        elif header.startswith(b"OggS"):
            return "audio/ogg"
        elif header.startswith(b"ID3") or header.startswith(b"\xff\xfb") or header.startswith(b"\xff\xf3"):
            return "audio/mp3"
    except Exception:
        pass

    if file_path.endswith(".mp3"):
        return "audio/mp3"
    elif file_path.endswith(".m4a"):
        return "audio/m4a"
    elif file_path.endswith(".webm"):
        return "audio/webm"
    elif file_path.endswith(".ogg"):
        return "audio/ogg"
    return "audio/wav"

class AudioTranscriber:
    """
    Multimodal speech-to-text and multi-speaker diarization engine.
    Supports Google Gemini Audio API or intelligent offline fallback templates for presets.
    """

    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL):
        self.api_key = api_key
        self.model = model

    def transcribe(
        self,
        audio_path: str,
        *args,
        is_custom_audio: bool = False,
        meeting_type: str = "general",
        **kwargs
    ) -> List[TranscriptTurn]:
        """
        Transcribes the audio into timestamped conversational turns with speaker labels.
        Accepts flexible *args and **kwargs for backward compatibility.
        """
        # Also check kwargs for is_custom_audio
        if "is_custom_audio" in kwargs:
            is_custom_audio = kwargs["is_custom_audio"]
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Check if user uploaded/recorded custom audio without an API key
        if is_custom_audio and not self.api_key:
            raise ValueError(
                "Custom audio & live microphone transcription requires a Gemini API Key to process your real voice. "
                "Please enter your Gemini API key in the left sidebar (or Streamlit Secrets). "
                "For zero-key demonstration, please select 'Pre-Loaded Meeting Fixtures' from the sidebar."
            )

        if self.api_key:
            try:
                from google import genai
                from google.genai import types

                client = genai.Client(api_key=self.api_key)

                with open(audio_path, "rb") as f:
                    audio_bytes = f.read()

                mime = detect_mime_type(audio_path)
                logger.info(f"Transcribing audio with Gemini (format: {mime}, size: {len(audio_bytes)} bytes)")

                prompt = """You are an expert Speech-to-Text and Speaker Diarization AI.
Listen carefully to this meeting audio and transcribe what was ACTUALLY said verbatim.
Separate speakers by name or 'Speaker 1', 'Speaker 2', etc.
Include start and end timestamps in 'MM:SS' format.

Return ONLY a valid JSON array of objects:
[
  {
    "speaker": "Speaker 1 or Name",
    "start_time": "00:00",
    "end_time": "00:15",
    "text": "Exact words spoken..."
  }
]
Do not add markdown backticks. Return strictly raw JSON."""

                # List of active models with gemini-3.5-flash-lite first for instant response without 503 spikes
                candidate_models = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.5-flash", "gemini-3.8-flash", self.model]
                seen = set()
                models_to_try = [m for m in candidate_models if not (m in seen or seen.add(m))]

                response = None
                last_err = None
                for target_model in models_to_try:
                    try:
                        logger.info(f"Attempting audio transcription with model: {target_model}")
                        response = client.models.generate_content(
                            model=target_model,
                            contents=[
                                types.Part.from_bytes(data=audio_bytes, mime_type=mime),
                                prompt
                            ]
                        )
                        if response and response.text:
                            break
                    except Exception as call_err:
                        last_err = call_err
                        logger.warning(f"Model {target_model} failed ({call_err}). Trying fallback model...")

                if not response or not response.text:
                    raise last_err or ValueError("All Gemini model candidates failed to transcribe audio.")

                raw_json = response.text.strip()
                if raw_json.startswith("```"):
                    lines = raw_json.splitlines()
                    raw_json = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])

                data = json.loads(raw_json)
                turns = [
                    TranscriptTurn(
                        speaker=item.get("speaker", "Speaker"),
                        start_time=item.get("start_time", "00:00"),
                        end_time=item.get("end_time", "00:15"),
                        text=item.get("text", "")
                    )
                    for item in data
                ]
                if turns:
                    return turns
                else:
                    raise ValueError("Gemini returned empty transcription data.")

            except Exception as e:
                logger.error(f"Gemini Audio STT failed: {e}")
                if is_custom_audio:
                    raise RuntimeError(f"Failed to transcribe custom audio with Gemini: {str(e)}")

        # Only use preloaded synthetic script if user explicitly chose a fixture
        return self._get_sample_transcript(meeting_type)

    def _get_sample_transcript(self, meeting_type: str) -> List[TranscriptTurn]:
        """Curated high-fidelity realistic business meeting transcripts."""
        return [
            TranscriptTurn(
                speaker="Sarah (Product Lead)",
                start_time="00:00",
                end_time="00:45",
                text="Good morning team. Today's primary agenda is to finalize our Q1 enterprise launch date and assign technical ownership for the single sign-on integration."
            ),
            TranscriptTurn(
                speaker="David (Engineering)",
                start_time="00:46",
                end_time="01:35",
                text="From the backend side, Okta and SAML workflows are 85% complete. We hit a small snag with token refresh latency, but we estimate a patch ready by this Thursday."
            ),
            TranscriptTurn(
                speaker="Elena (Design & UX)",
                start_time="01:36",
                end_time="02:15",
                text="On the UX side, the team tested the new onboarding walkthrough with 12 enterprise pilot users. The feedback was overwhelmingly positive, with a 92% task completion rate."
            ),
            TranscriptTurn(
                speaker="Sarah (Product Lead)",
                start_time="02:16",
                end_time="03:00",
                text="That's great progress. Let's make an executive decision: David, please deploy the staging fix by Friday at 5 PM. Elena, please finalize the onboarding assets by Monday next week."
            ),
            TranscriptTurn(
                speaker="Marcus (QA & Ops)",
                start_time="03:01",
                end_time="03:40",
                text="Agreed. I will schedule load testing on the staging cluster starting Monday morning and distribute the security audit report before Wednesday's executive sync."
            ),
            TranscriptTurn(
                speaker="Sarah (Product Lead)",
                start_time="03:41",
                end_time="04:10",
                text="Perfect. So our consensus is to greenlight the staging deployment for Friday and lock the public rollout for the 15th. Thanks everyone, meeting adjourned."
            )
        ]
