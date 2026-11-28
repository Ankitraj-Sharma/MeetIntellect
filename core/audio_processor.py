import os
import wave
import numpy as np
from pathlib import Path
from typing import Dict, Any

class AudioProcessor:
    """Handles audio inspection, format normalization, and duration parsing."""

    @staticmethod
    def inspect_audio(file_path: str) -> Dict[str, Any]:
        """Inspects audio properties and returns metadata."""
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

        # Try standard WAV header inspection
        try:
            with wave.open(file_path, "rb") as wf:
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                frame_rate = wf.getframerate()
                n_frames = wf.getnframes()
                duration_sec = n_frames / float(frame_rate) if frame_rate > 0 else 0.0

                minutes = int(duration_sec // 60)
                seconds = int(duration_sec % 60)
                return {
                    "channels": channels,
                    "sample_width": sample_width,
                    "sample_rate": frame_rate,
                    "frames": n_frames,
                    "duration_seconds": round(duration_sec, 2),
                    "duration_str": f"{minutes:02d}:{seconds:02d}",
                    "is_valid": True,
                    "format": "PCM WAV"
                }
        except Exception:
            # Fallback for compressed audio (WebM from mic, MP3, M4A, OGG)
            approx_duration = max(2.0, round(file_size / 3200.0, 1)) if file_size > 0 else 5.0
            minutes = int(approx_duration // 60)
            seconds = int(approx_duration % 60)
            return {
                "channels": 1,
                "sample_width": 2,
                "sample_rate": 16000,
                "frames": 0,
                "duration_seconds": approx_duration,
                "duration_str": f"{minutes:02d}:{seconds:02d}",
                "is_valid": True,
                "format": "Compressed Audio"
            }

    @staticmethod
    def create_synthetic_wav(
        output_path: str,
        duration_sec: float = 12.0,
        sample_rate: int = 16000
    ) -> str:
        """Creates a clean synthetic multi-tone meeting WAV file for offline testing & demos."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
        
        audio = np.zeros_like(t)
        audio += 0.25 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 2 * t) > 0)
        audio += 0.25 * np.sin(2 * np.pi * 330 * t) * (np.cos(2 * np.pi * 1.5 * t) > 0)
        audio += 0.20 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 0.8 * t) > 0)

        audio_int16 = (audio * 32767).astype(np.int16)

        with wave.open(output_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())

        return output_path
