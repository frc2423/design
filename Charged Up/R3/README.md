# 2423 | Charged Up R3

A 2023 robot on the 2423 Configurable Drivetrain: an angled lift with a folding cone and cube claw at the front, and a separate floor cube intake at the back. This is the 2D sketch stage, not yet approved for 3D. Nothing here is ready to cut.

- `sketch.html`: the side view with every position. Open it in a browser.
- `sketch.py`: every shared dimension, and the script that writes `charged-up-r3.json`.
- `charged-up-r3.json`: the same sketch for the `robot-sketch` skill. Its 2023 field pieces come from `add_2023_field.py`, run on a copy of the skill folder.
- `check_moves.cjs`: overlap and limit check over the full travel. `node check_moves.cjs <robot-sketch folder>`.
- `estimates.py`: motor, speed and tipping estimates. Weights are guesses.

A pivoting telescoping arm was also sketched. Travis preferred the angled lift on 2027-01-01, so it is only in the git history.

## Layout

+X forward, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 28 wide x 26 long, bumper offset 0.25 front, ground clearance 1 |
| Lift | 41 degrees, two sliding stages of 19.69, rails 31 long |
| Wrist pivot, lift down | (9.6, 28.44), travel -25 to 90 |
| Cube intake pivot | (-10.5, 9.4), 117 degrees from floor to stowed |
| Motors | 8 swerve, X60 lift 12:1, X60 wrist 60:1, X44 claw, X60 cube pivot 60:1, X44 cube rollers |

| Position | Lift travel | Wrist | Cube intake |
|---|---|---|---|
| Start, and carry cone | 0 | 90 | 117 |
| Cube from the floor | 0 | 90 | 0 |
| Carry cube | 0 | 90 | 80 |
| Floor cube mid and high | 0 | 90 | 110 |
| Cone from the shelf | 28.29 | 0 | 117 |
| Cone low | 0 | -25 | 117 |
| Cone mid | 21.09 | 8 | 117 |
| Cone high | 39.38 | 8 | 117 |
| Cube from the shelf | 14.75 | 55 | 117 |
| Claw cube mid | 0 | 90 | 117 |
| Claw cube high | 20 | 90 | 117 |

## Rollers

Every roller uses AndyMark am-3946 compliant wheels, 3 x 1 in, at Travis's request.

- **Claw:** three identical rollers. Cone bay centers 5.0 apart, 2.0 open. Cube bay 8.32 open. The middle roller turns opposite to the other two, so motor direction picks the piece. Belts are 60T, and 175T to the cube roller.
- **Cube intake:** two rollers, 11.24 apart, 8.24 open. They reverse to shoot.
- Kept from `practice intake`: 12 between side plates, X44 with a 16T pinion, two meshed 40T gears, 20T pulleys on 60T 5 mm belts, 1.5 wheel pitch, cone base 8.125 below the rollers.
- The wrist leans 8 degrees when placing cones. That swings the cone base over the post, so the claw reaches 46.5 of the 48 allowed.

The cube intake sits at the back because the lift moves forward as it rises. At the front, the lift's crossmembers and the claw would hit it.

## Cube shots

Bumper touching the grid, drag coefficient 1.0 (guess), no slip or bounce.

| Shot | Speed, ft/s | Up angle | Over the shelf wall |
|---|---|---|---|
| Floor cube mid | 11.9 | 50 | 4.3 |
| Floor cube high | 18.6 | 50 | 3.2 |
| Claw cube mid | 11.6 | 0 | 2.8 |
| Claw cube high | 12.1 | 0 | 3.2 |

## Checked

- No overlap in the 13 positions, over the full lift and wrist travel in 0.5 in and 5 degree steps with the cube intake stowed, or while the cube intake swings. Outlines only.
- Highest 74.23 of 78. Furthest 46.54 of 48. Start 48.64 of 54. Rules R103 to R105, G106, G107.

## Open

- Roller gaps and grip need a prototype. The cone taper was estimated.
- Cones come from the shelf only, standing upright.
- Tips at about 0.5 g of braking with a cone high, with estimated weights.
- The lift and the cube intake swing were checked one at a time, apart from three fixed intake angles.
- Lift guide fit to the owned Thrifty Elevator Kit, rigging, stops, gearbox mounts, battery removal and wiring.
