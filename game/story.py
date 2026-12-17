"""Editable dialogue, choices, and epilogues adapted from the preserved terminal game."""

# Every option is (action identifier, player-facing label).
PANELS = {
    "rules": ("RULES OF THE CROSSING", "The Rewinder will take you to a separate possible past at 04:16, before the test. Your younger self is already there. Direct contact will dissolve you.\n\nTravel and significant actions increase FADE. Walking, reading and thinking cost nothing. At 100%, you disappear.\n\nStopping the test costs your memories unless David co-signs the abort, letting his memories and the logs carry the old timeline.", [("gate", "Continue to the will gate"), ("close", "Stay in the ruins for now")]),
    "gate": ("THE WILL GATE", "The crossing is unstable. You feel the field pulling at your hands.\n\nProceeding risks everything. Somewhere on the other side, Lin is still alive.", [("cross", "Proceed into the past"), ("step_back", "Step back")]),
    "arrival": ("THE SAME ROOMS, ALIVE", "White noise. The glass is whole. The lights are warm. Someone laughs behind a door.\n\nYou have reached 04:16. The ignition countdown is held for preparation. Find David, the coolant room, the experiment hall, or the canteen.\n\nEach destination costs 4 FADE outward and 4 on return. Movement inside a room and reading are free.", [("close", "Explore the restored base")]),
    "identity": ("DAVID — WHO ARE YOU?", '"Nobody walks the floor tonight. Who are you?"\n\nHe is younger than the face you carried through forty years of grief.', [("truth", "I built this machine with you, forty years from now."), ("lie", "I am a facilities inspector."), ("leave", "Leave the conversation")]),
    "lie": ("THE LIE FAILS", "David asks for an inspection badge. You have none. The wasted explanation costs 4 FADE.\n\nHis eyes stay on yours. You can still tell the truth.", [("identity", "Try again"), ("leave", "Leave")]),
    "creed": ("DAVID — THE PROMISE", '"...I know those eyes." You describe the fault that will kill him. He listens.\n\n"Even if I believe you, this machine could save the world."\n\nYou remember the archive interview.', [("promise", "You promised a way home. Tonight this only burns homes down."), ("leave", "Leave the conversation")]),
    "evidence": ("DAVID — WHY DID YOU COME?", '"Then use the designer override. The passphrase was never written on the console. You will have to understand why I built it."\n\nHe can step aside, or join you in signing the abort. He waits for you to speak.', [("photo", "Show the woman in your personal photograph."), ("diary", "Quote his diary: After tonight, everything is different.")]),
    "cosign": ("TWO SIGNATURES", 'YOU: "After tonight, everything is different. Those are your words."\n\nDAVID: "I just wrote that. I haven\'t shown it to anyone. How could you know?"\n\nYOU: "I read it in the ruins, forty years from now."\n\nHe recognises his colleague beneath the years. "Then we stop this. Together." His private key will accompany yours.', [("leave", "Return to the corridor")]),
    "permission": ("HE STEPS ASIDE", 'David studies the photograph.\n\n"Lin... I understand why you came back. I won\'t stop you using the override. But I cannot add my signature on this evidence alone."\n\nHe studies the photograph one last time, then hands it back.', [("leave", "Return to the corridor")]),
    "waiting": ("DAVID IS WAITING", "Your authorisation is already recorded. The evidence choice cannot be changed this run.\n\nThe experiment hall console is ready. Finish what you started.", [("leave", "Return to the corridor")]),
    "coolant": ("COOLANT — MAINTENANCE LOCK", "Your staff badge cannot open this maintenance door.\n\nZhou's note: Rebuild the four symbols. Read diagrams 1 to 4.\n\nReading and incorrect code attempts are free. The lock stays open once solved.", [("diagrams", "View the coordinate diagrams"), ("keypad", "Enter the four-digit code"), ("leave", "Return to the corridor")]),
    "technician": ("COOLANT — THE TECHNICIAN", "Footsteps pass between the tanks. A technician walks a fixed round.\n\nA sign warns: venting before ignition destroys the return channel. It would stop the test, but strand you here.", [("caught", "Act now, while the technician watches (+19 FADE)."), ("wait", "Wait in the shadow of the tanks (free)."), ("leave", "Return to the corridor")]),
    "caught": ("CAUGHT", "The technician raises the alarm and escorts you out.\n\nAction +4, alarm +15 FADE. Returning to the corridor costs another 4.", [("leave", "Accept the escort")]),
    "valve": ("COOLANT — HANDWHEEL", "Turn this valve?\n\nZhou's warning is in your journal.\n\nEach valve action costs 4 FADE.", [("vent", "Open this vent"), ("close", "Step away")]),
    "experiment": ("THE EXPERIMENT HALL", "IGNITION HELD — DESIGNER OVERRIDE REQUIRED\n\nDavid's cooperation unlocks the console. A controlled abort can save everyone.\n\nYou could also rush the console, but David stands in your way.", [("override", "Use the designer override"), ("assault", "Rush the console"), ("leave", "Return to the corridor")]),
    "locked": ("OVERRIDE LOCKED", "David must authorise access. Speak to him in the preparation room.\n\nReading and thinking cost nothing. A return trip still costs 4 FADE.", [("leave", "Return to the corridor")]),
    "assault": ("AT THE CONSOLE", "David stands between you and the controls.\n\nHis hand is still on the console. The machinery hums behind him.", [("rush", "Push past David (+4 FADE)"), ("leave", "Step away and return to the corridor")]),
    "canteen": ("TWO PEOPLE OVER A TRAY", "She is alive. Lin laughs at something said by the man beside her.\n\nHe is you, forty years younger.\n\nYou stay by the entrance. Neither of them has noticed you.", [("leave", "Keep walking — return to the corridor"), ("approach", "Approach them"), ("close", "Watch from the entrance (free). Keep your distance.")]),
}

