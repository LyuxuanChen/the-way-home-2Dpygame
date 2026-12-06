"""Room artwork, walkable floor, obstacles, and interaction zones (1280 x 720)."""

ROOMS = {
    "lobby": {
        "title": "01 / THE RUINED LOBBY",
        "background": "lobby.png",
        "floor": [(40, 397), (1220, 397), (1230, 485), (1230, 690), (40, 690)],
        "obstacles": [(0, 550, 344, 170), (996, 533, 284, 187), (1070, 380, 210, 105)],
        "spawn": (642, 564),
        "targets": {"breaker": (199, 394, 194, 103), "door": (464, 394, 282, 80)},
        "scan_focus": {"breaker": (211, 208, 153, 132)},
        "warm_light": (125, 285),
    },
    "corridor": {
        "title": "02 / THE RUINS CORRIDOR",
        "background": "ruins-corridor.png",
        "floor": [(40, 397), (1240, 397), (1240, 690), (40, 690)],
        "obstacles": [(190, 466, 244, 118), (995, 393, 180, 35)],
        "spawn": (650, 620),
        "targets": {
            "rubble": (180, 589, 320, 76),
            "lobby_exit": (62, 397, 166, 90),
            "control_door": (560, 397, 210, 96),
            "core": (966, 455, 250, 100),
        },
        "scan_focus": {"rubble": (210, 474, 220, 110)},
        "warm_light": (260, 310),
    },
    "control": {
        "title": "02 / THE CONTROL ROOM",
        "background": "ruins-control-room.png",
        "floor": [(40, 421), (1240, 421), (1240, 690), (40, 690)],
        "obstacles": [(120, 390, 345, 214)],
        "spawn": (555, 523),
        "targets": {"diary": (135, 615, 380, 56), "corridor_exit": (450, 421, 160, 90)},
        "scan_focus": {"diary": (395, 447, 58, 45)},
        "warm_light": (140, 410),
    },
}

# The restored rooms retain the ruined rooms' proportions and camera.
ROOMS.update({
    "past_lobby": {
        **ROOMS["lobby"], "title": "03 / THE LIVING LOBBY — 04:16",
        "background": "past-lobby.png", "era": "past",
        "targets": {"past_corridor": (464, 394, 282, 90)}, "scan_focus": {},
    },
    "past_corridor": {
        **ROOMS["corridor"], "title": "03 / THE LIVING CORRIDOR — 04:16",
        "background": "past-corridor.png", "era": "past", "obstacles": [],
        "targets": {
            "coolant_entry": (62, 397, 166, 96),
            "canteen_entry": (270, 397, 245, 96),
            "preparation_entry": (560, 397, 210, 96),
            "hall_entry": (966, 455, 250, 100),
            "past_foyer": (550, 628, 240, 45),
        }, "scan_focus": {},
        "signs": [("COOLANT", 150, 192), ("CANTEEN", 390, 211), ("PREPARATION", 664, 165), ("EXPERIMENT HALL", 1078, 303), ("LOBBY  /  DOWN", 670, 654)],
    },
    "preparation": {
        **ROOMS["control"], "title": "03 / DAVID'S PREPARATION ROOM",
        "background": "past-preparation.png", "era": "past",
        "targets": {"past_return": (450, 421, 160, 90), "david": (560, 515, 210, 110)},
        "scan_focus": {}, "actors": [("david", 670, 530)],
    },
    "coolant": {
        "title": "03 / COOLANT MAINTENANCE", "background": "past-coolant.png", "era": "past",
        "floor": [(40, 442), (1240, 442), (1240, 690), (40, 690)],
        "obstacles": [], "spawn": (240, 550), "warm_light": (430, 220),
        "targets": {"past_return": (65, 397, 150, 105), "technician": (460, 470, 200, 115),
                    "vent_1": (755, 397, 115, 110), "vent_2": (920, 397, 115, 110), "vent_3": (1080, 397, 115, 110)},
        "scan_focus": {}, "actors": [("technician", 555, 495)],
        "signs": [("VENT 1", 815, 265), ("VENT 2", 977, 265), ("VENT 3", 1138, 265)],
    },
    "hall": {
        "title": "03 / THE EXPERIMENT HALL", "background": "past-hall.png", "era": "past",
        "floor": [(40, 520), (1240, 520), (1240, 690), (40, 690)],
        "obstacles": [], "spawn": (240, 550), "warm_light": (810, 270),
        "targets": {"past_return": (65, 520, 150, 105), "override_console": (930, 520, 280, 105)},
        "scan_focus": {}, "actors": [("david", 830, 555)],
        "signs": [("DESIGNER OVERRIDE", 1050, 320)],
    },
    "canteen": {
        "title": "03 / THE CANTEEN — KEEP YOUR DISTANCE", "background": "past-canteen.png", "era": "past",
        "floor": [(40, 425), (1240, 425), (1240, 690), (40, 690)],
        "obstacles": [(775, 414, 245, 104), (1140, 397, 140, 85)], "spawn": (240, 550), "warm_light": (820, 200),
        "targets": {"past_return": (65, 397, 150, 105), "younger_self": (700, 515, 430, 115)},
        "scan_focus": {}, "actors": [("lin", 810, 535), ("younger", 1040, 535)],
    },
})

PROMPTS = {
    "past_corridor": "E  Enter the living corridor",
    "past_foyer": "E  Return to the restored lobby (free)",
    "preparation_entry": "E  Visit David in preparation    |    +4 FADE",
    "coolant_entry": "E  Visit coolant maintenance    |    +4 FADE",
    "hall_entry": "E  Enter experiment hall    |    +4 FADE",
    "canteen_entry": "E  Look through the canteen entrance    |    +4 FADE",
    "past_return": "E  Return to corridor    |    +4 FADE",
    "david": "E  Speak to David",
    "technician": "E  Observe the technician",
    "vent_1": "E  Inspect VENT 1", "vent_2": "E  Inspect VENT 2", "vent_3": "E  Inspect VENT 3",
    "override_console": "E  Use the designer override console",
    "younger_self": "E  Watch Lin and your younger self    |    Keep your distance",
    "breaker": "E  Inspect breaker    |    F  Scan casing",
    "door": "E  Enter ruins corridor",
    "rubble": "E  Examine collapsed panel    |    F  Scan debris",
    "lobby_exit": "E  Return to lobby",
    "control_door": "E  Use control-room reader",
    "core": "E  Calibrate core console",
    "diary": "E  Examine David's desk    |    F  Scan diary",
    "corridor_exit": "E  Return to corridor",
}
