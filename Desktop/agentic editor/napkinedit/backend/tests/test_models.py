# napkinedit/backend/tests/test_models.py
from models.enums import HookType, PacingCurve, NarrativeType
from models.schemas import EditSpec, CraftScore, ClipAssignment, ClipMetadata


def test_edit_spec_defaults():
    spec = EditSpec(
        project_id="test",
        target_duration=30,
        chosen_structure=NarrativeType.MONTAGE_DRIVEN,
        hook_strategy=HookType.VISUAL_SPECTACLE,
        pacing_curve=PacingCurve.FRONT_LOADED,
    )
    assert spec.version == 1
    assert spec.target_duration == 30
    assert spec.hook_window_seconds == 3.0


def test_craft_score_bounds():
    score = CraftScore(
        editing_precision=8.5,
        pacing_control=7.0,
        sound_integration=6.5,
        storytelling_clarity=9.0,
        emotional_impact=7.5,
        originality=8.0,
        technical_execution=7.0,
        invisible_craft=8.5,
        overall=7.8,
    )
    assert score.overall == 7.8


def test_clip_metadata():
    meta = ClipMetadata(
        filename="clip_001.mp4",
        duration_seconds=5.2,
        width=1920,
        height=1080,
    )
    assert meta.scene_type == "unknown"


def test_clip_assignment():
    ca = ClipAssignment(clip="clip_001.mp4", role="hook", time_range=(0.0, 3.0))
    assert ca.role == "hook"
    assert ca.time_range == (0.0, 3.0)
