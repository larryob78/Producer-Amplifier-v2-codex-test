# napkinedit/backend/adapters/ffmpeg_adapter.py
from __future__ import annotations

import json
import subprocess
import uuid
from pathlib import Path

from adapters.base import AnalysisResult, JobResult, PlatformAdapter
from models.schemas import EditSpec


class FFmpegAdapter(PlatformAdapter):
    async def send_edit(
        self, edit_spec: EditSpec, clips_dir: Path, output_dir: Path
    ) -> JobResult:
        job_id = uuid.uuid4().hex[:8]
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"edit_{job_id}.mp4"

        if not edit_spec.clip_assignments:
            return JobResult(job_id=job_id, status="failed", error="No clip assignments")

        try:
            filter_parts, inputs = self._build_filter_graph(edit_spec, clips_dir)
            if not inputs:
                return JobResult(job_id=job_id, status="failed", error="No valid clips found")
            cmd = self._build_command(inputs, filter_parts, output_path, edit_spec)
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            return JobResult(job_id=job_id, status="completed", output_path=output_path)
        except subprocess.CalledProcessError as e:
            return JobResult(job_id=job_id, status="failed", error=e.stderr[:500])

    async def analyze_output(self, video_path: Path) -> AnalysisResult:
        probe = self._ffprobe(video_path)
        duration = float(probe["format"].get("duration", 0))
        return AnalysisResult(
            actual_duration=round(duration, 2),
            actual_avg_shot_duration=0.0,
            total_cuts=0,
        )

    def _build_filter_graph(
        self, edit_spec: EditSpec, clips_dir: Path
    ) -> tuple[list[str], list[str]]:
        inputs: list[str] = []
        filter_segments: list[str] = []
        concat_inputs: list[str] = []

        for i, assignment in enumerate(edit_spec.clip_assignments):
            clip_path = clips_dir / assignment.clip
            if not clip_path.exists():
                available = list(clips_dir.glob("*.mp4"))
                if available:
                    clip_path = available[i % len(available)]
                else:
                    continue

            inputs.extend(["-i", str(clip_path)])

            start = assignment.time_range[0]
            end = assignment.time_range[1]
            segment_dur = end - start

            filter_segments.append(
                f"[{i}:v]trim=0:{segment_dur},setpts=PTS-STARTPTS,"
                f"scale=1080:1920:force_original_aspect_ratio=decrease,"
                f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black[v{i}]"
            )
            filter_segments.append(
                f"[{i}:a]atrim=0:{segment_dur},asetpts=PTS-STARTPTS[a{i}]"
            )
            concat_inputs.append(f"[v{i}][a{i}]")

        n = len(concat_inputs)
        if n == 0:
            return [], []

        concat_filter = "".join(concat_inputs) + f"concat=n={n}:v=1:a=1[outv][outa]"
        filter_segments.append(concat_filter)

        return filter_segments, inputs

    def _build_command(
        self,
        inputs: list[str],
        filter_parts: list[str],
        output_path: Path,
        edit_spec: EditSpec,
    ) -> list[str]:
        filter_complex = ";".join(filter_parts)
        cmd = [
            "ffmpeg", "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", "[outv]",
            "-map", "[outa]",
            "-c:v", "libx264", "-preset", "ultrafast",
            "-c:a", "aac",
            "-t", str(edit_spec.target_duration),
            str(output_path),
        ]
        return cmd

    def _ffprobe(self, path: Path) -> dict:
        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            str(path),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
