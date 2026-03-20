import os
from dataclasses import dataclass


@dataclass
class Config:
    port: int = 8000
    debug: bool = False

    # Whisper settings
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"

    # TTS settings
    tts_model: str = "tts_models/multilingual/multi-dataset/xtts_v2"

    # Wav2Lip settings
    wav2lip_path: str = "third_party/Wav2Lip"

    # Directories
    temp_dir: str = "temp"
    output_dir: str = "output"
    upload_dir: str = "uploads"

    def __post_init__(self):
        for d in [self.temp_dir, self.output_dir, self.upload_dir]:
            os.makedirs(d, exist_ok=True)
