"""Atomic, versioned local checkpoints; no pickles or executable save data."""

from dataclasses import asdict, fields
import json
import math
from pathlib import Path

from .state import LobbyState, CLUES
from .rooms import ROOMS
from .story import PANELS
from .world import can_stand

STORY_MODES = {"past_" + name for name in PANELS} | {"past_ending", "past_keypad", "past_override", "past_diagrams"}
MODES = STORY_MODES | {"world", "journal", "inventory", "pause", "restart", "inspect", "board", "results", "restored", "door", "complete", "message", "badge", "clearance", "desk", "diary_results", "rubble_results", "calibration", "rejected", "ready"}


def write_checkpoint(app, path):
    if app.mode in ("scan", "transition", "progress"):
        return False
    payload = {
        "version": 1, "state": asdict(app.state), "room": app.world.room_id,
        "position": list(app.world.player.position), "facing": app.world.player.facing,
        "mode": app.mode, "return_mode": app.return_mode,
        "story": {name: getattr(app.past, name) for name in ("selection", "answer", "feedback", "vent")},
        "ui": {name: getattr(app, name) for name in ("selected_lever", "journal_index", "inventory_index", "code_input", "message_title", "message_text")},
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2) + "\n")
    temporary.replace(path)
    return True


def read_checkpoint(path):
    payload = json.loads(Path(path).read_text())
    if payload.get("version") != 1:
        raise ValueError("Unsupported checkpoint version")
    raw = payload["state"]
    default = LobbyState()
    if set(raw) != {field.name for field in fields(LobbyState)}:
        raise ValueError("Checkpoint fields do not match this version")
    for name, value in raw.items():
        expected = getattr(default, name)
        if type(value) is not type(expected):
            raise ValueError(f"Invalid checkpoint field: {name}")
        if isinstance(value, int) and not isinstance(value, bool) and not 0 <= value <= 100000:
            raise ValueError("Invalid checkpoint counter")
    if len(raw["relays"]) != 4 or len(raw["throws"]) != 4 or any(type(item) is not bool for item in raw["relays"] + raw["throws"]):
        raise ValueError("Invalid relay state")
    if any(note not in CLUES for note in raw["notes"]) or len(raw["notes"]) != len(set(raw["notes"])):
        raise ValueError("Invalid journal")
    if raw["fade"] > 100 or raw["ending"] not in ("", "A", "B", "C", "D", "E"):
        raise ValueError("Invalid story outcome")
    room = payload["room"]
    position = payload["position"]
    if room not in ROOMS or len(position) != 2 or any(type(n) not in (int, float) or not math.isfinite(n) for n in position) or not can_stand(position, room, check_actors=False):
        raise ValueError("Invalid room or position")
    if bool(ROOMS[room].get("era") == "past") != raw["past"]:
        raise ValueError("Room and timeline do not agree")
    if raw["cosign"] and not raw["david_ready"] or raw["past"] and not raw["calibrated"]:
        raise ValueError("Invalid story prerequisites")
    if payload["mode"] not in MODES or payload["return_mode"] not in MODES:
        raise ValueError("Invalid checkpoint screen")
    if payload["mode"] == "past_ending" and not raw["ending"]:
        raise ValueError("Ending is missing")
    if payload["facing"] not in ("up", "down", "left", "right"):
        raise ValueError("Invalid facing")
    story = payload["story"]
    if type(story["selection"]) is not int or not 0 <= story["selection"] <= 4 or story["vent"] not in (1, 2, 3):
        raise ValueError("Invalid story selection")
    if not isinstance(story["answer"], str) or len(story["answer"]) > 40 or not isinstance(story["feedback"], str) or len(story["feedback"]) > 300:
        raise ValueError("Invalid story input")
    ui = payload["ui"]
    if any(type(ui[name]) is not int or not 0 <= ui[name] <= 100 for name in ("selected_lever", "journal_index", "inventory_index")):
        raise ValueError("Invalid UI selection")
    if any(not isinstance(ui[name], str) or len(ui[name]) > 3000 for name in ("code_input", "message_title", "message_text")):
        raise ValueError("Invalid UI text")
    return payload, LobbyState(**raw)
