# 2423 | Charged Up R3

A 2023 robot on the 2423 Configurable Drivetrain: an angled lift with a folding cone and cube claw at the front, and a one-roller ground intake under the front of the lift that hands cubes to the claw. Travis approved the sketch on 2027-01-01, and the first 3D version is built: https://claude.ai/artifact/LJ3SpQDgS5Ptm36nj4BXzG (private to Travis). Nothing here is ready to cut.

- `sketch.html`: the side view with every position. Open it in a browser.
- `sketch.py`: every shared dimension, and the script that writes `charged-up-r3.json`.
- `charged-up-r3.json`: the same sketch for the `robot-sketch` skill. Its 2023 field pieces come from `add_2023_field.py`, run on a copy of the skill folder.
- `check_moves.cjs`: overlap and limit check over the full travel. `node check_moves.cjs <robot-sketch folder>`.
- `3d/build_3d.py`: writes every 3D Builds file from the numbers in `sketch.py`. `python3 build_3d.py <folder>`, where the folder already holds the configurable drivetrain and the bought parts' STEP files from the 3D Builds page.
- `estimates.py`: motor, speed and tipping estimates. Weights are guesses.

Two other layouts are only in the git history: a pivoting telescoping arm, and a cube intake at the back that shot cubes itself. Travis preferred the angled lift, then asked for an intake under it that hands off to the claw (2027-01-01).

## Layout

+X forward, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 27.2 wide x 26 long, bumper offset 0.25 front, ground clearance 1 |
| Lift | 41 degrees, two sliding stages of 19.69, rails 31 long |
| Wrist pivot, lift down | (9.6, 28.44), travel -60 to 90 |
| Cube intake pivot | (9.99, 9.46), 0 on the floor, 90 at the handoff, 112 folded for the start |
| Motors | 8 swerve, X60 lift 12:1, X60 wrist 60:1, X44 claw, X60 cube pivot 60:1, X44 cube rollers |

| Position | Lift travel | Wrist | Cube intake |
|---|---|---|---|
| Start | 0 | 90 | 112 |
| Cube from the floor | 0 | 90 | 0 |
| Intake up, its rest pose | 0 | 90 | 62 |
| Handoff | 4 | -60 | 90 |
| Cube mid | 0 | 90 | 62 |
| Cube high | 20 | 90 | 62 |
| Cube from the shelf | 14.75 | 55 | 62 |
| Cone from the shelf | 28.29 | 0 | 62 |
| Carry cone | 0 | 90 | 62 |
| Cone low | 5 | -25 | 62 |
| Cone mid | 21.09 | 8 | 62 |
| Cone high | 39.38 | 8 | 62 |

## Handoff

The claw's cube rollers face the open side of the intake, 2.8 from the intake roller's center, so 0.3 apart. The cube moves 4.3 straight across. `sketch.py` finds the intake pivot from the floor pose and the handoff pose, so changing either one moves the pivot.

Order: intake up to 62, lift up 4, intake to 90, claw down to -60, rollers across, then the same back.

Software rules:

- Lift up 4 before the intake goes past 85.
- Lift up 5 before the claw goes below 15 with the intake at rest. In 3D, the claw's cube belt touches the bash bar below that.
- Intake out of its start fold before the lift goes above 4.

## Rollers

Every claw roller uses AndyMark am-3946 compliant wheels, 3 x 1 in, at Travis's request.

- **Claw:** three identical rollers. Cone bay centers 5.0 apart, 2.0 open. Cube bay 8.32 open. The middle roller turns opposite to the other two, so motor direction picks the piece. Belts are 60T, and 185T from the front roller to the cube roller, on the left side.
- Kept from `practice intake`: 12 between side plates, X44 with a 16T pinion, two meshed 40T gears, 20T pulleys on 60T 5 mm belts, 1.5 wheel pitch, cone base 8.125 below the rollers.
- The wrist leans 8 degrees when placing cones. That swings the cone base over the post, so the claw reaches 46.5 of the 48 allowed.

## Ground intake

