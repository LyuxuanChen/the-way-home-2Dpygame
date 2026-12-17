"""Lobby rules, independent of rendering and input."""

from dataclasses import dataclass, field

RELAY_NAMES = ("MAIN", "AUX", "COOL", "ANCHOR")
LEVER_NAMES = ("ALPHA", "BETA", "GAMMA", "DELTA")
TOGGLE_MAP = ((0, 1, 2), (1, 2, 3), (0, 2, 3), (0, 1, 3))
CLUES = {
    "crossing_rules": ("Rules of the crossing", "A separate possible past, 04:16. Your younger self is here. Direct contact dissolves you. Travel and significant actions add FADE; walking and reading are free. At 100%, you dissolve. A co-signed abort lets David's memories and the logs carry the old line, preserving yours."),
    "archive_promise": ("David's archive interview", 'DAVID: "I\'m building a way home." The Rewinder was an energy project, but his personal wish was a way home.'),
    "david_permission": ("David's permission", "David has authorised the designer override. Without his co-signature the old timeline will take your memories."),
    "david_cosign": ("Two signatures", "You quoted his private diary: After tonight, everything is different. David will co-sign the controlled abort. His memories and the logs can carry the old line."),
    "coolant_code": ("Coolant maintenance code", "1473. Door unlocked. Zhou's warning identifies VENT 2; venting before ignition stops the test and destroys the return channel."),
    "zhou_warning": (
        "Zhou's maintenance warning",
        "Never open VENT 2 before ignition. It will disable the core and destroy the return channel.",
    ),
    "panel_casing": (
        "Panel casing",
        "CAUTION: Actuators operate on a multi-phase cascading matrix. No individual lever controls a single line. Map the circuit responses manually.\n\nUnlabelled heavy-duty actuators. Each lever alters multiple relay phases simultaneously. Observation and note-taking required.",
    ),
    "lin_badge": ("Dr. Lin's badge", "Recovered. Legacy control-room clearance."),
    "davids_diary": ("David's diary", "Revised: 04:16.\n\nAfter tonight, everything is different. - D."),
    "davids_remark": ("David's remark", "You will need to remember the order of simple mathematical operations."),
}

ITEMS = {
    "personal_photo": ("Personal photograph", "Lin, smiling before the accident. An ordinary photograph, kept for forty years. This is separate from her recovered staff badge."),
    "lin_badge": ("Dr. Lin's staff badge", "Forty years of dust. The photograph is still familiar.\n\nLegacy control-room clearance. The door reader can still recognize it."),
    "diary_pages": ("Recovered diary pages", "David's earlier writing, recovered with SCAN.\n\nRevised: 04:16.\nAfter tonight, everything is different.\n— D."),
}


def seal_time(digits, shift=2):
    """Original calibration transform: four operations, then cross the pairs."""
    if len(digits) != 4 or not digits.isascii() or not digits.isdigit():
        raise ValueError("The target must contain four decimal digits")
    a, b, c, d = map(int, digits)
    transformed = ((a + shift) % 10, abs(b - shift) % 10, (c * shift) % 10, (d // shift) % 10)
    return "".join(str(transformed[index]) for index in (2, 3, 0, 1))


@dataclass
class LobbyState:
    scanned: bool = False
    relays: list[bool] = field(default_factory=lambda: [False, True, False, True])
    moves: int = 0
    throws: list[bool] = field(default_factory=lambda: [False] * 4)
    power: bool = False
    notes: list[str] = field(default_factory=list)
    complete: bool = False
    badge: bool = False
    diary: bool = False
    calibrated: bool = False
    calibration_failures: int = 0
    past: bool = False
    fade: int = 0
    david_ready: bool = False
    cosign: bool = False
    coolant_unlocked: bool = False
    technician_hidden: bool = False
    coolant_failures: int = 0
    override_failures: int = 0
    ending: str = ""
    ending_reason: str = ""

    @property
    def inventory(self):
        return (["lin_badge"] if self.badge else []) + (["diary_pages"] if self.diary else []) + (["personal_photo"] if self.past else [])

    def spend(self, amount=4):
        """Only significant past actions cost FADE; ending E takes precedence."""
        if self.ending:
            return False
        if self.past:
            self.fade = min(100, self.fade + amount)
            if self.fade >= 100:
                self.end("E", "FADE reached 100%. The crossing can no longer hold you.")
                return False
        return True

    def end(self, ending, reason=""):
        if ending not in "ABCDE" or len(ending) != 1:
            raise ValueError("Unknown ending")
        if not self.ending:
            self.ending, self.ending_reason = ending, reason

    def add_note(self, note_id):
        if note_id not in self.notes:
            self.notes.append(note_id)

    def recover_badge(self):
        if not self.power or self.badge:
            return False
        self.badge = True
        self.add_note("lin_badge")
        return True

    def recover_diary(self):
        if not self.power or not self.badge:
            return False
        self.diary = True
        self.add_note("davids_diary")
        self.add_note("davids_remark")
        return True

    def calibrate(self, answer):
        if not self.diary:
            return "evidence"
        if self.calibrated:
            return "ready"
        normalized = "".join(character.lower() for character in answer if character.isalnum())
        if normalized == seal_time("0416"):
            self.calibrated = True
            return "ready"
        self.calibration_failures += 1
        return "incorrect"

    def finish_scan(self):
        self.scanned = True
        for clue_id in ("zhou_warning", "panel_casing"):
            self.add_note(clue_id)

    def pull(self, lever):
        if lever not in range(4) or not self.scanned or self.power:
            return False
        for relay in TOGGLE_MAP[lever]:
            self.relays[relay] = not self.relays[relay]
        self.throws[lever] = not self.throws[lever]
        self.moves += 1
        self.power = all(self.relays)
        return True

    @property
    def hint(self):
        if self.moves >= 8:
            return "DIAGNOSTIC LOG: Alpha flips MAIN / AUX / COOL. Beta flips AUX / COOL / ANCHOR. Gamma flips MAIN / COOL / ANCHOR. Delta flips MAIN / AUX / ANCHOR."
        if self.moves >= 4:
            return "OBSERVATION: Each lever changes several relays at once. Pulling the same lever twice reverses its effect."
        return "Observe the four relays after each pull. Restore all four to LOCKED."
