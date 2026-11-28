import os
from pathlib import Path
from core.audio_processor import AudioProcessor
from core.config import SAMPLES_DIR

class SampleMeetingManager:
    """Prepares and serves built-in sample meeting recordings for instant testing."""

    @staticmethod
    def ensure_samples() -> dict:
        SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        
        sample_files = {
            "Product Roadmap & SSO Launch": SAMPLES_DIR / "sample_product_sync.wav",
            "Q4 Budget & Infrastructure Review": SAMPLES_DIR / "sample_budget_review.wav",
            "Client Architecture Discovery": SAMPLES_DIR / "sample_client_discovery.wav"
        }

        for name, path in sample_files.items():
            if not path.exists():
                AudioProcessor.create_synthetic_wav(str(path), duration_sec=14.0)

        return {name: str(path) for name, path in sample_files.items()}
