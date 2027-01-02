# 2423 | Rapid React climber

A 2022 robot that climbs floor, mid, high, traversal with AndyMark climber kits and no powered tilt. A roller intake on the tipping arm side feeds a fixed shooter that fires over the battery side. Travis approved the 2D sketch on 2027-01-01, and the first full 3D version is built. Nothing here is ready to cut.

- 3D model, private to Travis: [Rapid React robot](https://claude.ai/artifact/5KFAFVwVpNsKJw2grYW6Jh). Its generator is in `3d/`, described below.
- `climb.html`: the whole climb, to scale. Open it in a browser. Made by `climb.py` from `climb.template.html`.
- Live pages, private to Travis: [climb](https://claude.ai/artifact/RDNLgTT59ehizA6gBgo4J5) and [sketch with notes](https://claude.ai/artifact/TvjjQsqCFDHSbw1xUdBpv9#rapid-react).
- `layout.py`: every shared dimension, and the script that writes `rapid-react.json` for the `robot-sketch` skill.
- `climb.py`: swing calculation and clearance check through the climb. Needs `shapely`.
- `shot.py`: which exit speeds and angles score in the upper hub, by distance.

## How it climbs

1. Two vertical AndyMark 2 stage kits (am-4668, one each side) hook the bar and winch it down to 33.5 in above the robot's floor.
2. Two free-swinging arms on one low pivot catch the bar. They lean 14 degrees forward at rest and fall back by gravity. The bar pushes them aside on its way down.
3. The winches pay out. The robot's weight rolls the arms 32 degrees back onto two stops, one a side. The bar is now behind the balance point, so the robot hangs 27 degrees nose down and the telescopes point at the next bar.
4. The kit springs push the telescopes up. The sloped hook slides past the next bar, and the robot settles back under it.
5. The winches pull, the old bar drops out of the arms, and the robot swings under the new bar.
6. The winches pull all the way up during the first swing, with the intake held 24 degrees out from stowed. On the way back the bar the robot just left meets the intake's side plates about 12.8 in from their pivot and pushes them round it. The pivot motor holds like a brake that slips at about 1400 lb in, so it takes the energy out of the swing (Travis, 2027-01-02: use the pivot motor to dampen the hit). The intake stows while the robot tips, and steps 2 to 5 repeat.

The robot finishes on the arms, so the winches carry no load at the end.

## Layout

+X toward the alliance wall, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 28 long x 27 wide |
| Telescopes | vertical, tubes at X 3.5, 9 each side of center, 27.1 travel (13.55 a stage; the kit allows 24.5) |
| Tipping arm pivot | (-4.5, 9.5), 25.62 from pivot to bar |
| Bar caught at, then resting at | (2.18, 34.24), then (-12, 34) |
| Next bar, in the robot frame | (2.48, 58.55) |
| Hook | one plate shape used on telescopes and arms |
| Winches | one Kraken X60 each, 5:1 MAXPlanetary, 40 in/s. AndyMark's own spool, rope 1:1 to the hook |
| Motors | 15: 8 swerve, 2 climb, intake pivot, intake roller, feed with floor rollers, 2 flywheel |
| Battery | X 11.4, under the shooter |

The kit tubes are 30 in long. They are cut to 26.6 (2 in), 22.8 (1.5 in) and 26.9 (1 in), so the inner tubes stop just above the winch kit's cross bolt.

**Why not the kit's own hooks:** measured from AndyMark's CAD, am-5773 reaches about 2.9 in past the bar center and am-4654 about 2.2 in. The robot would have to be pushed about 3.8 or 3.0 in aside to get past the next bar. This hook needs 1.8 in, about 10 lb sideways.

## Intake and shooter

Same structure as the team's 2026 robot, measured from its STEP export, and resized from that game's small ball to the 9.5 in cargo.

| Item | 2026 | Here |
|---|---|---|
| Intake pivot | one MAXSpline across the frame, 7.4 up, 2.4 inside the frame | the same |
| Lower roller | 2 in tube | 2 in tube at (-25.5, 9.9) when down |
| Upper roller | 1.25 in | 3 in compliant wheels at (-19.3, 15.5), 14 wide |
| Crash bar | 2x1 across the front | the same |
| Reach past the frame | 11.9 | 13.95 |
| Shooter plates | two, 15 apart | two, 10.5 apart, for one ball at a time |
| Flywheel | 4 in | 4 in at (11.5, 23.45), hood radius 10.5 |
| Path | in one side, out the other | the same |

The intake swings 78 degrees and stows inside the frame. When down, pads on its side plates rest on the top of the rear bumper. When stowed, a stop on each arm tower holds the side plates, as a backup if the hit pushes the intake all the way in. Two driven floor rollers carry cargo between the tipping arms to a 4 in feed wheel. The robot holds two: one under the flywheel, one on the floor rollers. The tipping arms moved out to 11.25 each side of center, and each turns on its own short axle, so cargo passes between them.

The hood is fixed in use and bolts at 66 to 80 degrees above level, drawn at 72. Distances are bumper to hub center; the fender is about 34.

| Hood | Closest shot | At 82 in |
|---|---|---|
| 70 | 58 in | 24.5 to 27.5 ft/s |
| 72 | 54 in | 25 to 28.5 ft/s |
| 74 | 46 in | 26 to 29.5 ft/s |
| 80 | 34 in, against the fender | 31.5 to 38 ft/s |

## Limits, 2022 manual

| Rule | Limit | Design |
|---|---|---|
| R103 weight without battery and bumpers | 125 lb | about 106, added up from the 3D model. Modules, wires and screws in it are guesses |
| R104 start height | 52 | 37.93 |
| G106 height in the hangar zone | 66 | 64.7 |
| G107 reach past the frame | 16 | 13.95, intake down |
| Low bar underside, to drive under | 47.1 | 37.93 |
| G108 bumpers above the high bar | only for a moment | below it when hanging still; may pass it at the top of a large swing on the traversal bar |

## Checked

- No overlap in the 17 sketch positions. The intake's swing was stepped every 6 degrees and clears the robot. It reaches furthest when fully down.
- No bar comes closer than 2.5 in to the robot, apart from the hooks, arms and intake it is meant to touch.
- Estimated 17 s from driving in to hanging on traversal, with the winches at 40 in/s. Over 18 cases (hook friction 0.15 to 0.45, contact stiffness, winch acceleration) the middle one took 17 s and the slowest 22 s. An earlier 15 s was wrong: the winches coasted past the end of their travel in that calculation.
- Keep the intake at 24 to 26 degrees for the landing. From about 28 degrees the bar hits it end-on, with 170 to 470 lb toward the pivot.
- The winches have to reach that speed quickly. Slow winches or a badly timed pull add 5 to 15 s.
- Alliance wall: the front bumper passes about 2.2 in away on the swing to the traversal bar.

## Guesses that matter

- The bar pushes on the intake with a peak of about 166 lb in the normal case and 172 lb in the worst one, of which up to 75 lb points at the pivot. Slipping at 1400 lb in takes about half of a Kraken X60's stall torque at 45:1, so the motor needs a torque limit in the code. Its heat was not checked.
- The sketch still assumes 152 lb and a balance point of (0.67, 8.93), from `MASS` in `layout.py`. 1.5 in of error in the balance point moves the next bar about 1.2 in against the telescopes, so the back stop is adjustable.
- Cargo has to center itself from the 18 in intake to the 10.5 in shooter. Angled wheels on the upper roller would help. Not tested.
- Between the upper roller and the first floor roller the ball coasts about 4 in.
- The shot ignores spin and the flywheel slowing down.
- The swing is rigid-body and side view only. It ignores flex, twist between sides, and the jolt when the arms reach the stop.
- Spring force left at the hook. Getting past the bar takes about 11 lb up in total. The kit has three 3.5 lb springs, but how they share the load was not found.
- AndyMark's page gives no load rating. Ask before trusting the kit with a swinging robot.
- Height of the kit's bearing blocks above each tube. 2.8 and 1.2 in are left open.

## The 3D model

`3d/build_3d.py FOLDER` writes every custom part and assembly for 3D Builds from the numbers in `layout.py`. FOLDER is the design's project folder, which also holds the configurable drivetrain and the bought parts' STEP files (take both from the design itself). `3d/wires.py` lists the cables for the `robot-wiring` tool, and `3d/stress.py FOLDER` writes the stress tests. In this model +Y is the front.

Checked on 2027-01-02:

- All ten match positions, and each joint alone at 14 places through its travel: no overlaps, apart from the makers' own files. This is the quick check. The exact one passed on the frame, intake and cargo path alone, and ran out of time on the whole robot.
- A 9.5 in cargo in steps from the carpet to the shot. It touches only rollers, wheels, ramp, hood and guides. With two held, the intake has to sit 12 degrees down.
- Stress, in 6061: arm tower with the intake landing (3.7 against buckling, target 1.5), arm tower with the robot hanging and twice the still load on the stop (3.3, target 2), hook (7, target 2).
- **Intake landing**: the side plates stay solid 1/4 in polycarbonate (Travis, 2027-01-01 and again 2027-01-02). One plate alone buckles at 0.15 of the load, and the pair joined by the crash bar at 0.77. A printed Onyx rib, screwed on the outside of each plate, brings the pair to 1.8 against buckling and 2.2 in strength (target 1.5), with three quarters of the load on one plate. `3d/landing_check.py` writes this test. It counts the rib as glued on, so the real margin is lower.
- **Back stops** (Travis, 2027-01-02: didn't trust them when the robot swings): each was a sleeve on one 1/4 in bolt sticking out of the tower, and the bolt would have bent. Each is now a 2x1 tube held at both ends with two screws, by the tower and the hopper plate, 7 in up the arm. Each takes about 141 lb hanging still. An Onyx pad on it sets the angle: swap it for a thicker or thinner one. They sit below the arc of the roller motor.
- **Shooter** (Travis, 2027-01-02): one plate design on both sides, with a flywheel motor inside each. Both drive one flywheel shaft, so one has to run reversed. The feed motor stays outside, because inside it would be in the cargo's path.
- **Upper roller** (Travis, 2027-01-02: the 14 in tube was heavy): two printed blocks, screwed to nut strip in the crash bar, hold its plates.
- **Shooter uprights** (Travis, 2027-01-02: add structure for stiffness): the four posts are 1/8 in wall tube now, each with a flat gusset at its foot. Two cross tubes and a brace plate keep the front pair square. By frame formulas the front pair alone gets about 35 times stiffer side to side. That assumes tight joints, so a real robot will gain less. The battery still lifts out over the front bumper, with 0.35 in to spare under the lower cross tube.
- **How it's made** (Travis, 2027-01-02: no 3 axis metal machining, only flat laser cut parts and Onyx prints): every custom metal part is flat 6061 plate cut by laser, with holes drilled to size, or stock tube cut to length. 7075 was dropped because it is poorly suited to laser cutting. Pulleys, roller plugs, stops and the battery tray are Onyx prints. The polycarbonate plates, ramp, hood and guides are flat cut sheet, and the last three are then bent. The swerve corners, lowering blocks and bumper spacers come from the shared drivetrain, which lists them as prints.
- Ribs are 0.28 in wide, 0.14 in each side of the center line between holes, on the shooter and hopper plates. The arm towers keep wider ribs for the landing.

Still open:

- Screws, nut strips and rivets are not drawn. Their holes are.
- The roller motor's wires across the intake pivot are not drawn. The motor ends of the other wires are simplified.
- The MAXPlanetary gearboxes are stand-ins with REV's outside size. Pulley teeth are smooth.
- If power is lost during the climb, nothing but motor drag holds the winches. The robot is only held passively once it hangs on the tipping arms.
- Not tested: side loads on the intake and arms, the crash bar's screws, repeated hits.
- Alloy, plate thickness and lightening need the team's review before anything is cut.

## Sources

- 2022 manual, sections 5, 7 and 9, read as summaries. Check the rung drawing before building.
- AndyMark [Climber in a Box](https://www.andymark.com/products/climber-in-a-box), and CAD of am-4654 and am-5773.
- Team 6328 used spring hooks that tilt under load and a swing into the next bar: [build thread](https://www.chiefdelphi.com/t/frc-6328-mechanical-advantage-2022-build-thread/398645/69).
