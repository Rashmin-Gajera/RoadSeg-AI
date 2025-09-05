import cv2
import os
from .segmentation import segment_frame_bgr

def process_video(
    input_path: str,
    output_path: str,
    overlay_alpha: float = 0.5,
    frame_stride: int = 1,
    return_mask_only: bool = False,
):
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError("Failed to open input video.")

    # Input metadata
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Output writer (MP4)
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Failed to open output video writer.")

    frame_idx = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            if frame_stride > 1 and (frame_idx % frame_stride != 0):
                # Reuse last written frame to preserve temporal length
                # (so FPS stays the same even when skipping processing)
                writer.write(frame)
                frame_idx += 1
                continue

            out_frame = segment_frame_bgr(frame, overlay_alpha=overlay_alpha, return_mask_only=return_mask_only)
            writer.write(out_frame)
            frame_idx += 1
    finally:
        cap.release()
        writer.release()

    if not os.path.exists(output_path):
        raise RuntimeError("Output video not created.")
