# napkinedit/backend/intelligence/loader.py
from __future__ import annotations

import json
from pathlib import Path

_INTEL_DIR = Path(__file__).resolve().parent.parent.parent / "commercial_intelligence"


def _load_json(path: Path) -> list | dict:
    with open(path) as f:
        return json.load(f)


def load_seed_ads() -> list[dict]:
    return _load_json(_INTEL_DIR / "references" / "seed_ads.json")


def load_pacing_profiles() -> list[dict]:
    return _load_json(_INTEL_DIR / "knowledge" / "pacing_profiles.json")


def load_duration_guides() -> list[dict]:
    return _load_json(_INTEL_DIR / "knowledge" / "duration_guides.json")


def load_decision_tree(name: str) -> dict:
    return _load_json(_INTEL_DIR / "decision_trees" / f"{name}.json")
