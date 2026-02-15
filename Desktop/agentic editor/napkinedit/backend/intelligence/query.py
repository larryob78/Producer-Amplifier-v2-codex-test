# napkinedit/backend/intelligence/query.py
from __future__ import annotations

from intelligence.loader import load_seed_ads, load_pacing_profiles


def find_pacing_profile(curve_id: str) -> dict | None:
    for profile in load_pacing_profiles():
        if profile["id"] == curve_id:
            return profile
    return None


def find_reference_ads_by_type(narrative_type: str | None = None) -> list[dict]:
    ads = load_seed_ads()
    if narrative_type is None:
        return ads
    return ads
