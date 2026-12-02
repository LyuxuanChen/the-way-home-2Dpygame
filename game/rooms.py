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

PROMPTS = {
    "breaker": "E  Inspect breaker    |    F  Scan casing",
    "door": "E  Enter ruins corridor",
    "rubble": "E  Examine collapsed panel    |    F  Scan debris",
    "lobby_exit": "E  Return to lobby",
    "control_door": "E  Use control-room reader",
    "core": "E  Calibrate core console",
    "diary": "E  Examine David's desk    |    F  Scan diary",
    "corridor_exit": "E  Return to corridor",
}
