import os
import uuid
import asyncio

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from server.config import Config
from server.pipeline import TranslationPipeline

app = FastAPI(title="Live Translate")
config = Config()

# In-memory job tracking
jobs: dict = {}

# Lazy-loaded pipeline (models load on first request)
_pipeline = None


def get_pipeline():
    global _pipeline
    if _pipeline is None:
        _pipeline = TranslationPipeline(config)
    return _pipeline


@app.get("/api/languages")
async def get_languages():
    """Return supported language pairs."""
    return {
        "languages": [
            {"code": "en", "name": "English"},
            {"code": "tr", "name": "Turkish"},
            {"code": "es", "name": "Spanish"},
            {"code": "fr", "name": "French"},
            {"code": "de", "name": "German"},
            {"code": "it", "name": "Italian"},
            {"code": "pt", "name": "Portuguese"},
            {"code": "ru", "name": "Russian"},
            {"code": "ja", "name": "Japanese"},
            {"code": "ko", "name": "Korean"},
            {"code": "zh", "name": "Chinese"},
            {"code": "ar", "name": "Arabic"},
            {"code": "hi", "name": "Hindi"},
            {"code": "nl", "name": "Dutch"},
            {"code": "pl", "name": "Polish"},
        ]
    }


@app.post("/api/translate")
async def translate_video(
    video: UploadFile = File(...),
    source_lang: str = Form("en"),
    target_lang: str = Form("tr"),
    lip_sync: bool = Form(False),
):
    """Upload a video for translation processing."""
    job_id = str(uuid.uuid4())

    # Save uploaded video
    video_path = os.path.join(config.upload_dir, f"{job_id}.webm")
    with open(video_path, "wb") as f:
        content = await video.read()
        f.write(content)

    jobs[job_id] = {
        "status": "processing",
        "progress": 0,
        "message": "Queued...",
    }

    # Process in background
    asyncio.create_task(_process(job_id, video_path, source_lang, target_lang, lip_sync))

    return {"job_id": job_id}


async def _process(job_id, video_path, source_lang, target_lang, lip_sync):
    try:
        pipeline = get_pipeline()

        def on_progress(progress, message):
            jobs[job_id] = {
                "status": "processing",
                "progress": progress,
                "message": message,
            }

        output_path = await asyncio.to_thread(
            pipeline.process,
            video_path,
            source_lang,
            target_lang,
            lip_sync,
            on_progress,
        )

        jobs[job_id] = {
            "status": "complete",
            "progress": 100,
            "message": "Done!",
            "output_path": output_path,
        }
    except Exception as e:
        jobs[job_id] = {
            "status": "error",
            "progress": 0,
            "message": str(e),
        }


@app.get("/api/status/{job_id}")
async def get_status(job_id: str):
    """Poll job processing status."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


@app.get("/api/download/{job_id}")
async def download_result(job_id: str):
    """Download the translated video."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    job = jobs[job_id]
    if job["status"] != "complete":
        raise HTTPException(status_code=400, detail="Job not complete")
    return FileResponse(
        job["output_path"],
        media_type="video/mp4",
        filename="translated.mp4",
    )


# Serve web frontend
app.mount("/", StaticFiles(directory="web", html=True), name="frontend")
