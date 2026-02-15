# napkinedit/backend/models/enums.py
try:
    from enum import StrEnum
except ImportError:  # Python < 3.11
    from enum import Enum

    class StrEnum(str, Enum):
        pass


class HookType(StrEnum):
    VISUAL_SPECTACLE = "visual_spectacle"
    QUESTION = "question"
    DISRUPTION = "disruption"
    CHARACTER_INTRO = "character_intro"
    IN_MEDIAS_RES = "in_medias_res"
    MYSTERY = "mystery"
    HUMOR = "humor"
    EMOTIONAL_PUNCH = "emotional_punch"
    TEXT_GRAPHIC = "text_graphic"
    SOUND_HOOK = "sound_hook"
    PRODUCT_FIRST = "product_first"
    SLOW_REVEAL = "slow_reveal"
    MONTAGE_BURST = "montage_burst"
    SILENCE = "silence"


class PacingCurve(StrEnum):
    SLOW_BUILD_CRESCENDO = "slow_build_crescendo"
    FRONT_LOADED = "front_loaded"
    STEADY_RHYTHM = "steady_rhythm"
    WAVE = "wave"
    STACCATO_BURST = "staccato_burst"
    LONG_TAKE_PUNCTUATED = "long_take_punctuated"
    BREATHING_RHYTHM = "breathing_rhythm"
    REVERSE_CRESCENDO = "reverse_crescendo"
    SAWTOOTH = "sawtooth"
    FLAT_TO_EXPLOSION = "flat_to_explosion"
    HEARTBEAT = "heartbeat"


class MusicArc(StrEnum):
    CRESCENDO = "crescendo"
    VERSE_CHORUS = "verse_chorus"
    UNDERSCORE_SWELL = "underscore_swell"
    STINGER_PUNCTUATED = "stinger_punctuated"
    NEEDLE_DROP = "needle_drop"
    SILENCE_TO_MUSIC = "silence_to_music"
    MUSIC_TO_SILENCE = "music_to_silence"
    EVOLVING_TEXTURE = "evolving_texture"
    RHYTHMIC_BACKBONE = "rhythmic_backbone"
    NO_MUSIC = "no_music"
    DUAL_ARC = "dual_arc"
    DECONSTRUCTED = "deconstructed"


class EmotionalArc(StrEnum):
    JOY_BUILD = "joy_build"
    TENSION_RELEASE = "tension_release"
    EMPATHY_JOURNEY = "empathy_journey"
    SURPRISE_REFRAME = "surprise_reframe"
    NOSTALGIA_WARMTH = "nostalgia_warmth"
    HUMOR_TO_HEART = "humor_to_heart"
    INSPIRATION_CRESCENDO = "inspiration_crescendo"
    MELANCHOLY_TO_HOPE = "melancholy_to_hope"
    SUSTAINED_AWE = "sustained_awe"
    DISCOMFORT_TO_UNDERSTANDING = "discomfort_to_understanding"
    ANGER_TO_ACTION = "anger_to_action"
    FLAT_AFFECT = "flat_affect"
    FEAR_TO_RELIEF = "fear_to_relief"
    BITTERSWEET = "bittersweet"
    DEFIANCE = "defiance"


class NarrativeType(StrEnum):
    THREE_ACT_LINEAR = "three_act_linear"
    NON_LINEAR = "non_linear"
    REVERSE_CHRONOLOGY = "reverse_chronology"
    PARALLEL_NARRATIVES = "parallel_narratives"
    VIGNETTE_ANTHOLOGY = "vignette_anthology"
    SINGLE_CONTINUOUS = "single_continuous"
    MONTAGE_DRIVEN = "montage_driven"
    TESTIMONY_INTERVIEW = "testimony_interview"
    DAY_IN_THE_LIFE = "day_in_the_life"
    BEFORE_AFTER = "before_after"
    PROBLEM_SOLUTION = "problem_solution"
    HERO_JOURNEY_COMPRESSED = "hero_journey_compressed"
    TWIST_REVEAL = "twist_reveal"
    SLICE_OF_LIFE = "slice_of_life"
    ABSTRACT_ASSOCIATIVE = "abstract_associative"
    COUNTDOWN_URGENCY = "countdown_urgency"
    LETTER_ADDRESS = "letter_address"


class EditingApproach(StrEnum):
    INVISIBLE_CONTINUITY = "invisible_continuity"
    RHYTHMIC_MUSICAL = "rhythmic_musical"
    MONTAGE_ASSOCIATIVE = "montage_associative"
    PARALLEL_CROSSCUT = "parallel_crosscut"
    LONG_TAKE_MINIMAL = "long_take_minimal"
    JUMP_CUT_DYNAMIC = "jump_cut_dynamic"
    MATCH_CUT_POETIC = "match_cut_poetic"
    DOCUMENTARY_OBSERVATIONAL = "documentary_observational"
    VFX_INTEGRATED = "vfx_integrated"
    HYBRID_MIXED = "hybrid_mixed"