Travis asked for a lighter, simpler version on 2027-01-01: one polycarbonate roller and a bash bar, like the 2026 robot. Measured from the 2026 STEP export:

| Item | 2026 | Here |
|---|---|---|
| Roller tube | 2 OD x 24.5 long | 2 OD x 14.5 long |
| Bash bar | 2 x 1 tube, 27 long | 2 x 1 tube, 15 long |
| Bar from roller | 0.91 ahead, 2.85 above | 0.9 ahead, 2.85 above |
| Side plates | 1/4 | 1/4 polycarbonate |
| Roller pulleys | 16T to 30T, belt each side | 16T to 30T, one 100T belt |

- The other side of the pinch is a scoop, one bent 1/8 polycarbonate sheet. It is 8.25 from the roller, the same squeeze as the claw.
- About 6 lb moving against about 9.5 with two rollers, both estimates.

- 3D stress estimates: the polycarbonate plates alone folded sideways at about 10 lbf each, so 1/4 7075 arms now run from the shaft collar to just past the tie. With them, the bar takes about 315 lbf from the front before the plates buckle and about 58 lbf from the side before they yield. Treat the plates as swap parts and keep spares.

## Lift and shaft mounts in 3D

Travis asked for these on 2027-01-01, after the first 3D version.

- Eight bearing blocks, the same four WCP-0897 and four WCP-0199 as the 2025 robot's model. Travis has the four WCP-0199 and asked to use them (2027-01-01).
  - Mast to middle stage: WCP-0897, clamped at 29.25 along each mast rail and 1.75 along each stage rail. Gap between tubes 0.5.
  - Middle stage to carriage: WCP-0199, plugged into the top end of each stage rail and the bottom end of each carriage rail. Gap 0.25, so the carriage rails moved out to 10.35 from the middle. The stage tubes are 30 long and the carriage tubes 29.5.
  - At full lift the blocks are 7.8 apart on the first pair and 9.8 on the second.
