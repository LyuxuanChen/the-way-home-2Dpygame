# The Way Home — graphical story routes

Spoilers: puzzle answers and every ending. The rules and outcomes follow the
preserved terminal game; movement and interaction are now graphical.

## Full route to the past

1. Start with `python main.py` or `Launch The Way Home.command`.
2. Watch or skip the prologue. Walk to the lobby breaker and press F to scan.
3. Open its controls. Pull Beta (2), then Delta (4). The reverse order also works.
4. Approach the central doorway, press E, then Enter to reach the corridor.
5. Examine the left collapsed panel with E; either recovery choice obtains Lin's badge.
6. Use the central control-room reader with E, then Enter. Scan David's diary with F.
7. Read the revised time and handwritten instructions. Return to the corridor.
8. Use the CORE console. The shift is 2; 0416 transforms to 2223, then swaps to **2322**.
9. After calibration, press Enter to open the crossing rules. Continue to the will gate.
10. Choose Proceed. A longer fade leads into the same laboratory, restored at 04:16.
11. Close the arrival explanation and use the lobby's central door to reach the living corridor.

The left corridor doorway visits coolant maintenance. The left observation
window leads to the canteen view; the center doorway leads to David's preparation
room. The right console/access point leads to the experiment hall. The marked
bottom exit returns to the restored lobby for free.

To inspect the past immediately, run `bash "./Launch Past.command"`. This grants
the mandatory earlier evidence, but no David authorisation, coolant unlock,
co-signature or ending. It has its own checkpoint slot.

## Ending A — The Way Home

- Visit preparation and approach David. Press E.
- Tell the truth (1), recall his promise (1), then quote his private diary (2).
- Read **Two signatures**, then return to the corridor (1).
- Enter the experiment hall; approach the designer override console and press E.
- Use the override (1). Type **home**, **go home**, or **to go home** and press Enter.
- If the final action stays below 100 FADE: save Lin, return home, and retain your memories.

Direct past route: 4 travel + 12 conversation + 4 return + 4 travel + 4 abort = **28 FADE**.

## Ending B — A Stranger's Kitchen

Follow A, but show the **personal photograph** (1) instead of quoting the diary.
David permits the override, but refuses to co-sign. A correct passphrase stops
the test at **28 FADE** on the direct route, and your memories pay the cost.

The evidence decision is final for the run. Visiting David again shows that he
is waiting; it does not offer the evidence choice again.

## Ending C — Five Meters

- Visit coolant maintenance (+4 FADE).
- Inspect Zhou's diagrams. Connecting their coordinates makes **1, 4, 7, 3**.
- Enter **1473**. Reading and wrong answers are free; after four wrong attempts,
  the hint gives the code. The unlocked door persists for the run.
- Wait in the shadows (2), a free choice. Walk to **VENT 2** and press E.
- Confirm opening it (1, +4 FADE). The test stops, but the return channel burns out.

Direct route: **8 FADE**. David's permission is not required. Vents 1 and 3 cost
4 FADE each and do nothing. If you act while watched, the alarm costs 19 FADE;
returning adds 4, for **27 FADE** on that visit.

## Ending D — Two Graves

Visit the experiment hall (+4). At the console choose Rush (2), then explicitly
confirm Push past David (1, +4). This kills David and the engineer before ignition.
Choosing Step away instead returns you to the corridor. Direct route: **8 FADE**.

## Ending E — Fade

Any of these dissolves the engineer:

- Choose Step back after committing at the will gate (FADE may still be 0).
- Visit the canteen and choose Approach them (2): direct route **4 FADE**.
- Choose Watch from the entrance (3), then physically walk into your younger self.
- Any paid action or outward/return trip that raises FADE to **100**.

The FADE check takes precedence: at 96 FADE, a final +4 action produces E even
if it would otherwise have produced A, B, C or D. An outward trip reaching 100
fails before the destination is entered.

## Free actions, hints and navigation

- Walking inside a room, waiting, dialogue reading, journal/inventory, diagrams
  and wrong puzzle answers never increase FADE. It is not a clock.
- Returning from David, coolant, the hall or canteen costs 4 FADE.
- Incomplete David dialogue restarts at identity on the next visit. Each failed
  inspector lie costs 4 FADE.
- Three wrong override answers unlock the four-choice fallback. **To go home**
  is correct. The passphrase and fallback retries are free until the final action.
- The original warning about VENT 2 and David's archive interview remain in the journal.
- F5 saves a stable position/panel; F9 restores. Loading does not spend FADE.
- After the ending animation, choose Restart or Quit. Enter or Esc skips to the
  epilogue. The full-game launcher replays the prologue on restart.

## Verification

`python -m unittest discover -s tests -v` includes a full route from prologue,
through all original puzzles and the crossing, to A; separate routes cover every
ending, dialogue branch, failure precedence, physical contact and checkpoint.

`python tools/capture_complete_game.py` independently captures gameplay inputs to
all five endings and renders the [visual gallery](reference/review/complete-game/README.md).
Its direct ending routes report A/B/C/D/E at **28/28/8/8/4 FADE**.
