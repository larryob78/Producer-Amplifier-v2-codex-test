# napkinedit/backend/engine/edit_spec.py
from __future__ import annotations

import uuid

from intelligence.decision_trees import select_pacing_curve, select_emotional_arc
from intelligence.query import find_pacing_profile
from intelligence.loader import load_duration_guides
from models.enums import (
    AspectRatio,
    CutType,
    EditingApproach,
    HookType,
    MusicArc,
    NarrativeType,
    PacingCurve,
    CTAType,
    VisualDensity,
    DialoguePresence,
    CaptionDensity,
    ClipRole,
)
from models.schemas import ClipAssignment, ClipMetadata, EditSpec, PacingSection, ProjectBrief


_MOOD_HOOK_MAP: dict[str, HookType] = {
    "energetic": HookType.MONTAGE_BURST,
    "inspired": HookType.EMOTIONAL_PUNCH,
    "surprised": HookType.DISRUPTION,
    "warm": HookType.CHARACTER_INTRO,
    "amused_then_moved": HookType.HUMOR,
    "activated": HookType.VISUAL_SPECTACLE,
    "thoughtful": HookType.SLOW_REVEAL,
}

_PLATFORM_ASPECT: dict[str, AspectRatio] = {
    "tiktok": AspectRatio.AR_9_16,
    "instagram_reels": AspectRatio.AR_9_16,
    "youtube_shorts": AspectRatio.AR_9_16,
    "youtube": AspectRatio.AR_16_9,
    "broadcast_tv": AspectRatio.AR_16_9,
    "cinema": AspectRatio.AR_16_9,
    "facebook": AspectRatio.AR_1_1,
}


def generate_edit_spec(
    brief: ProjectBrief,
    clips: list[ClipMetadata],
    project_id: str | None = None,
) -> EditSpec:
    if project_id is None:
        project_id = f"proj_{uuid.uuid4().hex[:8]}"

    # Stage 1: Decision tree
    pacing_options = select_pacing_curve(brief.goal, brief.platform)
    arc_result = select_emotional_arc(brief.mood)
    pacing_curve_id = pacing_options[0]
    emotional_arc = arc_result["emotional_arc"]

    # Stage 2: Reference matching
    profile = find_pacing_profile(pacing_curve_id)
    asl_progression = profile["asl_progression"] if profile else [2.0, 2.0, 2.0]

    # Stage 3: Knowledge validation
    guide = _find_duration_guide(brief.duration)
    hook_window = _hook_window_for_duration(brief.duration, guide)

    pacing_sections = _build_pacing_sections(brief.duration, asl_progression)
    clip_assignments = _assign_clips(clips, brief.duration, pacing_sections)
    hook_type = _MOOD_HOOK_MAP.get(brief.mood, HookType.VISUAL_SPECTACLE)
    aspect = _PLATFORM_ASPECT.get(brief.platform, AspectRatio.AR_9_16)

    return EditSpec(
        project_id=project_id,
        version=1,
        target_duration=brief.duration,
        aspect_ratios=[aspect],
        chosen_structure=NarrativeType.MONTAGE_DRIVEN,
        hook_strategy=hook_type,
        hook_window_seconds=hook_window,
        pacing_curve=PacingCurve(pacing_curve_id),
        pacing_sections=pacing_sections,
        emotional_arc=emotional_arc,
        music_arc=MusicArc(profile["music_arc_match"][0]) if profile else MusicArc.CRESCENDO,
        editing_approach=EditingApproach.RHYTHMIC_MUSICAL,
        primary_cut_types=[CutType.HARD_CUT],
        visual_density=VisualDensity.MODERATE,
        dialogue_presence=DialoguePresence.NONE,
        caption_density=CaptionDensity.HIGH if brief.platform in ("tiktok", "instagram_reels") else CaptionDensity.MEDIUM,
        cta_type=CTAType.END_CARD_TAGLINE,
        product_reveal_pct=70.0,
        clip_assignments=clip_assignments,
    )


def _find_duration_guide(target_duration: int) -> dict | None:
    guides = load_duration_guides()
    for g in guides:
        low, high = g["duration_range"]
        if low <= target_duration <= high:
            return g
    return min(guides, key=lambda g: abs(g["duration_range"][0] - target_duration), default=None)


def _hook_window_for_duration(target_duration: int, guide: dict | None) -> float:
    if target_duration <= 6:
        return 1.0
    if target_duration <= 15:
        return 2.0
    if target_duration <= 30:
        return 3.0
    return 5.0


def _build_pacing_sections(
    total_duration: int, asl_progression: list[float]
) -> list[PacingSection]:
    n = len(asl_progression)
    section_dur = total_duration / n
    sections = []
    for i, asl in enumerate(asl_progression):
        sections.append(
            PacingSection(
                start=round(i * section_dur, 1),
                end=round((i + 1) * section_dur, 1),
                pace=f"section_{i + 1}",
                asl=asl,
            )
        )
    return sections


def _assign_clips(
    clips: list[ClipMetadata],
    total_duration: int,
    pacing_sections: list[PacingSection],
) -> list[ClipAssignment]:
    if not clips:
        return []

    assignments: list[ClipAssignment] = []
    n_sections = len(pacing_sections)

    roles: list[ClipRole] = [ClipRole.HOOK]
    for _ in range(max(0, n_sections - 3)):
        roles.append(ClipRole.BUILD)
    if n_sections >= 3:
        roles.append(ClipRole.BUILD)
    roles.append(ClipRole.REVEAL)
    roles.append(ClipRole.CTA)

    roles = roles[:n_sections]

    for i, section in enumerate(pacing_sections):
        clip = clips[i % len(clips)]
        role = roles[i] if i < len(roles) else ClipRole.BUILD
        assignments.append(
            ClipAssignment(
                clip=clip.filename,
                role=role,
                time_range=(section.start, section.end),
            )
        )
    return assignments
