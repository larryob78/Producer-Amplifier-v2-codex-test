# NapkinEdit Design Document

**Date**: 2026-02-15
**Status**: Approved
**Version**: 1.0

## Overview

NapkinEdit is an agentic commercial editing engine that encodes the structural intelligence of elite Cannes and D&AD award-winning advertising into a deterministic, auditable workflow. It is a commercial craft engine, not a generic auto-editor.

### Core Capabilities

- Ingests raw footage (AI-generated clips for MVP; phone footage and rushes later)
- Plans edits based on proven commercial structures derived from award-winning ads
- Executes via a platform-agnostic AI editing adapter layer
- Critiques and refines its own output through a scored agentic loop
- Outputs social-first and broadcast-ready versions
- Learns user taste over time

### Constraints

- No training of foundation models
- No unsafe permissions
- No vague outputs
- All outputs structured and logged

---

## Architecture

**Stack**: Next.js 14+ (App Router) frontend + Python FastAPI backend

### Why This Split

- TypeScript/React for what users see (rich timeline UI, interactive controls)
- Python for what the engine does (FFprobe, OpenCV, video analysis, AI orchestration)
- Python is dominant for video/ML tooling; React/Next.js is dominant for rich web UIs

### System Diagram

```
+-----------------------------------------------------------+
|                    WEB UI (Next.js)                        |
|  +----------+ +----------+ +----------+ +--------------+  |
|  | Project  | | Timeline | |  Voice   | |   Export     |  |
|  | Manager  | | Preview  | | Steering | |  Controls    |  |
|  +----------+ +----------+ +----------+ +--------------+  |
+---------------------------+-------------------------------+
                            | REST + WebSocket
+---------------------------+-------------------------------+
|              PYTHON BACKEND (FastAPI)                      |
|                                                           |
|  +----------------------------------------------------+  |
|  |           AGENTIC LOOP ORCHESTRATOR                |  |
|  |   PLAN > EXECUTE > OBSERVE > SCORE > REFINE        |  |
|  +------+----------+----------+----------+-----------+  |
|         |          |          |          |              |
|  +------+---+ +----+----+ +--+---+ +---+------------+ |
|  | Edit Spec| |Platform | |Score | |  Commercial    | |
|  | Engine   | |Adapters | |Engine| |  Intelligence  | |
|  +----------+ +---------+ +------+ +----------------+ |
|                    |                                    |
|         +----------+----------+                        |
|    +----+---+ +----+---+ +---+----+                    |
|    | FFmpeg | | Runway | | Future |                    |
|    |Adapter | |Adapter | |Adapter |                    |
|    +--------+ +--------+ +--------+                    |
|                                                        |
|  +-------------+  +-------------+  +----------------+  |
|  | Taste Memory|  | Export      |  | Footage        |  |
|  | (Profiles)  |  | Engine      |  | Analyzer       |  |
|  +-------------+  +-------------+  +----------------+  |
+----------------------------+---------------------------+
                             |
                  +----------+----------+
                  |   FILE SYSTEM / DB   |
                  |  projects/           |
                  |  commercial_intel/   |
                  |  user_profiles/      |
                  |  exports/            |
                  +---------------------+
```

### Communication

- **REST API**: CRUD operations (projects, intelligence queries, exports)
- **WebSocket**: Real-time progress during agentic loop cycles (score updates, refinement status)
- **File-based storage for MVP**: JSON files for projects, intelligence, profiles. Migrate to SQLite/Postgres later if needed.

---

## Commercial Intelligence Layer

Three tiers of intelligence, powered by the RAG Knowledge Base (CLAUD_OPUS_4_6_RAG_KNOWLEDGE_BASE.md).

### Tier 1: Metadata Schema

The `claud_opus_4_6_rag_v1` schema is the canonical data model for all reference ads. ~60 fields covering:

