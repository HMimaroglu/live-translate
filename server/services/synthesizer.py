import os

os.environ["COQUI_TOS_AGREED"] = "1"

from TTS.api import TTS
from server.config import Config


class Synthesizer:
    """Local text-to-speech with voice cloning using XTTS v2."""

    def __init__(self, config: Config):
        print("  Loading TTS model (XTTS v2)...")
        self.tts = TTS(config.tts_model)

    def synthesize(
        self,
        text: str,
        language: str,
        reference_audio: str,
        output_path: str,
    ):
        """Generate speech in the target language, cloning the voice from reference_audio."""
        self.tts.tts_to_file(
            text=text,
            speaker_wav=reference_audio,
            language=language,
            file_path=output_path,
        )
