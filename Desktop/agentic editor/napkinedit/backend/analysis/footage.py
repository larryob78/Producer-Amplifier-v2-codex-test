# napkinedit/backend/analysis/footage.py
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import cv2
import numpy as np

from models.schemas import ClipMetadata


def analyze_clip(clip_path: str | Path) -> ClipMetadata:
    clip_path = Path(clip_path)
    probe = _ffprobe(clip_path)
    video_stream = next(
        (s for s in probe.get("streams", []) if s["codec_type"] == "video"), None
    )
    if video_stream is None:
        raise ValueError(f"No video stream found in {clip_path}")

    duration = float(probe["format"].get("duration", 0))
    width = int(video_stream.get("width", 0))
    height = int(video_stream.get("height", 0))
    codec = video_stream.get("codec_name", "")

    fps_str = video_stream.get("r_frame_rate", "0/1")
    num, den = fps_str.split("/")
    frame_rate = float(num) / float(den) if float(den) else 0.0

    avg_motion = _estimate_motion(clip_path)
    dominant_colors = _extract_dominant_colors(clip_path)

    return ClipMetadata(
        filename=clip_path.name,
        duration_seconds=round(duration, 2),
        width=width,
        height=height,
        codec=codec,
        frame_rate=round(frame_rate, 2),
        avg_motion=round(avg_motion, 4),
        dominant_colors=dominant_colors,
    )


def _ffprobe(path: Path) -> dict:
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def _estimate_motion(clip_path: Path, sample_frames: int = 10) -> float:
    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        return 0.0

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames < 2:
        cap.release()
        return 0.0

    step = max(1, total_frames // sample_frames)
    diffs: list[float] = []
    prev_gray = None

    for i in range(0, total_frames, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        if prev_gray is not None:
            diff = cv2.absdiff(prev_gray, gray)
            diffs.append(float(np.mean(diff)) / 255.0)
        prev_gray = gray

    cap.release()
    return float(np.mean(diffs)) if diffs else 0.0


def _extract_dominant_colors(clip_path: Path, n_colors: int = 3) -> list[str]:
    cap = cv2.VideoCapture(str(clip_path))
    if not cap.isOpened():
        return []

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.set(cv2.CAP_PROP_POS_FRAMES, total_frames // 2)
    ret, frame = cap.read()
    cap.release()

    if not ret:
        return []

    small = cv2.resize(frame, (64, 64))
    pixels = small.reshape(-1, 3).astype(np.float32)

    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
    _, _, centers = cv2.kmeans(pixels, n_colors, None, criteria, 3, cv2.KMEANS_PP_CENTERS)

    colors = []
    for center in centers:
        b, g, r = int(center[0]), int(center[1]), int(center[2])
        colors.append(f"#{r:02x}{g:02x}{b:02x}")
    return colors