- Core metadata (title, brand, agency, director, editor, post_house, production_company)
- Format & duration (format_category enum with 10 values, platform_target array)
- 14 hook types (visual_spectacle, question, disruption, character_intro, in_medias_res, mystery, humor, emotional_punch, text_graphic, sound_hook, product_first, slow_reveal, montage_burst, silence)
- Editing metrics (total_cuts, average_shot_duration, shortest/longest shot, variance, cuts_per_minute)
- 11 pacing curves with ASL progressions (slow_build_crescendo, front_loaded, steady_rhythm, wave, staccato_burst, long_take_punctuated, breathing_rhythm, reverse_crescendo, sawtooth, flat_to_explosion, heartbeat)
- 12 music arc types with sync precision levels
- Full audio metadata (dialogue_presence, audio_mix_approach, silence_used, loudness_lufs)
- Product & brand (product_reveal_type with 8 options, brand_presence_percentage, logo_placement)
- 12 CTA types
- 15 emotional arcs
- Visual metadata (density, color_grade_style, color_palette, visual_style, vfx_level)
- 16 narrative types with POV options
- 14 cut types, 10 editing approaches, Eisenstein montage taxonomy
- Industry category, target market region, regional editing style
- 9-dimension craft scoring (editing_precision, pacing_control, sound_integration, storytelling_clarity, emotional_impact, originality, technical_execution, invisible_craft, overall)

### Tier 2: Editing Knowledge Encyclopedia

Domain knowledge the system uses to make decisions (not ad metadata):

- Cut type encyclopedia with usage guidelines, psychology, and award patterns
- Eisenstein's montage taxonomy (metric, rhythmic, tonal, overtonal/intellectual)
- Pacing curve profiles with concrete ASL progressions and recommended arc matches
- Duration-specific pacing guides (6s bumper through 90s+ long form with cut counts and structure)
- Audio/mixing craft (dialogue-first architecture, ducking, stems, LUFS standards)
- Storytelling frameworks (3-act in advertising, non-linear techniques, visual metaphor, John Lewis emotional model)
- Walter Murch's Rule of Six (Emotion 51%, Story 23%, Rhythm 10%, Eye-trace 7%, 2D 5%, 3D 4%)
- Dmytryk's Seven Rules of cutting
- Kuleshov Effect application
- Regional editing styles (American bold, British understated, French artistic, German precision, Brazilian inventive, Japanese minimal, Scandinavian clean)
- Color grading emotional psychology

### Tier 3: Case Studies + Decision Trees

