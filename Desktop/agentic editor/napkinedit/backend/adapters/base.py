# napkinedit/backend/adapters/base.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from models.schemas import EditSpec


@dataclass
class JobResult:
    job_id: str
    status: str  # "completed" | "failed"
    output_path: Path | None = None
    error: str | None = None


@dataclass
class AnalysisResult:
    actual_duration: float
    actual_avg_shot_duration: float
    total_cuts: int


class PlatformAdapter(ABC):
    @abstractmethod
    async def send_edit(self, edit_spec: EditSpec, clips_dir: Path, output_dir: Path) -> JobResult:
        ...

    @abstractmethod
    async def analyze_output(self, video_path: Path) -> AnalysisResult:
        ...
