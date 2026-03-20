"""FFmpeg wrappers for audio/video processing."""

import subprocess


def extract_audio(video_path: str, output_path: str, sample_rate: int = 22050):
    """Extract audio from video as mono WAV."""
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        video_path,
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        str(sample_rate),
        "-ac",
        "1",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Audio extraction failed: {result.stderr[:300]}")


def get_duration(path: str) -> float:
    """Get duration of a media file in seconds."""
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0.0


def replace_audio(video_path: str, audio_path: str, output_path: str):
    """Replace video's audio track with new audio, adjusting speed to match duration."""
    video_dur = get_duration(video_path)
    audio_dur = get_duration(audio_path)

    if audio_dur > 0 and video_dur > 0:
        # Adjust audio speed so it fits the video length
        tempo = audio_dur / video_dur
        # atempo filter accepts 0.5 to 100.0
        tempo = max(0.5, min(100.0, tempo))

        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-i",
            audio_path,
            "-filter_complex",
            f"[1:a]atempo={tempo:.4f}[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-shortest",
            output_path,
        ]
    else:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            video_path,
            "-i",
            audio_path,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-c:a",
            "aac",
            "-shortest",
            output_path,
        ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Audio replacement failed: {result.stderr[:300]}")
