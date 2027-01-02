# Crescendo alpha

A 2024 test robot: picks a note off the carpet and shoots it into the speaker. As simple as possible, not competition legal. Stage: full 3D version, waiting for Travis's review. Nothing has been built yet.

- 3D design: https://claude.ai/artifact/NKNtCNJGpgNZz251eGrzpm
- Build guide with cut list and parts: https://claude.ai/artifact/BAjrrCSgqKcueueyU3seQV
- 2D sketch, approved 2027-01-02: https://claude.ai/artifact/7XxKtK97pEG1AF5n4vvP8b#crescendo-alpha

- `layout.js` has every number and writes `crescendo-alpha.json` (`node layout.js`). The JSON opens in the `robot-sketch` page.
- Frame: the 2025 robot's drive base, which the team still has for prototyping. Travis wants every alpha robot built on it (2027-01-02).
- No bumper on the intake end (Travis, 2027-01-02: alpha robots don't need bumpers). The 3D version has none at all, because the post gussets sit on the outside of the side rails.
- A 25 degree entry panel and a 52 degree ramp carry the note from the fixed intake to the shooter, which fires out of the opposite end. The sketch calls the intake end the front.
- The ramp clears the swerve modules, which are 8.02 in tall. They are what now sets its height.
- Two printed stands on the frame rail set the ramp angle. `node layout.js 50` redraws everything for another angle.
- Three motors besides swerve: intake and feed together at 4:1, and one on each shooter shaft at 1:1.
- Every laser part has to fit 19.25 x 10.5 in. Simple rectangles can be cut by hand instead, so they don't have to (Travis, 2027-01-02). `layout.js` prints the smallest rectangle round each side plate.

## The 3D version

`python3 "3d/build_3d.py" <3D Builds project folder>` writes the custom parts and assemblies from `crescendo-alpha.json`. It needs `shapely`. Manufacturers' CAD is only in the 3D design itself.

Changed from the sketch:

- Three NEO Vortex motors with SPARK Flex, not Krakens (Travis, 2027-01-02: the team has many of them).
- Each shooter shaft runs through its plate into the Vortex's 1/2 in hex bore, so there is no coupler. Two collars at the bearing end hold it. It can be 19.5 to 21 in long.
- The intake runs 4:1 through two printed 10 DP gears, 12T to 48T, 1/2 in wide (Travis, 2027-01-02: a MAXPlanetary is hard to mount on the end of a long shaft). The motor bolts to the inside of the left plate, above the note's path, and the feed shaft has a bearing in both plates. Gear centers are 3.02 in, 0.02 over exact, for printed teeth. Free speed at the wheels is 266 in/s (calculated). Use a 40 A limit: at stall the pinion's teeth would see about 24 MPa (hand estimate).
- The ramp is one 17 x 18-1/4 in panel, cut with a saw and drilled by hand. It was two laser cut panels.
- A 5 mm HTD belt, 130T and 9 mm wide, drives the front shaft, not a chain (Travis, 2027-01-02: belts for things that rotate continuously). The two 18T pulleys are printed with their flanges and spacer. It has no tensioner, because one plate sets both shaft holes.
- Four laser cut gussets hold the posts. The sketch's 1x2 braces had nothing to bolt to.
- The feed roller is 1/4 in closer to the ramp and the front roller about 0.1 in up and out. The intake motor moved inside the plate. The sketch page still shows the old places.

Checks: every laser part fits 19.25 x 10.5 in unrotated. The only meaningful overlap in the model is the note squeezed by the feed wheels. Belt centers of 11.005 in are 0.02 in under exact for a 130T belt on 18T pulleys. Strength is a rough hand estimate, with no stress test. Wires and the laser's kerf are not in the model.

## Requested by Travis, 2027-01-02

Fixed intake that stays outside the robot. Mostly laser cut plywood, 3D prints, punched tube, lumber and cardboard. No precise shaft lengths. Strength is secondary.

## Not proven

- The note has to bend 25 degrees at the lip and 27 more about 4 in later. Try it with a cardboard ramp first.
- Exit speed assumes the note gets 60% of the wheel's surface speed.
- 2024 size limits in the sketch are from memory. Starting with the intake past the frame is knowingly not legal.
- Speaker and note sizes come from the 2024 game manual.
- Bumpers in the sketch: the 2025 STEP files have none. 1.5 to 6.5 in up and 3.5 in out is a guess. Only the one on the shooting end matters, for the distance to the speaker.
- Where the 2025 electronics sit on the belly pan. The files don't give their place, so 17 x 14.8 in of the pan is kept free up to 7 in.

## 2025 drive base, measured from the STEP export

Inches, Z 0 is the floor. The export keeps the place of parts that occur once; repeated parts were placed by symmetry.

| Item | Size |
|---|---|
| Frame | 26 x 26, two 2x1 tubes on top of each other on each side, 1/8 wall, #10 holes on a 1/2 grid |
| Lower tubes | 15.5 long, 0.75 to 2.75 up |
| Upper tubes | 19 long, 2.75 to 4.75 up |
| Belly pan | 26 x 26, 0.09 thick, 2.66 to 2.75 up, between the two tubes |
| Modules | REV MAXSwerve, 8.02 tall. Wheel centers taken as 1.75 in from the frame edges |
| Battery holder | on one side, 8.5 to 12 from the middle, 0.75 to 4.8 up |
| Cross tube | 2x1 x 24, 3.75 to 4.75 up, 2 to 4 in from the middle. It carried the elevator. The layout works with or without it |

The layout assumes everything above 4.75 in, apart from modules, battery and electronics, has been taken off.
