# 2423 • Charged Up | R1 interface review

Open **2423 R1.solidcraft** and change **Stroke** in mm. **High.solidcraft** is the same model saved extended. Edit the stowed master for future work. Layout.ts rebuilds in a blank SolidCraft run_script session. Its layout constants use inches. Cheek controls drive plate stock in mm. Use Reach.html offline to compare field positions. All 96 bodies are layout references. No fabrication or mass export.

## Decision

Target upright cones from the double substation, carried and placed with a fixed-pitch intake. No ground pickup or cube grip claim. The 2023 [695 discussion](https://www.chiefdelphi.com/t/what-are-your-favorite-robots-that-mastered-mechanical-efficiency/525130) motivated a single commanded motion. A vertical lift leaves the throat at X 8.15 and needs a second reach mechanism. With two sliding interfaces at 21.23 in each the tilted option reaches X 40.20, near middle, but falls 16 in short of high. Three give X 56.20. That trades an additional moving frame and cable stage for a fixed wrist. A mid-only build can omit the added slide after reworking the carriage width.

## Shared dimensions

+X forward, +Y left, Z up from tire contact. Frame center is zero. [V19 configurable drivetrain](https://cad.onshape.com/documents/a00806cf8fc9f2098b1d63ee/v/fa3cc451cdf587d5f5e916b0/e/1548eab9dae75d0b4ffde957) convention, standard chassis, source front −Y rotated to +X. Team example width 28, length 26, front offset 2.5 mm, sides 0.4 in, ground 1.625 in. Bumper allowance rounded to 3 in thick. Local cad2ascope-check/assets/Robot_2423-Drivetrain/model.glb confirms outer bumper half extents 16.1 and 17.4 and frame rail heights 1.75 to 3.75. Simplified module positions and diagonal A/B assignment are provisional. No live V19 link, regeneration or Onshape calls.

[Thrifty stage kit](https://www.thethriftybot.com/products/thrifty-elevator-stage-kit) geometry uses 2 × 1 tubes, 1 in across robot, 0.5 clear between neighboring rails. Fixed centerlines start at (−12.2, ±13.1, 8), rising 41° from horizontal. Moving pairs at ±11.6, ±10.1, ±8.6. Each rail is 31 long. Slide offsets are 1/3, 2/3 and full Stroke per the [cascade approach](https://star.frcdesign.org/learning-course/stage2/2d/introduction/). High leaves 9.78 in overlap with two assumed 3.5 in guides in each gap. Verify guide lengths, return clearance and equalization against actual kit parts. The parameter has no physical stops. Keep within 0–1617.14 mm.

|Pose|Stroke mm|Front axle Z in|Overall Z in|Forward X including bumper in|
|---|---:|---:|---:|---:|
|Stow|0|14.25|29.09|16.10|
|Transit|360|23.55|38.39|23.51|
|Middle|1093.73|42.50|57.34|45.32|
|Shelf|1209.88|45.50|60.34|48.77|
|High|1617.14|56.02|70.86|60.87|

Native interference results in checks.json show zero overlaps, unchecked or skipped pairs at these five positions. No continuous collision proof, dynamic joints or field solids in the checks. The [2023 manual](https://firstfrc.blob.core.windows.net/frc2023/Manual/HTML/2023FRCGameManual.htm) gives 120 in starting perimeter, 54 in starting height, 78 in operating height and 48 in extension. Model perimeter 108. Stowed non-bumper bounding boxes lie inside the frame. 

High assumes the cone axis is at the projected axle midpoint and its base is 8.125 below the front axle. At X 56.20 the grid face is X 16.45, only 0.35 beyond the bumper. Base Z 47.89 clears the 46 in post by 1.89. Middle at X 40.65 puts the face at 17.90 and nominal base 0.375 above the 34 in post. Test a higher approach for middle. Extend in free space then drive in to avoid sweeping through the middle node. Validate backing out and releasing without dragging the cone. High leaves **0.132 in** to the extension limit. Measure real bumper depth, wheel growth, fasteners, flex, sensor error and stopping distance. Prototype a rearward shift of the leading roller relative to the cone before committing to high. No rules signoff.

## Intake and stock plan

Inventory unconfirmed throughout. Reuse the practice hardware where available. Source files in ../practice intake include intake.fs, hardware.md and cheek_±1 DXFs. Preserve 12 inside, two 13.683 shafts, six 4 × 1 wheel envelopes per shaft at 1.5 pitch from the hardware stack. The older FeatureScript used 1.8 pitch. True spacing 5.5 at 14° gives 5.337 horizontal, 1.331 rise and 1.5 true tread gap. Front center 8.125 above the 37.375 shelf. Stop underside 6 above front tread. Test actual grip and stop depth with upright and offset cones before tuning compression.

* Reuse one X44, 16T pinion, two 40T gears and paired 20T pulleys on two open 60T HTD 5 mm belts at 100 mm centers. Pitch discs and pulley envelopes only. Motor to rear jack reverses at 0.4 speed, second mesh reverses again. Open belts retain signs. For positive motor rotation about +Y the inward surfaces lift. Ideal combined output torque is 2.5 times input before losses, shared between rollers. Confirm belt planes, tension and shaft support.
* Laser aluminum candidate for bearing stiffness. Drive 3/16, idle 1/8, preserve the inner faces. Closed line and arc loops minus holes in practice DXFs give 38.873 and 50.695 square inches at 1/4 stock. Combined 22.392 cubic inches versus measured 11.222 + 5.711 new. At 2.70 g/cm³ this saves about 242 g, 24.4% of the cheeks only. Static block volumes omit production holes and bosses. Thinner sections need deflection, bearing retention and edge checks. Use through-bolts and locknuts where threads lack engagement. Re-shim shafts. Retain two 12 in tube ties. Verify bridge standoffs and the motor pilot before detailing.
* Source the two-stage Thrifty kit plus a third sliding bearing set and additional cascade pulleys, line and anchors subject to vendor confirmation. Supply eight 31 in rails, four cross ties, shaft, fasteners, reduction and motor separately. Use team aluminum tube and cut sheet for the tower after load review. #25 chain drives the first slide. Dyneema cascades to B and carriage. Size torque after weighing each stage, including the threefold carriage speed, spring preload and friction. Chain lanes and drive blocks only. No cable routing, tooth engagement, spring or brake validation.
* Reuse team swerve, bumpers, pan and electrical hardware. Confirm actual module and plug volumes. Resolve battery extraction around the lower tie, breaker access, moving wire loop, mast lateral bracing and tipping with a loaded cone before release. Plan one export joint per actual slide with 1:1 relative travel. This native layout has no URDF, named connectors or AdvantageScope validation.
