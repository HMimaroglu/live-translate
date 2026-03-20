import os
import subprocess
import sys

from server.config import Config


class LipSync:
    """Lip sync using Wav2Lip — makes the face match the translated audio."""

    def __init__(self, config: Config):
        self.wav2lip_path = config.wav2lip_path
        self.checkpoint = os.path.join(
            self.wav2lip_path, "checkpoints", "wav2lip_gan.pth"
        )
        self.available = os.path.exists(self.checkpoint)
        if self.available:
            print("  Wav2Lip loaded (lip sync enabled)")
        else:
            print("  Wav2Lip not found (lip sync disabled)")
            print("  To enable: python setup_models.py --lip-sync")

    def sync(self, video_path: str, audio_path: str, output_path: str) -> str:
        """Run Wav2Lip inference to lip-sync the video to new audio."""
        if not self.available:
            raise RuntimeError(
                "Wav2Lip not set up. Run: python setup_models.py --lip-sync"
            )

        inference_script = os.path.join(self.wav2lip_path, "inference.py")

        cmd = [
            sys.executable,
            inference_script,
            "--checkpoint_path",
            self.checkpoint,
            "--face",
            os.path.abspath(video_path),
            "--audio",
            os.path.abspath(audio_path),
            "--outfile",
            os.path.abspath(output_path),
            "--nosmooth",
            "--resize_factor",
            "1",
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=self.wav2lip_path,
        )

        if result.returncode != 0:
            raise RuntimeError(f"Wav2Lip failed: {result.stderr[:500]}")

        return output_path
