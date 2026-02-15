# napkinedit/backend/tests/test_ffmpeg_adapter.py
import subprocess
from pathlib import Path

import pytest

from adapters.ffmpeg_adapter import FFmpegAdapter
from engine.edit_spec import generate_edit_spec
from models.schemas import ClipMetadata, ProjectBrief

TEST_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module", autouse=True)
def test_clips():
    clips_dir = TEST_DIR / "clips"
    clips_dir.mkdir(parents=True, exist_ok=True)
    for i in range(3):
        path = clips_dir / f"clip_{i:03d}.mp4"
        if not path.exists():
            subprocess.run(
                [
                    "ffmpeg", "-y",
                    "-f", "lavfi", "-i", f"testsrc=duration=5:size=1920x1080:rate=30",
                    "-f", "lavfi", "-i", f"sine=frequency={440 + i * 100}:duration=5",
                    "-c:v", "libx264", "-preset", "ultrafast",
                    "-c:a", "aac",
                    str(path),
                ],
                capture_output=True,
                check=True,
            )
    yield clips_dir


@pytest.mark.asyncio
async def test_ffmpeg_adapter_renders_video():
    clips_dir = TEST_DIR / "clips"
    output_dir = TEST_DIR / "output"
    output_dir.mkdir(exist_ok=True)

    clips = [
        ClipMetadata(filename=f"clip_{i:03d}.mp4", duration_seconds=5.0, width=1920, height=1080)
        for i in range(3)
    ]
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=10, mood="energetic")
    spec = generate_edit_spec(brief, clips, project_id="test_render")

    adapter = FFmpegAdapter()
    result = await adapter.send_edit(spec, clips_dir, output_dir)

    assert result.status == "completed", f"FFmpeg failed: {result.error}"
    assert result.output_path is not None
    assert result.output_path.exists()


@pytest.mark.asyncio
async def test_ffmpeg_adapter_analyze_output():
    output_dir = TEST_DIR / "output"
    videos = list(output_dir.glob("edit_*.mp4"))
    if not videos:
        pytest.skip("No rendered video available")

    adapter = FFmpegAdapter()
    analysis = await adapter.analyze_output(videos[0])
    assert analysis.actual_duration > 0


@pytest.mark.asyncio
async def test_ffmpeg_adapter_no_assignments():
    adapter = FFmpegAdapter()
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=10, mood="energetic")
    spec = generate_edit_spec(brief, [], project_id="test_empty")

    result = await adapter.send_edit(spec, Path("/tmp"), Path("/tmp"))
    assert result.status == "failed"
