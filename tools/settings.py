"""Loads config.json. Anything missing or unclear falls back to the safe default."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SWITCHES = ("execution_mode", "allow_gmail", "allow_browser")
CAPS = {"max_applications_per_day": 10, "max_emails_per_day": 10}
DEFAULTS = {**{k: False for k in SWITCHES}, **CAPS,
            "country": "IN", "currency": "INR", "pay_unit": "LPA", "follow_up_days": 7}


def load(path=ROOT / "config.json"):
    """Return (settings, problems). A broken file gives prepare-only defaults."""
    settings, problems, path = dict(DEFAULTS), [], Path(path)
    if not path.exists():
        return settings, problems
    try:
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(raw, dict):
            raise ValueError("top level must be an object")
    except (OSError, ValueError) as e:
        return settings, [f"config.json could not be read, using safe defaults: {e}"]
    for key, value in raw.items():
        if key.startswith("_"):
            continue
        if key not in DEFAULTS:
            problems.append(f"Unknown setting ignored: {key}")
        elif type(value) is not type(DEFAULTS[key]):
            problems.append(f"{key} has the wrong type, using {DEFAULTS[key]!r}")
        elif key in CAPS and not 0 <= value <= CAPS[key]:
            problems.append(f"{key} must be 0 to {CAPS[key]}, using {CAPS[key]}")
        else:
            settings[key] = value
    return settings, problems


def mode(settings):
    return "EXECUTION (batch approval still required)" if settings["execution_mode"] is True else "PREPARE-ONLY"
