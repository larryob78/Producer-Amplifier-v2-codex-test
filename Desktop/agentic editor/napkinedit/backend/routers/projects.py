# napkinedit/backend/routers/projects.py
from __future__ import annotations

import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from analysis.footage import analyze_clip
from models.schemas import ClipMetadata, Manifest, ProjectBrief, ProjectCreate, ProjectSummary

router = APIRouter(prefix="/projects", tags=["projects"])

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "projects"


def _project_dir(project_id: str) -> Path:
    return DATA_DIR / project_id


@router.post("/", response_model=ProjectSummary)
async def create_project(body: ProjectCreate):
    project_id = f"proj_{uuid.uuid4().hex[:8]}"
    proj_dir = _project_dir(project_id)
    proj_dir.mkdir(parents=True, exist_ok=True)
    (proj_dir / "clips").mkdir(exist_ok=True)
    (proj_dir / "exports").mkdir(exist_ok=True)

    manifest = Manifest(
        project_id=project_id,
        created=datetime.now(timezone.utc).isoformat(),
        brief=body.brief,
    )
    (proj_dir / "manifest.json").write_text(manifest.model_dump_json(indent=2))

    return ProjectSummary(
        id=project_id,
        name=body.name,
        brief=body.brief,
        created=manifest.created,
    )


@router.get("/", response_model=list[ProjectSummary])
async def list_projects():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    projects = []
    for d in sorted(DATA_DIR.iterdir()):
        manifest_path = d / "manifest.json"
        if manifest_path.exists():
            data = json.loads(manifest_path.read_text())
            clip_count = len(list((d / "clips").glob("*.mp4"))) if (d / "clips").exists() else 0
            projects.append(
                ProjectSummary(
                    id=data["project_id"],
                    name=data.get("name", data["project_id"]),
                    brief=ProjectBrief(**data["brief"]),
                    created=data["created"],
                    status="has_clips" if clip_count > 0 else "new",
                    clip_count=clip_count,
                )
            )
    return projects


@router.post("/{project_id}/clips", response_model=ClipMetadata)
async def upload_clip(project_id: str, file: UploadFile):
    proj_dir = _project_dir(project_id)
    if not proj_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    clips_dir = proj_dir / "clips"
    clip_path = clips_dir / file.filename
    with open(clip_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return analyze_clip(clip_path)


@router.get("/{project_id}/clips", response_model=list[ClipMetadata])
async def list_clips(project_id: str):
    clips_dir = _project_dir(project_id) / "clips"
    if not clips_dir.exists():
        raise HTTPException(status_code=404, detail="Project not found")

    results = []
    for clip_path in sorted(clips_dir.glob("*.mp4")):
        results.append(analyze_clip(clip_path))
    return results
