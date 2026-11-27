import wave
import numpy as np
from pathlib import Path
from typing import Tuple, Dict, Any, Optional

class AudioProcessor:
    """Handles audio inspection, format normalization, and duration parsing."""

    @staticmethod
    def inspect_audio(file_path: str) -> Dict[str, Any]:
        """Inspects WAV audio properties and returns metadata."""
        try:
            with wave.open(file_path, "rb") as wf:
                channels = wf.getnchannels()
                sample_width = wf.getsampwidth()
                frame_rate = wf.getframerate()
                n_frames = wf.getnframes()
                duration_sec = n_frames / float(frame_rate)

                minutes = int(duration_sec // 60)
                seconds = int(duration_sec % 60)
                duration_str = f"{minutes:02d}:{seconds:02d}"

                return {
                    "channels": channels,
                    "sample_width": sample_width,
                    "sample_rate": frame_rate,
                    "frames": n_frames,
                    "duration_seconds": round(duration_sec, 2),
                    "duration_str": duration_str,
                    "is_valid": True
                }
        except Exception as e:
            return {
                "error": str(e),
                "is_valid": False,
                "duration_str": "00:00",
                "duration_seconds": 0.0
            }

    @staticmethod
    def create_synthetic_wav(
        output_path: str,
        duration_sec: float = 12.0,
        sample_rate: int = 16000
    ) -> str:
        """
        Creates a clean synthetic multi-tone meeting WAV file for offline testing & demos.
        Simulates 3 alternating speech frequencies (voices).
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
        
        # Simulate speech formants with modulated sine waves
        audio = np.zeros_like(t)
        # Speaker 1 (220 Hz fundamental)
        audio += 0.25 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 2 * t) > 0)
        # Speaker 2 (330 Hz fundamental)
        audio += 0.25 * np.sin(2 * np.pi * 330 * t) * (np.cos(2 * np.pi * 1.5 * t) > 0)
        # Speaker 3 (180 Hz fundamental)
        audio += 0.20 * np.sin(2 * np.pi * 180 * t) * (np.sin(2 * np.pi * 0.8 * t) > 0)

        audio_int16 = (audio * 32767).astype(np.int16)

        with wave.open(output_path, "wb") as wf:
            wf.setnchannels(1)  # Mono
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())

        return output_path
