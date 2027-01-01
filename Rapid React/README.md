# 2423 | Rapid React climber

A 2022 robot that climbs floor, mid, high, traversal with AndyMark climber kits and no powered tilt. A roller intake on the tipping arm side feeds a fixed shooter that fires over the battery side. This is the 2D sketch stage, not yet approved for 3D. Nothing here is ready to cut.

- `climb.html`: the whole climb, to scale. Open it in a browser. Made by `climb.py` from `climb.template.html`.
- Live pages, private to Travis: [climb](https://claude.ai/artifact/RDNLgTT59ehizA6gBgo4J5) and [sketch with notes](https://claude.ai/artifact/TvjjQsqCFDHSbw1xUdBpv9#rapid-react).
- `layout.py`: every shared dimension, and the script that writes `rapid-react.json` for the `robot-sketch` skill.
- `climb.py`: swing calculation and clearance check through the climb. Needs `shapely`.
- `shot.py`: which exit speeds and angles score in the upper hub, by distance.

## How it climbs

1. Two vertical AndyMark 2 stage kits (am-4668, one each side) hook the bar and winch it down to 33.5 in above the robot's floor.
2. Two free-swinging arms on one low pivot catch the bar. They lean 14 degrees forward at rest and fall back by gravity. The bar pushes them aside on its way down.
3. The winches pay out. The robot's weight rolls the arms 32 degrees back onto a stop. The bar is now behind the balance point, so the robot hangs 27 degrees nose down and the telescopes point at the next bar.
4. The kit springs push the telescopes up. The sloped hook slides past the next bar, and the robot settles back under it.
5. The winches pull, the old bar drops out of the arms, and the robot swings under the new bar.
6. During the first swing the intake comes out to 35 degrees from stowed, 7.5 in past the frame. On the way back, about 2 degrees nose down, its crash bar end hits the bar the robot just left. The pivot motor holds it like a brake that slips at about 800 lb in, so it folds in about 12 degrees and stops the swing in one hit. The winches finish the pull, the intake stows while the robot tips, and steps 2 to 5 repeat.

The robot finishes on the arms, so the winches carry no load at the end.

## Layout

+X toward the alliance wall, Z up, inches and degrees, frame center at zero.

| Item | Value |
|---|---|
| Frame | 28 long x 27 wide |
| Telescopes | vertical, tubes at X 3.23, 9 each side of center, 27.1 travel (13.55 a stage; the kit allows 24.5) |
| Tipping arm pivot | (-4.5, 9.5), 25.62 from pivot to bar |
| Bar caught at, then resting at | (2.18, 34.24), then (-12, 34) |
| Next bar, in the robot frame | (2.48, 58.55) |
| Hook | one plate shape used on telescopes and arms |
| Winches | one motor each, 25 in/s. 9:1 from two owned 3:1 MAXPlanetary cartridges is a guess until the spool diameter is known |
| Motors | 14: 8 swerve, 2 climb, intake pivot, intake roller, feed with floor rollers, flywheel |
| Battery | X 11.4, under the shooter |

The kit tubes are 30 in long. The 2 in and 1.5 in tubes are cut to 25, and the 1 in tube to 29.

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
| R103 weight without battery and bumpers | 125 lb | about 125, a guess. **No margin** |
| R104 start height | 52 | 37.93 |
| G106 height in the hangar zone | 66 | 64.7 |
| G107 reach past the frame | 16 | 13.95, intake down |
| Low bar underside, to drive under | 47.1 | 37.93 |
| G108 bumpers above the high bar | only for a moment | below it when hanging still; may pass it at the top of a large swing on the traversal bar |

## Checked

- No overlap in the 17 sketch positions. The intake's swing was stepped every 6 degrees and clears the robot. It reaches furthest when fully down.
- No bar comes closer than 2.5 in to the robot, apart from the hooks, arms and intake it is meant to touch.
- Estimated 16 s from driving in to hanging on traversal. It was 23 s with the intake stowed and the winches taking out the swing, and 37 s waiting for it to settle.
- 16 to 18 s over hook friction from 0.15 to 0.6, motor slip from 650 to 800 lb in, and soft to hard padding. Slower winches cost the most: 20 to 25 s at 20 in/s or when they speed up slowly.
- **Alliance wall:** on the first swing to the traversal bar, the front bumper comes within 0.6 in of the wall. Too close, and still to be solved. Pulling at 35 in/s there gives about 2 in.

## Guesses that matter

- The intake hits the bar with a peak of about 300 to 550 lb, depending on the padding. The crash bar, side plates and pivot still need a stress test for it. Holding 800 lb in takes roughly a third of a Kraken X60's stall torque at 45:1, for under half a second. The real intake ratio is not chosen yet.
- Weight 152 lb with bumpers and battery, balance point (0.67, 8.93). The list is `MASS` in `layout.py`. 1.5 in of error in the balance point moves the next bar about 1.2 in against the telescopes, so the back stop is adjustable.
- Cargo has to center itself from the 18 in intake to the 10.5 in shooter. Angled wheels on the upper roller would help. Not tested.
- Between the upper roller and the first floor roller the ball coasts about 4 in.
- The shot ignores spin and the flywheel slowing down.
- The swing is rigid-body and side view only. It ignores flex, twist between sides, and the jolt when the arms reach the stop.
- Spring force left at the hook. Getting past the bar takes about 11 lb up in total. The kit has three 3.5 lb springs, but how they share the load was not found.
- AndyMark's page gives no load rating. Ask before trusting the kit with a swinging robot.
- Height of the kit's bearing blocks above each tube. 2.8 and 1.2 in are left open.

## Sources

- 2022 manual, sections 5, 7 and 9, read as summaries. Check the rung drawing before building.
- AndyMark [Climber in a Box](https://www.andymark.com/products/climber-in-a-box), and CAD of am-4654 and am-5773.
- Team 6328 used spring hooks that tilt under load and a swing into the next bar: [build thread](https://www.chiefdelphi.com/t/frc-6328-mechanical-advantage-2022-build-thread/398645/69).