class CutType(StrEnum):
    HARD_CUT = "hard_cut"
    J_CUT = "j_cut"
    L_CUT = "l_cut"
    MATCH_CUT = "match_cut"
    JUMP_CUT = "jump_cut"
    CROSS_DISSOLVE = "cross_dissolve"
    FADE_BLACK = "fade_black"
    WHIP_PAN = "whip_pan"
    MORPH_CUT = "morph_cut"
    SMASH_CUT = "smash_cut"
    INVISIBLE_CUT = "invisible_cut"
    WIPE = "wipe"
    IRIS = "iris"
    SPLIT_SCREEN = "split_screen"


class FormatCategory(StrEnum):
    TVC_15 = "TVC_15"
    TVC_30 = "TVC_30"
    TVC_60 = "TVC_60"
    TVC_90 = "TVC_90"
    LONG_FORM_120_PLUS = "long_form_120_plus"
    ONLINE_FILM = "online_film"
    SOCIAL_SHORT = "social_short"
    PRE_ROLL = "pre_roll"
    BUMPER_6 = "bumper_6"
    CINEMA = "cinema"


class AspectRatio(StrEnum):
    AR_16_9 = "16:9"
    AR_9_16 = "9:16"
    AR_4_5 = "4:5"
    AR_1_1 = "1:1"
    AR_2_39_1 = "2.39:1"
    AR_2_1 = "2:1"
    AR_4_3 = "4:3"


class ProductRevealType(StrEnum):
    IMMEDIATE = "immediate"
    GRADUAL = "gradual"
    TWIST_REVEAL = "twist_reveal"
    END_CARD_ONLY = "end_card_only"
    INTEGRATED_THROUGHOUT = "integrated_throughout"
    PROBLEM_SOLUTION = "problem_solution"
    HERO_MOMENT = "hero_moment"
    AMBIENT_PRESENCE = "ambient_presence"


class CTAType(StrEnum):
    NONE = "none"
    END_CARD_URL = "end_card_url"
    END_CARD_TAGLINE = "end_card_tagline"
    VERBAL_CTA = "verbal_cta"
    TEXT_OVERLAY = "text_overlay"
    QR_CODE = "qr_code"
    SOCIAL_HANDLE = "social_handle"
    HASHTAG = "hashtag"
    APP_DOWNLOAD = "app_download"
    EMOTIONAL_CTA = "emotional_cta"
    DUAL_CTA = "dual_cta"
    INTERACTIVE = "interactive"


class VisualDensity(StrEnum):
    MINIMAL = "minimal"
    SPARSE = "sparse"
    MODERATE = "moderate"
    DENSE = "dense"
    HYPER_DENSE = "hyper_dense"


class DialoguePresence(StrEnum):
    NONE = "none"
    VOICEOVER_ONLY = "voiceover_only"
    SYNC_DIALOGUE = "sync_dialogue"
    INTERVIEW_TESTIMONIAL = "interview_testimonial"
    TEXT_ON_SCREEN = "text_on_screen"
    MIXED = "mixed"


class MusicSyncPrecision(StrEnum):
    BEAT_LOCKED = "beat_locked"
    PHRASE_ALIGNED = "phrase_aligned"
    LOOSE_FEEL = "loose_feel"
    COUNTERPOINT = "counterpoint"
    INDEPENDENT = "independent"


class ColorGradeStyle(StrEnum):
    NATURAL = "natural"
    WARM_GOLDEN = "warm_golden"
    COOL_BLUE = "cool_blue"
    DESATURATED = "desaturated"
    HIGH_CONTRAST = "high_contrast"
    PASTEL_SOFT = "pastel_soft"
    NEON_VIVID = "neon_vivid"
    FILM_EMULATION = "film_emulation"
    MONOCHROME = "monochrome"
    BRAND_SPECIFIC = "brand_specific"
    MIXED = "mixed"


class CaptionDensity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class PlatformTarget(StrEnum):
    BROADCAST_TV = "broadcast_tv"
    CINEMA = "cinema"
    YOUTUBE = "youtube"
    INSTAGRAM_REELS = "instagram_reels"
    TIKTOK = "tiktok"
    YOUTUBE_SHORTS = "youtube_shorts"
    FACEBOOK = "facebook"
    TWITTER_X = "twitter_x"
    LINKEDIN = "linkedin"
    CONNECTED_TV = "connected_tv"


class ClipRole(StrEnum):
    HOOK = "hook"
    BUILD = "build"
    REVEAL = "reveal"
    CTA = "cta"
    TRANSITION = "transition"
