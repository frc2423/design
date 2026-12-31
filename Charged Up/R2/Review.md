# 2423 | CHARGED UP R2

Open 2423-R2-Motion.solidcraft. Set **Stroke** in mm and **Wrist** in degrees. Motion.ts rebuilds in an empty SolidCraft design. All stock and purchased quantities are provisional. Keep every reference out of production mass and fabrication exports.

## Layout and operation

R1 needed three slides to reach high. A short pivot at the previous stop could adjust pitch but would leave the 2-slide version about 14 in short. The new twin arms carry the intake on the remaining stop tube and fold the throat above the pivot. One command drives both slide displacements equally. A second rotates the head around the transverse shaft. There are no simulated motor dynamics or software interlocks.

Keep +X forward, +Y left and floor Z zero. The standard 26 long × 28 wide 2423 frame and bumper envelope come from R1 and the saved drivetrain export. Module, electronics and bumper blocks remain approximate. Mast slope is 41° above horizontal. Six hollow 31 × 2 × 1 rails at 0.0625 nominal wall. Fixed, intermediate and carriage centerlines are at ±13.1, ±11.6 and ±10.1 in. Two 22 in relative slides leave 9 in overlap apiece at full travel. Each pair of 3.75 in guide envelopes then has 1.25 in between adjacent ends. Confirm the guide footprint against the [Thrifty Bot two-stage kit](https://www.thethriftybot.com/products/thrifty-elevator-stage-kit) before cutting. The chain, rope and sheave lanes show packaging. Sprocket supports, anchors, spring and tension hardware still need design. Review the [cascade sequence](https://star.frcdesign.org/learning-course/stage2/2d/introduction/) against the actual kit.

|Pose|Stroke mm|Wrist deg|What to check|
|---|---:|---:|---|
|Folded|0|90|45.81 in tall, non-bumper bodies inside frame|
|Forward|0|0|X 22.99 at roller midpoint, leading axle Z 26.65|
|Down|0|−35|Leading axle 16.81 above floor, no floor pickup claim|
|Middle|613.65|0|X 41.23, front axle Z 42.50|
|Shelf|729.80|0|X 44.68, front axle Z 45.50|
|High|1117.60|0|X 56.20, front axle Z 55.52|

At the zero-stroke pivot (8.50, 0, 26.65) the arm extends 14.493 forward and 8.50 up to the tube, a true 16.802 center distance. Positive wrist angle lifts the throat. Set stroke low before tilting down. Bring the wrist to zero before extending to high. Move into the grid only after lifting clear. Using the practice 8.125 in offset below the front axle, projected cone base clearance over the 34 and 46 in nodes is 0.375 and 1.392 in. Confirm capture, pose, compliance, release and withdrawal physically. The 39.75 in high-node setback leaves a nominal 0.35 in bumper gap. See the [2023 FIRST manual](https://firstfrc.blob.core.windows.net/frc2023/Manual/HTML/2023FRCGameManual.htm).

**The full rectangular range of the controls is invalid.** At 0° and full stroke the leading wheel reaches X 60.868, only 0.132 in inside the extension limit. At −27° full stroke would exceed that limit. Travel.csv rotates neutral head body bounding boxes about the pivot, treats roller discs as circles and adds the projected lift. It samples 1° intervals and caps stroke at 44 in, X 61 and Z 78. The lowest ceiling is 1085.2 mm. Allow additional margin for tolerances, control overshoot, wire loops and flex. Verify actual geometry before setting software limits. Checks.json records 14 discrete native interference tests, not a continuous swept-solid analysis.

## Wrist and intake

* Budget one wrist motor and 60:1 inline reduction on the carriage. A 16T to 48T open 5 mm pitch belt drives the 0.75 in transverse shaft at 1/180 motor speed in the same sense with a nonreversing reducer. Output torque is 180 times input times combined efficiency. Use a nominal 80T × 15 mm belt at 117.22 mm centers, 154.9° small-pulley wrap. Verify hub torque capacity, tension adjustment, shaft retention and hard stops. Pulley discs and straight belt spans are pitch references. Gearbox and motor are space reservations. At neutral each kg at the throat adds 3.61 N·m static moment. Weigh the complete head, include arm inertia and impact, and validate braking under loss of power.
* Keep the practice X44, two 40T gears with 16T pinion, two 20T equal-pulley 60T HTD5 loops at 100 mm centers and opposing 0.4 motor-speed outputs. Keep 12 inside, 5.5 true shaft spacing at 14° and six 4 × 1 wheels per shaft at 1.5 pitch. These are the final practice hardware stack dimensions. Axles use clearance cylinders in place of hex stock. Reconcile the final races, shims, washers and threaded engagement before release.
* Remove the rear 12 in 2 × 1 tube. Keep the hollow cone stop with two end blocks. Nominal tube saving is (2 − 1.875 × 0.875) × 12 = 4.3125 cubic inches, about 191 g of aluminum. No net robot weight reduction is assumed. Check torsional deflection and whether the roller bearings stay parallel during an off-center pickup. The new wrist loads enter the stop adapters. Verify the adapter bolt lands and add positive block retention before manufacture.
* Check team stock first. Plan laser-cut aluminum for the two 1/4 in wrist arms and 3/16 drive and 1/8 idle cheek plates. Bore and deburr seats to the chosen hardware. Consider printed spacers for unloaded positions after a fit test. Use actual inventory for purchased drives, roller parts and kit components. This is an interface model. Brakes, encoders, stops, detailed fasteners, electrical service paths, tip stability, tube fastening, complete rigging and production drawings remain open.
