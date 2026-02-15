# napkinedit/backend/tests/test_edit_spec.py
from engine.edit_spec import generate_edit_spec
from models.schemas import ClipMetadata, ProjectBrief


def _make_clips(n: int = 5) -> list[ClipMetadata]:
    return [
        ClipMetadata(
            filename=f"clip_{i:03d}.mp4",
            duration_seconds=5.0 + i,
            width=1920,
            height=1080,
        )
        for i in range(n)
    ]


def test_generate_edit_spec_30s_tiktok():
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=30, mood="energetic")
    clips = _make_clips(5)
    spec = generate_edit_spec(brief, clips, project_id="test_001")

    assert spec.project_id == "test_001"
    assert spec.target_duration == 30
    assert spec.pacing_curve == "front_loaded"
    assert spec.hook_strategy == "montage_burst"
    assert "9:16" in spec.aspect_ratios
    assert spec.caption_density == "high"
    assert len(spec.pacing_sections) > 0
    assert len(spec.clip_assignments) > 0


def test_generate_edit_spec_60s_youtube():
    brief = ProjectBrief(goal="tell_emotional_story", platform="youtube", duration=60, mood="inspired")
    clips = _make_clips(5)
    spec = generate_edit_spec(brief, clips, project_id="test_002")

    assert spec.target_duration == 60
    assert spec.pacing_curve == "slow_build_crescendo"
    assert spec.emotional_arc == "inspiration_crescendo"
    assert "16:9" in spec.aspect_ratios


def test_pacing_sections_cover_full_duration():
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=30, mood="energetic")
    clips = _make_clips(5)
    spec = generate_edit_spec(brief, clips)

    first = spec.pacing_sections[0]
    last = spec.pacing_sections[-1]
    assert first.start == 0.0
    assert last.end == 30.0


def test_clip_assignments_have_hook():
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=30, mood="energetic")
    clips = _make_clips(5)
    spec = generate_edit_spec(brief, clips)

    roles = [ca.role for ca in spec.clip_assignments]
    assert "hook" in roles


def test_no_clips_returns_empty_assignments():
    brief = ProjectBrief(goal="grab_attention", platform="tiktok", duration=30, mood="energetic")
    spec = generate_edit_spec(brief, [], project_id="test_empty")
    assert spec.clip_assignments == []
