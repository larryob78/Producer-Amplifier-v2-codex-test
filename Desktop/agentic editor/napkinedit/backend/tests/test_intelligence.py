# napkinedit/backend/tests/test_intelligence.py
from intelligence.loader import load_seed_ads, load_pacing_profiles, load_duration_guides
from intelligence.decision_trees import select_pacing_curve, select_emotional_arc, select_narrative_type
from intelligence.query import find_pacing_profile


def test_load_seed_ads():
    ads = load_seed_ads()
    assert len(ads) == 18
    assert ads[0]["title"] == "Meet the Superhumans"


def test_load_pacing_profiles():
    profiles = load_pacing_profiles()
    assert len(profiles) >= 8
    ids = [p["id"] for p in profiles]
    assert "front_loaded" in ids
    assert "slow_build_crescendo" in ids


def test_load_duration_guides():
    guides = load_duration_guides()
    assert len(guides) >= 5
    formats = [g["format"] for g in guides]
    assert "TVC_30" in formats


def test_select_pacing_curve_social():
    curves = select_pacing_curve("grab_attention", "tiktok")
    assert "front_loaded" in curves


def test_select_pacing_curve_emotional():
    curves = select_pacing_curve("tell_emotional_story", "youtube")
    assert "slow_build_crescendo" in curves


def test_select_emotional_arc_energetic():
    result = select_emotional_arc("energetic")
    assert result["emotional_arc"] == "sustained_awe"


def test_select_narrative_type_demo():
    types = select_narrative_type("product_demo")
    assert "problem_solution" in types


def test_find_pacing_profile():
    profile = find_pacing_profile("front_loaded")
    assert profile is not None
    assert profile["asl_progression"][0] < profile["asl_progression"][-1]
