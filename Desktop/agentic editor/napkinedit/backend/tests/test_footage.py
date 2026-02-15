# napkinedit/backend/tests/test_footage.py
import subprocess
from pathlib import Path

import pytest

from analysis.footage import analyze_clip

TEST_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module", autouse=True)
def test_video():
    TEST_DIR.mkdir(exist_ok=True)
    path = TEST_DIR / "test_clip.mp4"
    if not path.exists():
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", "testsrc=duration=3:size=1920x1080:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                "-c:v", "libx264", "-preset", "ultrafast",
                "-c:a", "aac",
                str(path),
            ],
            capture_output=True,
            check=True,
        )
    yield path


def test_analyze_clip_metadata():
    path = TEST_DIR / "test_clip.mp4"
    meta = analyze_clip(path)
    assert meta.filename == "test_clip.mp4"
    assert 2.5 <= meta.duration_seconds <= 3.5
    assert meta.width == 1920
    assert meta.height == 1080
    assert meta.frame_rate == 30.0
    assert meta.codec == "h264"


def test_analyze_clip_motion():
    path = TEST_DIR / "test_clip.mp4"
    meta = analyze_clip(path)
    assert meta.avg_motion > 0


def test_analyze_clip_colors():
    path = TEST_DIR / "test_clip.mp4"
    meta = analyze_clip(path)
    assert len(meta.dominant_colors) == 3
    for c in meta.dominant_colors:
        assert c.startswith("#")
        assert len(c) == 7
