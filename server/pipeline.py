import os
import shutil
import uuid

from server.config import Config
from server.services.transcriber import Transcriber
from server.services.translator import Translator
from server.services.synthesizer import Synthesizer
from server.services.lip_sync import LipSync
from server.utils.media import extract_audio, replace_audio


class TranslationPipeline:
    """Orchestrates: video -> transcribe -> translate -> TTS -> lip sync."""

    def __init__(self, config: Config):
        self.config = config
        print("Loading models (this may take a minute on first run)...")
        self.transcriber = Transcriber(config)
        self.translator = Translator(config)
        self.synthesizer = Synthesizer(config)
        self.lip_sync = LipSync(config)
        print("All models loaded.")

    def process(
        self,
        video_path: str,
        source_lang: str,
        target_lang: str,
        use_lip_sync: bool,
        progress_callback=None,
    ) -> str:
        job_id = uuid.uuid4().hex[:8]
        temp_dir = os.path.join(self.config.temp_dir, job_id)
        os.makedirs(temp_dir, exist_ok=True)

        try:
            # 1. Extract audio from video
            if progress_callback:
                progress_callback(10, "Extracting audio...")
            audio_path = os.path.join(temp_dir, "original.wav")
            extract_audio(video_path, audio_path)

            # 2. Transcribe speech
            if progress_callback:
                progress_callback(20, "Transcribing speech...")
            transcript = self.transcriber.transcribe(audio_path, language=source_lang)
            if not transcript.strip():
                raise ValueError("No speech detected in the video.")
            print(f"  Transcript: {transcript}")

            # 3. Translate
            if progress_callback:
                progress_callback(40, f"Translating to {target_lang}...")
            translated = self.translator.translate(transcript, source_lang, target_lang)
            print(f"  Translated: {translated}")

            # 4. Synthesize translated speech (with voice cloning)
            if progress_callback:
                progress_callback(55, "Generating translated speech with your voice...")
            synth_path = os.path.join(temp_dir, "translated.wav")
            self.synthesizer.synthesize(
                text=translated,
                language=target_lang,
                reference_audio=audio_path,
                output_path=synth_path,
            )

            # 5. Combine with video
            output_path = os.path.join(
                self.config.output_dir, f"translated_{job_id}.mp4"
            )

            if use_lip_sync and self.lip_sync.available:
                if progress_callback:
                    progress_callback(70, "Lip-syncing face (this takes a while)...")
                self.lip_sync.sync(video_path, synth_path, output_path)
            else:
                if progress_callback:
                    progress_callback(70, "Combining video with translated audio...")
                replace_audio(video_path, synth_path, output_path)

            if progress_callback:
                progress_callback(100, "Done!")

            return output_path

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
