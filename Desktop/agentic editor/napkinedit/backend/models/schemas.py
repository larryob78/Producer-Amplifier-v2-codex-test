# napkinedit/backend/models/schemas.py
from __future__ import annotations

from pydantic import BaseModel, Field

from models.enums import (
    AspectRatio,
    CaptionDensity,
    ClipRole,
    ColorGradeStyle,
    CTAType,
    CutType,
    DialoguePresence,
    EditingApproach,
    EmotionalArc,
    HookType,
    MusicArc,
    MusicSyncPrecision,
    NarrativeType,
    PacingCurve,
    ProductRevealType,
    VisualDensity,
)


class PacingSection(BaseModel):
    start: float
    end: float
    pace: str
    asl: float


class ClipAssignment(BaseModel):
    clip: str
    role: ClipRole
    time_range: tuple[float, float]


class EditSpec(BaseModel):
    project_id: str
    version: int = 1
    target_duration: int
    aspect_ratios: list[AspectRatio] = [AspectRatio.AR_9_16]
    chosen_structure: NarrativeType
    reference_ads: list[str] = []
    hook_strategy: HookType
    hook_window_seconds: float = 3.0
    pacing_curve: PacingCurve
    pacing_sections: list[PacingSection] = []
    product_reveal_pct: float = 70.0
    product_reveal_type: ProductRevealType = ProductRevealType.END_CARD_ONLY
    cta_type: CTAType = CTAType.END_CARD_TAGLINE
    music_arc: MusicArc = MusicArc.CRESCENDO
    music_sync_precision: MusicSyncPrecision = MusicSyncPrecision.LOOSE_FEEL
    emotional_arc: EmotionalArc = EmotionalArc.INSPIRATION_CRESCENDO
    caption_density: CaptionDensity = CaptionDensity.MEDIUM
    pattern_interrupt_rate: str = "medium"
    editing_approach: EditingApproach = EditingApproach.INVISIBLE_CONTINUITY
    primary_cut_types: list[CutType] = [CutType.HARD_CUT]
    visual_density: VisualDensity = VisualDensity.MODERATE
    color_grade_style: ColorGradeStyle = ColorGradeStyle.NATURAL
    dialogue_presence: DialoguePresence = DialoguePresence.NONE
    clip_assignments: list[ClipAssignment] = []


class CraftScore(BaseModel):
    editing_precision: float = Field(ge=0, le=10)
    pacing_control: float = Field(ge=0, le=10)
    sound_integration: float = Field(ge=0, le=10)
    storytelling_clarity: float = Field(ge=0, le=10)
    emotional_impact: float = Field(ge=0, le=10)
    originality: float = Field(ge=0, le=10)
    technical_execution: float = Field(ge=0, le=10)
    invisible_craft: float = Field(ge=0, le=10)
    overall: float = Field(ge=0, le=10)


class ProjectBrief(BaseModel):
    goal: str = "grab_attention"
    platform: str = "tiktok"
    duration: int = 30
    mood: str = "energetic"


class Iteration(BaseModel):
    version: int
    edit_spec: EditSpec
    craft_score: CraftScore | None = None
    refinement_notes: str | None = None


class Manifest(BaseModel):
    project_id: str
    created: str
    brief: ProjectBrief
    iterations: list[Iteration] = []
    final_version: int | None = None
    exported: bool = False


class ClipMetadata(BaseModel):
    filename: str
    duration_seconds: float
    width: int
    height: int
    codec: str = ""
    frame_rate: float = 0.0
    avg_motion: float = 0.0
    dominant_colors: list[str] = []
    scene_type: str = "unknown"


class ProjectCreate(BaseModel):
    name: str
    brief: ProjectBrief


class ProjectSummary(BaseModel):
    id: str
    name: str
    brief: ProjectBrief
    created: str
    status: str = "new"
    clip_count: int = 0
