# napkinedit/backend/intelligence/decision_trees.py
from __future__ import annotations

from intelligence.loader import load_decision_tree


def select_pacing_curve(goal: str, platform: str) -> list[str]:
    tree = load_decision_tree("pacing_selector")
    for rule in tree["rules"]:
        if rule["goal"] == goal:
            if "*" in rule["platforms"] or platform in rule["platforms"]:
                return rule["recommend"]
    return ["front_loaded"]


def select_emotional_arc(mood: str) -> dict:
    tree = load_decision_tree("emotional_arc_selector")
    for rule in tree["rules"]:
        if rule["feeling"] == mood:
            return {
                "emotional_arc": rule["emotional_arc"],
                "pacing_match": rule["pacing_match"],
            }
    return {"emotional_arc": "inspiration_crescendo", "pacing_match": "slow_build_crescendo"}


def select_narrative_type(content_type: str) -> list[str]:
    tree = load_decision_tree("narrative_selector")
    for rule in tree["rules"]:
        if rule["content_type"] == content_type:
            return rule["narrative_type"]
    return ["montage_driven"]