- Each top chain axle is held by a 1/4 7075 plate on the outside of the rail, with a bearing in the plate and one in the printed block (Travis's comment, 2027-01-01). Estimate 2.65 (target 2) for a 260 lbf chain pull on one side with the plate taking all of it. That pull is the lift motor at about 80 A stator. At stall it could pull several times harder, so limit the current.
- The second stage is pulled by a closed loop of 4 mm Dyneema on each side, over a 2025-style rope pulley at each end of the middle stage. One strand is clamped to the fixed rail and the other to the carriage, so it pulls both ways. Four pulleys, and the 2025 model has two. The first stage keeps its #25 chain.
- Rope mounts, redrawn on 2027-01-02 so that the shop can make them: flat laser-cut plate and Onyx prints, no machined parts. Each pulley lies flat between two 1/4 6061 plates, on the same 1/4 x 7/8 shoulder bolt as the 2025 robot (WCP-0474). An Onyx block fills the height to the rail and an Onyx spacer behind the pulley keeps the gap. A 2-1/2 screw runs through the whole stack into nut strip, or at the top into the bearing block. Like the 2025 mounts, both ends of the axle are held and the screws are spread along the rail. Unlike them, the rope's pull runs along metal plate.
- Lying flat, the pulleys sit over the rail and only 1.36 above its top. Upright prints like the 2025 ones were tried first, because the rope here runs beside the rail: they twisted and came out at 0.2 to 0.5 against a target of 2.
- Rope ends: one Onyx arm on the fixed rail with a knot on each side of it, and one Onyx lug on the carriage with a window for both knots. Slotted 1/8 laser-cut shims behind a knot tighten the rope. Print the four rope blocks, the arms and the lugs solid, with 6 walls, on the side the model marks.
- Rope loads: 1500 N (340 lbf) on a pulley, 750 N in each strand. That is the lift motor at about 80 A stator with one side taking all of it, plus hand tension. Estimates for a brief pull, all against a target of 2: plates 4.2 and up, bottom block 4.4, top block 2.5, arm 4.2, lug 3.8. They leave out the screws, the threads in the plates, shock loads and a stalled motor. The plates are each tested with two thirds of the pull. A badly printed top block could break at the full load, so pull-test one print first.
- The claw and the ground intake each bolt to two REV-21-2581 two-piece MAXSpline collars, six #10-32 a side. Their plates are open at the back by 1.5, so they slide forward off the shaft. The shaft, collars, sprocket and bearings stay on the robot. Four collars, and the 2026 model has two.
- Joints, from Travis's comments on 2027-01-01:
  - The frame is 27.2 wide, so the side rails sit right under the lift's posts and rails, all centered at 13.1 from the middle.
  - A 1/4 aluminum base plate ties each post to the side of its frame rail. It fills the 1/4 bumper gap, so it needs flat head screws, and the widest point of the frame is 27.7.
  - Each post has a WCP-0374 tube plug in both ends. Each gusset holds its post with seven screws, three into the plug, and its rail with six.
  - Nut strip (WCP-0336) or tube plugs replaced every small aluminum angle. See the plug count below.
- Stress estimates with the open plates: intake arm 1.84 from the side and 1.63 from the front (target 1.5), claw plate 2.29 (target 2, for 25 lbf down and 5 lbf sideways on one plate).

## Cameras, screws and wires in 3D

Travis asked for these on 2027-01-01. `3d/hardware.py` holds them, and `build_3d.py` runs it.

- Cameras: three Thriftiest Cams (TTB-0370) on printed mounts with nut strip behind them. One on the front of each front post, 11.5 up, turned 20 degrees out and 12 up. One on the back of the rear tie, 10.3 up, looking back and 8 up. The view was checked as an 85 x 56 degree cone with the lift down: the resting ground intake clips a corner of both front views, and the battery and the middle stage tie clip the edge of the rear one. Other positions are not checked. The 2023 tags are 18.2 up at the grids and 27.4 at the substations.
- Screws: #10-32 into nut strip or tube plugs wherever a tube is involved, nylocks on the shaft collars, heat-set inserts in prints, REV shaft end screws on the shafts. Every tube that a through screw squeezes has a block inside. 70 pieces of nut strip, 208 in all. 18 tube plugs for 2 x 1 (the robot models show 11) and 11 for 1 x 1.
- Off the 1/2 grid, so match drilled: the middle stage's rails and tie, at the tie, both rope mounts and the chain clamps. Also drill on a press: the #10-32 threads and countersinks in the rope plates. The carriage's bearing blocks roll where the grid's holes are.
- The belly pan gets holes for the power hub, breaker, battery tray, gyro and Systemcore.
- Lift wires: 12 AWG on 40 A breakers and CAN to the lift, wrist and claw motors. CAN runs Systemcore, lift, wrist, claw. From the pan up the left front post, under the rail, through the gap beside the stage at 25.7 along it, and into a 1 in wide energy chain on a tray above the left rail. Then down an arm to the carriage tie. The claw's wires run inside the left carriage rail and through the hollow wrist shaft, so they twist there instead of stretching.
- Tightest 12 AWG bend is at least 0.308 (limit 0.307).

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
- One roller against a fixed scoop needs a prototype first. The cube has to slide or roll along the scoop.
- The handoff needs a prototype: roller timing, and how far a soft cube sags.
- Stand-ins: the three MAXPlanetary gearboxes. Belts, chains and pulleys have no teeth. Also nylocks, flat heads, inserts, odd screw lengths, motor plugs and the energy chain.
- No hard stops yet on the lift, wrist or intake, and nothing but motor brake mode holds the lift up.
- Plates are not lightened. That waits for the design review.
- 18 compliant wheels needed, and the robot models show 14.
- The rope's rated strength, and what a knot takes off it, are not checked. Test a knotted piece, or use spliced eyes. The tension to set is a guess.
- The shoulder bolts, the drilled tension screw and the knots are drawn to size. The tension screw has to be made.
- Stops, battery strap, zip ties, grommets and shaft spacers.
- Wires still to draw: drivetrain, ground intake, battery leads, radio, and the cameras' USB cables.
- The radio and the signal light have no screws drawn yet.
- The printed camera mounts and cable tray plates have no stress estimate.