ENDING_CAPTIONS = {
    "A": ("The console accepts both signatures.", "\"You're home.\""),
    "B": ("The console goes dark.", "A familiar voice. A room you don't remember."),
    "C": ("The coolant pressure drops.", "Morning comes to a laboratory that is still standing."),
    "D": ("David reaches for the console.", "The ignition never comes."),
    "E": ("Your hands turn transparent.", "The room slips away."),
}

ENDINGS = {
    "A": ("THE WAY HOME", "Two signatures stop the experiment. David's memories and the logs carry the dying timeline, leaving yours intact.\n\nRain on a kitchen window. A kettle whistling.\n\n\"You're home.\"\n\nYou saved Lin, returned home, and kept your memories."),
    "B": ("A STRANGER'S KITCHEN", "The experiment stops. The old line burns away, using your memories as its wick.\n\nShe is alive in the kitchen. You win everything except the reason why.\n\nNext time, ask David to co-sign."),
    "C": ("FIVE METERS", "COOLANT FAULT — SEQUENCE FROZEN\n\nThe test can never run. The core burns out the return channel as it shuts down.\n\nYou saved them, but lost the way home. You live out this past as a seventy-year-old consultant, staying five metres away from your younger self."),
    "D": ("TWO GRAVES", "The scuffle kills David before ignition. Your heart stops on the console glass.\n\nThe test never runs. Two graves mark the cost.\n\nA sacrificial ending."),
    "E": ("FADE", "The weave rejects your presence. Your hands turn transparent.\n\nThe corridor slips through your fingers. The voices recede.\n\nYou dissolve before you can bring her home."),
}

DIAGRAMS = [
    [(3, 6), (3, 0)],
    [(4, 6), (1, 3), (4, 3), (4, 0)],
    [(1, 6), (5, 6), (2, 0)],
    [(1, 6), (3, 6), (5, 5), (3, 3), (2, 3), (5, 1), (3, 0), (1, 0)],
]
