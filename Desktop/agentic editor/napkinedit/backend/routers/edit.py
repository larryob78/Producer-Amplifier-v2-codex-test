# napkinedit/backend/routers/edit.py
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from adapters.ffmpeg_adapter import FFmpegAdapter
from engine.edit_spec import generate_edit_spec
from analysis.footage import analyze_clip
from models.schemas import EditSpec, ProjectBrief

router = APIRouter(prefix="/edit", tags=["edit"])

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "projects"


@router.post("/{project_id}/generate-spec", response_model=EditSpec)
async def generate_spec(project_id: str):
    proj_dir = DATA_DIR / project_id
    manifest_path = proj_dir / "manifest.json"
    if not manifest_path.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    manifest_data = json.loads(manifest_path.read_text())
    brief = ProjectBrief(**manifest_data["brief"])

    clips_dir = proj_dir / "clips"
    clips = [analyze_clip(p) for p in sorted(clips_dir.glob("*.mp4"))]
    if not clips:
        raise HTTPException(status_code=400, detail="No clips uploaded")

    spec = generate_edit_spec(brief, clips, project_id=project_id)
    (proj_dir / "edit_spec.json").write_text(spec.model_dump_json(indent=2))
    return spec


@router.post("/{project_id}/render")
async def render_edit(project_id: str):
    proj_dir = DATA_DIR / project_id
    spec_path = proj_dir / "edit_spec.json"
    if not spec_path.exists():
        raise HTTPException(status_code=400, detail="Generate EditSpec first")

    spec = EditSpec.model_validate_json(spec_path.read_text())
    adapter = FFmpegAdapter()
    result = await adapter.send_edit(spec, proj_dir / "clips", proj_dir / "exports")

    if result.status == "failed":
        raise HTTPException(status_code=500, detail=result.error)

    return {
        "job_id": result.job_id,
        "status": result.status,
        "output_path": str(result.output_path) if result.output_path else None,
    }
