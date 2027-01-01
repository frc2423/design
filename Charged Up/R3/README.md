# 2423 | Charged Up R3

A 2023 robot on the 2423 Configurable Drivetrain: an angled lift with a folding cone and cube claw at the front, and a floor cube intake under the front of the lift that hands cubes to the claw. This is the 2D sketch stage, not yet approved for 3D. Nothing here is ready to cut.

- `sketch.html`: the side view with every position. Open it in a browser.
- `sketch.py`: every shared dimension, and the script that writes `charged-up-r3.json`.
- `charged-up-r3.json`: the same sketch for the `robot-sketch` skill. Its 2023 field pieces come from `add_2023_field.py`, run on a copy of the skill folder.
- `check_moves.cjs`: overlap and limit check over the full travel. `node check_moves.cjs <robot-sketch folder>`.
- `estimates.py`: motor, speed and tipping estimates. Weights are guesses.

Two other layouts are only in the git history: a pivoting telescoping arm, and a cube intake at the back that shot cubes itself. Travis preferred the angled lift, then asked for an intake under it that hands off to the claw (2027-01-01).

## Layout

+X forward, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 28 wide x 26 long, bumper offset 0.25 front, ground clearance 1 |
| Lift | 41 degrees, two sliding stages of 19.69, rails 31 long |
| Wrist pivot, lift down | (9.6, 28.44), travel -60 to 90 |
| Cube intake pivot | (10.75, 9.14), 0 on the floor, 90 at the handoff, 117 folded for the start |
| Motors | 8 swerve, X60 lift 12:1, X60 wrist 60:1, X44 claw, X60 cube pivot 60:1, X44 cube rollers |

| Position | Lift travel | Wrist | Cube intake |
|---|---|---|---|
| Start | 0 | 90 | 117 |
| Cube from the floor | 0 | 90 | 0 |
| Intake up, its rest pose | 0 | 90 | 62 |
| Handoff | 4 | -60 | 90 |
| Cube mid | 0 | 90 | 62 |
| Cube high | 20 | 90 | 62 |
| Cube from the shelf | 14.75 | 55 | 62 |
| Cone from the shelf | 28.29 | 0 | 62 |
| Carry cone | 0 | 90 | 62 |
| Cone low | 4 | -25 | 62 |
| Cone mid | 21.09 | 8 | 62 |
| Cone high | 39.38 | 8 | 62 |

## Handoff

The claw's cube rollers and the intake's rollers face each other, 3.3 between centers, so 0.3 apart. The cube moves 4.8 straight across. `sketch.py` finds the intake pivot from the floor pose and the handoff pose, so changing either one moves the pivot.

Order: intake up to 62, lift up 4, intake to 90, claw down to -60, rollers across, then the same back.

Software rules:

- Lift up 4 before the intake goes past 85.
- Lift up 3 before the claw goes below -5 with the intake at rest.
- Intake out of its start fold before the lift goes above 4.

## Rollers

Every roller uses AndyMark am-3946 compliant wheels, 3 x 1 in, at Travis's request.

- **Claw:** three identical rollers. Cone bay centers 5.0 apart, 2.0 open. Cube bay 8.32 open. The middle roller turns opposite to the other two, so motor direction picks the piece. Belts are 60T, and 175T to the cube roller.
- **Cube intake:** two rollers, 11.24 apart, 8.24 open. They reverse to hand the cube over.
- Kept from `practice intake`: 12 between side plates, X44 with a 16T pinion, two meshed 40T gears, 20T pulleys on 60T 5 mm belts, 1.5 wheel pitch, cone base 8.125 below the rollers.
- The wrist leans 8 degrees when placing cones. That swings the cone base over the post, so the claw reaches 46.5 of the 48 allowed.

## Cube shots

Bumper touching the grid, drag coefficient 1.0 (guess), no slip or bounce.

| Shot | Speed, ft/s | Up angle | Over the shelf wall |
|---|---|---|---|
| Claw cube mid | 11.6 | 0 | 2.8 |
| Claw cube high | 12.1 | 0 | 3.2 |

## Checked

- No overlap in the 13 positions, over the full lift and wrist travel in 0.5 in and 5 degree steps with the cube intake at rest and the rules above, or in any step of the start, pickup and handoff moves. Outlines only.
- Highest 74.23 of 78. Furthest 46.54 of 48. Start 48.64 of 54. Rules R103 to R105, G106, G107.

## Open

- Roller gaps and grip need a prototype. The cone taper was estimated.
- Cones come from the shelf only, standing upright.
- Tips at about 0.4 g of braking with a cone high, with estimated weights.
- The handoff needs a prototype: roller timing, and how far a soft cube sags.
- Lift guide fit to the owned Thrifty Elevator Kit, rigging, stops, gearbox mounts, battery removal and wiring.