- Fully tagged Grand Prix winners as reference patterns (Orange WoMen's Football, Hornbach Square Meter, Always Like a Girl, etc.)
- Decision trees for:
  - Pacing curve selection (goal -> recommended curve)
  - Emotional arc selection (desired viewer feeling -> arc + pacing match)
  - Narrative type selection (content type -> narrative structure)

### Storage Structure

```
commercial_intelligence/
  schema/
    rag_v1_schema.json              # Full metadata schema definition
  references/
    seed_ads.json                   # 18 seed ads from napkinedit_rag_top_ads.json
    enriched_ads.json               # Seed ads enriched to full schema via Claude API
    case_studies.json               # Grand Prix winners with full tags (from RAG KB Part 9)
  knowledge/
    cut_types.json                  # Encyclopedia of 14 cut types
    montage_taxonomy.json           # Eisenstein's 4 montage types
    pacing_profiles.json            # 11 pacing curves with ASL progressions
    duration_guides.json            # Duration-specific cutting guides
    music_arcs.json                 # 12 music arc profiles
    audio_craft.json                # Mixing standards, loudness, sound design
    storytelling_frameworks.json    # 3-act, non-linear, metaphor, etc.
    editing_theory.json             # Murch Rule of Six, Dmytryk, Kuleshov
    regional_styles.json            # 7 regional editing profiles
    color_psychology.json           # Color grading emotional psychology
  decision_trees/
    pacing_selector.json            # Goal -> pacing curve
    emotional_arc_selector.json     # Desired feeling -> arc + match
    narrative_selector.json         # Content type -> narrative structure
  indices/
    hook_patterns.json              # Auto-generated clusters from enriched refs
    pacing_clusters.json
    structure_patterns.json
```

### Ingestion Process

1. Seed data loaded from napkinedit_rag_top_ads.json (18 ads with basic metadata)
2. Additional RAG files loaded as they become available
3. Claude API enriches each ad to full schema (filling in hook_type, pacing, metrics, etc.)
4. Human review via Web UI to override/correct enriched fields
5. Derived indices auto-generated from the full enriched dataset

### Retrieval

Structured metadata search over ~40 records (no vector DB needed):
- By narrative type, duration, hook type, emotional arc, platform
- Composite queries for multi-dimensional matching
- Simple filtering + weighted scoring

---

## Edit Spec Engine

### Footage Analysis (MVP: AI-generated clips)

For each uploaded clip:
- **FFprobe**: duration, resolution, codec, frame rate
- **OpenCV**: shot boundaries (multi-shot clips), average motion, color palette extraction
- **Scene classification**: rough categorization (product shot, person, landscape, text/graphic, action, etc.)

### EditSpec Generation

Three-stage process:

**Stage 1 — Decision Tree**: Map user brief (goal, platform, duration, mood) to recommended pacing_curve, emotional_arc, and narrative_type using decision_trees/.

**Stage 2 — Reference Matching**: Find closest matching award-winning ads from enriched_ads.json as templates. Pull their specific parameters as starting points.

**Stage 3 — Knowledge Validation**: Validate generated spec against craft principles from knowledge/ (Murch's Rule of Six, duration-specific guides, loudness standards, regional style expectations).

### EditSpec Schema

```json
{
  "project_id": "string",
  "version": "integer",
  "target_duration": "integer (seconds)",
  "aspect_ratios": ["9:16"],
  "chosen_structure": "string (narrative_type enum)",
  "reference_ads": ["string (ad IDs)"],
  "hook_strategy": "string (hook_type enum)",
  "hook_window_seconds": "float",
  "pacing_curve": "string (pacing_curve enum)",
  "pacing_sections": [{"start": "float", "end": "float", "pace": "string", "asl": "float"}],
  "product_reveal_pct": "float",
  "product_reveal_type": "string (product_reveal_type enum)",
  "cta_type": "string (cta_type enum)",
  "music_arc": "string (music_arc enum)",
  "music_sync_precision": "string (enum)",
  "emotional_arc": "string (emotional_arc enum)",
  "caption_density": "string (low/medium/high)",
  "pattern_interrupt_rate": "string",
  "editing_approach": "string (editing_approach enum)",
  "primary_cut_types": ["string (cut_type enum)"],
  "visual_density": "string (visual_density enum)",
  "color_grade_style": "string (color_grade_style enum)",
  "dialogue_presence": "string (dialogue_presence enum)",
  "clip_assignments": [
    {
      "clip": "string (filename)",
      "role": "string (hook/build/reveal/cta/transition)",
      "time_range": ["float", "float"]
    }
  ]
}
```

---

## Agentic Loop

### Flow

```
PLAN
  Generate EditSpec from footage + intelligence + user brief
  |
EXECUTE
  Send EditSpec to Platform Adapter
  Adapter returns: rendered video or EDL
  |
OBSERVE
  Analyze output against EditSpec targets:
  - Actual hook time vs target
  - Actual avg shot duration vs target
  - Product screen time %
  - Duration compliance (+/- 2s tolerance)
  - CTA readability
  |
SCORE
  9-dimension craft scoring (from RAG schema):
  - editing_precision (0-10)
  - pacing_control (0-10)
  - sound_integration (0-10)
  - storytelling_clarity (0-10)
  - emotional_impact (0-10)
  - originality (0-10)
  - technical_execution (0-10)
  - invisible_craft (0-10)
  - overall (0-10) — weighted composite
  |
REFINE (if overall < 8.2 out of 10)
  Identify weakest dimensions
  Adjust EditSpec parameters
  Log delta in manifest.json
  |
LOOP (max 3 refinements)
```

### Manifest (Audit Trail)

Every project stores a manifest.json:

```json
{
  "project_id": "string",
  "created": "ISO datetime",
  "brief": { "goal": "string", "platform": "string", "duration": "int", "mood": "string" },
  "iterations": [
    {
      "version": 1,
      "edit_spec": {},
      "craft_score": {
        "editing_precision": 7,
        "pacing_control": 8,
        "sound_integration": 6,
        "storytelling_clarity": 7,
        "emotional_impact": 5,
        "originality": 6,
        "technical_execution": 8,
        "invisible_craft": 7,
        "overall": 6.8
      },
      "refinement_notes": "Emotional impact low — shifting emotional_arc from steady to crescendo"
    }
  ],
  "final_version": 2,
  "exported": true
}
```

---

## Platform Adapters

Abstract base class pattern. Each editing backend implements:

```python
class PlatformAdapter(ABC):
    @abstractmethod
    async def send_edit(self, edit_spec: EditSpec) -> JobResult: ...

    @abstractmethod
    async def get_result(self, job_id: str) -> VideoResult: ...

    @abstractmethod
    async def analyze_output(self, video_path: str) -> AnalysisResult: ...
```

### MVP: FFmpeg Adapter

Deterministic editing of existing footage:
- Reads clip_assignments from EditSpec
- Builds FFmpeg filter graphs for trimming, concatenation, transitions
- Applies aspect ratio reframing via crop/pad filters
- Outputs rendered video files

### Future: Runway Adapter, Kling Adapter, etc.

Same interface, different execution backend.

---

## Social-First Logic

### Safe Zone Templates

**9:16 (Default — TikTok/Reels/Shorts)**
- Top 15%: Caption zone
- Center 60%: Subject zone (primary subject must stay here)
- Bottom 15%: Logo/CTA safe area

**16:9 (YouTube/Broadcast)**
- Wider breathing room, lower caption density
- Full-width subject zone

**1:1 (Instagram Feed)**
- Top 10%: Caption zone
- Center 70%: Subject zone
- Bottom 10%: Logo zone

### Reframe Engine

Keeps primary subject centered within safe zone via:
- Center-of-mass detection per frame (OpenCV)
- Crop + letterbox/pillarbox as needed
- For AI-generated clips (MVP): clips are typically well-framed, simpler reframing

---

## Voice Steering

Natural language commands map to EditSpec parameter mutations:

| Command | Mutation |
|---|---|
| "Stronger hook" | hook_strategy -> higher intensity archetype, hook_window -= 1s |
| "Make it tighter" | average_shot_duration *= 0.85 |
| "More product earlier" | product_reveal_pct -= 15 |
| "More cinematic" | pattern_interrupt_rate -> "low", average_shot_duration *= 1.2 |
| "More energy" | pacing_curve -> compress values, visual_density += 1 |
| "Longer ending" | Extend CTA time range by 3s |

Implementation: Claude API parses natural language -> returns JSON patch -> applied to current EditSpec -> triggers new agentic loop cycle.

---

## Taste Memory

### User Profile Schema

```json
{
  "user_id": "string",
  "total_projects": "integer",
  "preferences": {
    "preferred_hook_type": "string (most-exported hook type)",
    "avg_preferred_shot_duration": "float (mean of exported versions)",
    "preferred_cta_type": "string (most-selected)",
    "caption_density_preference": "string (mode)",
    "preferred_structures": ["string (narrative_type enums)"],
    "preferred_music_arc": "string",
    "preferred_pacing_curve": "string",
    "preferred_emotional_arc": "string",
    "preferred_editing_approach": "string"
  },
  "history": [
    {
      "project_id": "string",
      "exported_version": "integer",
      "discarded_versions": ["integer"],
      "manual_adjustments": ["string"]
    }
  ]
}
```

### Learning Logic

After each export, update rolling preferences weighting recent projects more heavily. Future EditSpec generation starts with user's preferred defaults.

---

## Export Engine

### Outputs Per Project

| Output | Description |
|---|---|
| preview_draft.mp4 | Quick render for review (lower quality, fast) |
| final_burned.mp4 | Final with burned-in captions |
| final_clean.mp4 | Final without captions (broadcast/overlay) |
| endcard_a.mp4 | End card variant A (logo + tagline) |
| endcard_b.mp4 | End card variant B (logo + CTA + URL) |
| 9x16/ | Vertical versions of all above |
| 16x9/ | Horizontal versions (if requested) |
| 1x1/ | Square versions (if requested) |
| version_report.json | Full audit: craft scores, iterations, spec, timing |

### Loudness Compliance

Per RAG KB Part 4.4, exports auto-target:
- Broadcast TV: -24 LKFS (US) / -23 LUFS (EU)
- YouTube/Instagram/TikTok: -14 LUFS
- Facebook: -16 LUFS

---

## File Tree

```
napkinedit/
  frontend/                         # Next.js app
    app/
      page.tsx                      # Dashboard — list projects
      project/[id]/
        page.tsx                    # Project workspace
        export/page.tsx             # Export controls
      api/                          # BFF routes proxying to backend
    components/
      Timeline.tsx                  # Visual timeline preview
      VoiceSteering.tsx             # Voice command input
      ScoreCard.tsx                 # Craft score display
      ExportPanel.tsx               # Export format selector
    package.json

  backend/                          # Python FastAPI
    main.py                         # FastAPI app entry
    routers/
      projects.py                   # CRUD for projects
      edit.py                       # Trigger edit, get status
      intelligence.py               # Query commercial intelligence
      export.py                     # Export controls
    engine/
      orchestrator.py               # Agentic loop controller
      edit_spec.py                  # EditSpec generation (3-stage)
      scorer.py                     # 9-dimension craft scoring
      refiner.py                    # Parameter adjustment logic
    adapters/
      base.py                       # PlatformAdapter ABC
      ffmpeg_adapter.py             # FFmpeg deterministic editing
      runway_adapter.py             # (Future) Runway API adapter
    analysis/
      footage.py                    # FFprobe + OpenCV analysis
      scene_classifier.py           # Clip content classification
    intelligence/
      loader.py                     # Load + merge RAG files
      enricher.py                   # Claude API enrichment to full schema
      query.py                      # Structured query over references
      decision_trees.py             # Pacing/arc/narrative selection
      knowledge.py                  # Access editing knowledge encyclopedia
    taste/
      profile.py                    # User profile management
      learner.py                    # Preference learning logic
    social/
      reframe.py                    # Aspect ratio reframing
      safe_zones.py                 # Safe zone templates
    requirements.txt

  commercial_intelligence/          # Reference data (see Intelligence Layer section)
    schema/
    references/
    knowledge/
    decision_trees/
    indices/

  data/                             # Runtime data
    projects/
      proj_{id}/
        clips/                      # Uploaded footage
        edit_spec.json
        manifest.json
        exports/
    user_profiles/

  docs/
    plans/

  CLAUD_OPUS_4_6_RAG_KNOWLEDGE_BASE.md   # Source RAG knowledge base
  napkinedit_rag_top_ads.json             # Seed reference ads
```

---

## MVP Roadmap

### Phase 1 — Foundation (Weeks 1-2)

- Project scaffolding (Next.js + FastAPI)
- Commercial Intelligence loader: parse RAG KB into structured JSON files
- Enricher: use Claude API to fill 18 seed ads to full schema
- Footage Analyzer (FFprobe + basic OpenCV for AI-generated clips)
- EditSpec generation (3-stage: decision tree -> reference match -> knowledge validation)
- FFmpeg Adapter (deterministic cuts based on EditSpec)
- Basic Web UI: upload clips, see generated EditSpec, trigger edit, preview result

### Phase 2 — Agentic Loop (Weeks 3-4)

- 9-dimension craft scoring engine
- Refinement logic (identify weak dimensions, adjust parameters, re-run)
- Manifest/audit trail
- Web UI: show craft scores, iteration history, version comparison

### Phase 3 — Intelligence & Steering (Weeks 5-6)

- Voice steering (natural language -> EditSpec mutations via Claude API)
- Taste Memory (track exports, learn preferences, adjust defaults)
- Social-first reframing (9:16, 16:9, 1:1 safe zones)
- Export engine (all variants + version report + loudness compliance)

### Phase 4 — Platform Expansion (Weeks 7+)

- Additional platform adapters (Runway, Kling, etc.)
- Advanced footage analysis (Whisper for dialogue, deeper scene classification)
- Phone footage + professional rushes support
- Multiple users / team features
- XML round-trip for manual trim tracking

---

## Acceptance Tests

1. Upload 5 AI-generated clips -> system generates EditSpec matching a known pacing curve
2. FFmpeg Adapter renders a 30-second edit that matches EditSpec timing within +/- 2s
3. Scoring engine produces 9-dimension craft scores for rendered output
4. Agentic loop runs 2+ iterations when initial score < 8.2, improving score each time
5. Voice command "make it tighter" reduces average shot duration by ~15%
6. Export engine produces all variants (burned captions, clean, endcards, 9:16)
7. Taste Memory updates user profile after export
8. Decision trees correctly map brief inputs to expected pacing/arc/narrative selections
