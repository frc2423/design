# 2423 | Charged Up R3

A 2023 robot on the 2423 Configurable Drivetrain, with an intake designed from scratch. This is the 2D sketch stage. Nothing here is ready to cut.

- `sketch.html`: the side view with every position. Open it in a browser.
- `sketch.py`: every shared dimension, and the script that writes `charged-up-r3.json`.
- `charged-up-r3.json`: the same sketch for the `robot-sketch` skill. Its 2023 field pieces come from `add_2023_field.py`, run on a copy of the skill folder.
- `numbers.py`: motor, speed and tipping estimates. Weights are guesses.

## Two versions

Travis asked for a floor pickup version on 2027-01-01. Neither layout is approved for 3D yet. Both carry the same intake.

- **Floor pickup:** `floor.py` and `charged-up-r3-floor.json`. Section below.
- **Shelf only:** `sketch.py` and `charged-up-r3.json`. The sections after it.

## Floor pickup, pivoting telescoping arm

| Item | Value |
|---|---|
| Shoulder | (-6, 36), arm from -58 to 26 degrees |
| Arm | Shoulder to wrist 30 pulled in, slide 23, rails 31 long, 8 overlap |
| Motors besides swerve | 2 X60 shoulder at 150:1, 1 X60 slide, 1 X60 wrist, 1 X44 intake |
| Carry height | 37.8 |
| Highest and furthest | 77.2 of 78, and 46.8 of 48 with cone high |

- **The slide needs a software limit.** At full slide the arm passes the 48 in limit below about 22 degrees. A level arm may slide out 18.9. `floor.py` prints the limit by angle.
- After picking up a cube, raise the intake to the floor cone pose, then fold. Moving all joints at once from the cube pose hits the bumper.
- It takes upright cones only. A tipped cone lies too low for the 2 in rollers.
- `check_moves.cjs` steps the moves between carry and each position.

## Shelf only layout

+X forward, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 28 wide x 26 long, bumper offset 0.25 front, ground clearance 1 |
| Lift | 41 degrees, two sliding stages of 21, rails 31 long, 10 overlap |
| Wrist pivot, lift down | (10.0, 31.5), travel -35 to 90 |
| Motors | 8 swerve, 1 X60 lift at 12:1, 1 X60 wrist at 60:1, 1 X44 intake |

| Position | Lift travel | Wrist |
|---|---|---|
| Start and carry | 0 | 90 |
| Cone from the shelf | 27.25 | 0 |
| Cube from the shelf | 12.55 | 45 |
| Cone low | 0 | -25 |
| Cone mid | 23.63 | 0 |
| Cone high | 42 | 0 |
| Cube mid | 0 | 90 |
| Cube high | 20 | 90 |

## Intake

Three identical rollers of 2 in flex wheels. Cone bay centers 4.0 apart, 2.0 open. Cube bay centers 10.24 apart, 8.24 open. The middle roller turns opposite to the other two, so motor direction picks the piece.

Kept from `practice intake`: 12 between side plates, X44 with a 16T pinion, two meshed 40T gears, 20T pulleys on 60T 5 mm belts, 1.5 wheel pitch. A 160T belt drives the cube roller. The smaller front roller raises the reach margin at high from 0.13 to 1.30.

## Checked

- No overlap in the nine positions, or over the full lift and wrist travel in 0.25 in and 2.5 degree steps. Outlines only.
- Highest 77.05 of 78. Furthest 46.76 of 48. Start 49.5 of 54. Rules R103 to R105, G106, G107.

## Open

- Roller gaps and grip need a prototype. The cone taper was estimated.
- Cube toss of about 9 ft/s ignores drag, bounce and slip.
- Tips at about 0.4 g of braking at full reach, with estimated weights.
- Lift guide fit to the owned Thrifty Elevator Kit, rigging, stops, wrist gearbox mount, battery removal and wiring.
