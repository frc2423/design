# Owned parts

Off-the-shelf parts from the STEP exports of the 2025 and 2026 robots, one STEP file each. Start here when choosing parts for a new robot.

**Both robots have already been stripped for parts. Ask the team before planning to use any more from them.** Quantities are what each robot model contains, not a shelf count.

- `from-robots/`: 130 parts, by category.
- `other-versions/`: 48 other sizes and replacements, from the manufacturers. Owned only where the table below says so.
- `parts.csv`: part numbers, quantity on each robot, cut lengths and the name in the export. `new_robots` says whether to use the part again, where the team has decided.
- `other-versions.csv` and `routed-parts.csv`: the other sizes, and the belts, chain and rope.

Pictures of every part: [1](preview-1.png), [2](preview-2.png).

## What to use on new robots

The team's answers, 2027-01-01.

| Item | Use |
|---|---|
| Robot controller | Limelight Systemcore. The robots had a roboRIO 2. |
| IMU | CTRE Pigeon 2.0 |
| Cameras | ThriftyBot Thriftiest Cam, TTB-0370, in `other-versions/`. It mounts with four #10 holes on a 1.75 x 1 in pattern. |
| CAN boards | SWYFT CANnect V1, already owned |
| Through bore encoders | REV V1, REV-11-1271 |
| Snap action breakers | Assume 40 A |
| Battery | The generic model in this library, one per robot |
| MAXPlanetary | Many cartridges owned. Assume any combination is possible. |
| Box tube | WCP, 1/16 in or 1/8 in wall. Some REV 1 mm wall is left over. |
| Roller tube | Polycarbonate |
| Hex shaft | 7075 rounded hex, plenty in stock |
| Hex spacers | Common inch sizes in stock. Print others as needed. |
| Gears | WCP |
| 2 in flex wheels | WCP |
| 3 in compliant wheels | Full size AndyMark am-3946. Do not copy the two trimmed ones. |
| Elevator | One Thrifty Elevator Kit owned |
| Tube connectors and gussets | SWYFT. Plenty of the flat plates in stock. |
| Nut strip and tube plugs | WCP, or any brand |
| Energy chain | WCP or generic |
| Chain | #25 only |
| Belts | A tooth count that is a multiple of 5 |

## Before you use a file

- Shafts, tube and rollers are modeled at the longest length cut for the robots. `parts.csv` has every length.
- Files marked `maker's file` came from the manufacturer.
- `ttb-0370-with-camera-view.step` also has the camera's view volume, about 85 x 56 degrees. Use it to check for blocked views, and use `ttb-0370.step` in the robot.
- Some electronics are simplified models. Check mounting holes against the maker's drawing.
- Wheels of different hardness share one shape. UltraPlanetary 3:1 and 5:1 cartridges have the same outside size as the 4:1 file.

## Still unknown

- **Four round spacers,** 9.5 mm OD x 2 in, on the 2026 robot. Bought or printed is not known.
- **Box tube with a 0.094 in wall.** It is on both robots, but not in the team's list of tube it uses.
- **The IMU and camera boards on the 2025 robot** were never identified. Neither will be used again.

## Left out

Treated as team-made, so not in the library: gears and pulleys named "Custom", herringbone gears, the breaker shroud, MK5n Swerve Corners, the Orange Pi 5 case, Configurable Crush Blocks, bristle wheel hubs, four 10_32 Spacers, and the MAXSpline clip and 3 in plates.

Not in either robot model: radio and robot signal light.

| Category | Parts |
|---|---|
| Motors | 6 |
| Motor controllers and power | 9 |
| Control and sensors | 10 |
| Swerve modules | 3 |
| Gearboxes | 15 |
| Gears and sprockets | 7 |
| Wheels | 7 |
| Bearings and bushings | 8 |
| Shafts, spacers and collars | 15 |
| Linear motion | 5 |
| Structure | 19 |
| Fasteners | 26 |
