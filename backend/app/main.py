from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional
import os, tempfile, uuid

from .video_utils import process_video

app = FastAPI(title="Video to Segmentation API", version="1.0.0")

# CORS (dev-friendly)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in prod (e.g., ["http://localhost:5173"])
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/segment-video")
async def segment_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    overlay_alpha: float = Form(0.5),
    frame_stride: int = Form(1),
    return_mask_only: bool = Form(False),
):
    # Persist the upload to a temp file
    suffix = os.path.splitext(file.filename or "input.mp4")[1] or ".mp4"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_in:
        contents = await file.read()
        tmp_in.write(contents)
        input_path = tmp_in.name

    # Output path
    out_name = f"segmented_{uuid.uuid4().hex}.mp4"
    tmp_dir = tempfile.gettempdir()
    output_path = os.path.join(tmp_dir, out_name)

    try:
        process_video(
            input_path=input_path,
            output_path=output_path,
            overlay_alpha=overlay_alpha,
            frame_stride=frame_stride,
            return_mask_only=return_mask_only,
        )
    except Exception as e:
        # Cleanup input temp file
        try:
            os.remove(input_path)
        except Exception:
            pass
        return JSONResponse(status_code=500, content={"error": str(e)})

    # Cleanup after response is sent
    background_tasks.add_task(lambda: os.remove(input_path) if os.path.exists(input_path) else None)
    background_tasks.add_task(lambda: os.remove(output_path) if os.path.exists(output_path) else None)

    # Return the mp4
    return FileResponse(
        output_path,
        media_type="video/mp4",
        filename=f"segmented_{file.filename or 'video'}.mp4",
    )
