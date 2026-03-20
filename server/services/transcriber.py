from faster_whisper import WhisperModel
from server.config import Config


class Transcriber:
    """Local speech-to-text using faster-whisper."""

    def __init__(self, config: Config):
        print("  Loading Whisper model...")
        self.model = WhisperModel(
            config.whisper_model,
            device=config.whisper_device,
            compute_type=config.whisper_compute_type,
        )

    def transcribe(self, audio_path: str, language: str = "en") -> str:
        segments, info = self.model.transcribe(audio_path, language=language)
        transcript = " ".join(segment.text for segment in segments)
        return transcript.strip()
