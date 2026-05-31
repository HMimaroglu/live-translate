#!/usr/bin/env python3
"""Download and set up all required models for local processing."""
import argparse
import os
import subprocess

# Auto-accept Coqui TTS license (non-commercial CPML)
os.environ["COQUI_TOS_AGREED"] = "1"
import sys


def check_ffmpeg():
    """Verify ffmpeg is installed."""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("[OK] ffmpeg found")
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("[ERROR] ffmpeg not found. Install it:")
        print("  macOS:  brew install ffmpeg")
        print("  Ubuntu: sudo apt install ffmpeg")
        sys.exit(1)


def setup_whisper(model_size="base"):
    """Pre-download Whisper model."""
    print("\n--- Setting up Whisper (speech-to-text) ---")
    from faster_whisper import WhisperModel

    WhisperModel(model_size, device="cpu", compute_type="int8")
    print(f"[OK] Whisper '{model_size}' model ready")


def setup_translation(source="en", target="tr"):
    """Download Argos Translate language packages."""
    print(f"\n--- Setting up translation ({source} -> {target}) ---")
    import argostranslate.package
    import argostranslate.translate

    argostranslate.package.update_package_index()
    available = argostranslate.package.get_available_packages()
    pkg = next(
        (p for p in available if p.from_code == source and p.to_code == target),
        None,
    )
    if pkg:
        argostranslate.package.install_from_path(pkg.download())
        print(f"[OK] Translation package {source}->{target} installed")
    else:
        print(f"[WARN] No translation package found for {source}->{target}")
        print("  Available pairs:")
        for p in available[:20]:
            print(f"    {p.from_code} -> {p.to_code}")


def setup_tts():
    """Pre-download XTTS v2 model for voice cloning."""
    print("\n--- Setting up TTS with voice cloning (this may take a while) ---")
    from TTS.api import TTS

    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    print(f"[OK] XTTS v2 model ready (supports voice cloning)")


def setup_wav2lip():
    """Clone Wav2Lip and provide instructions for model weights."""
    print("\n--- Setting up Wav2Lip (lip sync) ---")
    wav2lip_dir = os.path.join("third_party", "Wav2Lip")
    os.makedirs("third_party", exist_ok=True)

    if not os.path.exists(wav2lip_dir):
        print("Cloning Wav2Lip repository...")
        subprocess.run(
            ["git", "clone", "https://github.com/Rudrabha/Wav2Lip.git", wav2lip_dir],
            check=True,
        )
        print("[OK] Wav2Lip cloned")
    else:
        print("[OK] Wav2Lip already cloned")

    checkpoints_dir = os.path.join(wav2lip_dir, "checkpoints")
    os.makedirs(checkpoints_dir, exist_ok=True)

    model_path = os.path.join(checkpoints_dir, "wav2lip_gan.pth")
    if not os.path.exists(model_path):
        print("\n[ACTION REQUIRED] Download Wav2Lip model weights:")
        print("  1. Go to: https://github.com/Rudrabha/Wav2Lip#getting-the-weights")
        print(f"  2. Download 'wav2lip_gan.pth'")
        print(f"  3. Place it in: {os.path.abspath(checkpoints_dir)}/")
    else:
        print("[OK] Wav2Lip model weights found")

    # Also check for face detection model
    face_det_path = os.path.join(wav2lip_dir, "face_detection", "detection", "sfd", "s3fd.pth")
    if not os.path.exists(face_det_path):
        print("\n[NOTE] Face detection model will be downloaded automatically on first run")


def main():
    parser = argparse.ArgumentParser(description="Set up Live Translate models")
    parser.add_argument(
        "--lip-sync",
        action="store_true",
        help="Also set up Wav2Lip for lip syncing (deepfake)",
    )
    parser.add_argument("--source", default="en", help="Source language (default: en)")
    parser.add_argument("--target", default="tr", help="Target language (default: tr)")
    parser.add_argument(
        "--whisper-model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: base)",
    )
    args = parser.parse_args()

    print("=" * 50)
    print("  Live Translate - Model Setup")
    print("=" * 50)

    check_ffmpeg()

    for d in ["models", "temp", "output", "uploads"]:
        os.makedirs(d, exist_ok=True)

    setup_whisper(args.whisper_model)
    setup_translation(args.source, args.target)
    setup_tts()

    if args.lip_sync:
        setup_wav2lip()

    print("\n" + "=" * 50)
    print("  Setup complete!")
    print("  Run the app:  python run.py")
    if not args.lip_sync:
        print("  For lip sync:  python setup_models.py --lip-sync")
    print("=" * 50)


if __name__ == "__main__":
    main()
