# Live Translate

Record a video of yourself speaking, and get back a translated video — in your own voice, with lip-synced face. Everything runs locally on your machine. No API keys needed.

## How it works

1. **Record** yourself speaking (e.g., English)
2. **Whisper** transcribes your speech locally
3. **Argos Translate** translates the text to your target language
4. **XTTS v2** synthesizes the translated speech, cloning your voice
5. **Wav2Lip** (optional) deepfakes your face to match the new audio

## Setup

### Prerequisites

- Python 3.10+
- ffmpeg (`brew install ffmpeg` on macOS)
- ~4GB disk space for models

### Install

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download models (English -> Turkish by default)
python setup_models.py

# For other language pairs:
python setup_models.py --source en --target es

# For lip sync (deepfake):
python setup_models.py --lip-sync
```

### Run

```bash
python run.py
```

Open http://localhost:8000 in your browser (Chrome recommended).

## Lip Sync (Deepfake)

Lip sync uses [Wav2Lip](https://github.com/Rudrabha/Wav2Lip). To enable:

1. Run `python setup_models.py --lip-sync`
2. Download `wav2lip_gan.pth` from the [Wav2Lip releases](https://github.com/Rudrabha/Wav2Lip#getting-the-weights)
3. Place it in `third_party/Wav2Lip/checkpoints/`
4. Check the "Lip Sync" toggle in the UI

## Supported Languages

Translation support depends on available Argos Translate packages. Common pairs:
en, tr, es, fr, de, it, pt, ru, ja, ko, zh, ar, hi, nl, pl

## Tech Stack

| Component | Library | Runs |
|-----------|---------|------|
| Speech-to-Text | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Local |
| Translation | [Argos Translate](https://github.com/argosopentech/argos-translate) | Local |
| Voice Cloning TTS | [Coqui XTTS v2](https://github.com/coqui-ai/TTS) | Local |
| Lip Sync | [Wav2Lip](https://github.com/Rudrabha/Wav2Lip) | Local |
| Backend | FastAPI | Local |
| Frontend | Vanilla HTML/CSS/JS | Browser |
