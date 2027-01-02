# Crescendo alpha

A 2024 test robot: picks a note off the carpet and shoots it into the speaker. As simple as possible, not competition legal. Stage: 2D sketch, waiting for the team's review.

- `layout.js` has every number and writes `crescendo-alpha.json` (`node layout.js`). The JSON opens in the `robot-sketch` page.
- Frame: 2423 Configurable Drivetrain, 27 wide x 26 long, 0.25 in bumper offset, 1 in bumper ground clearance.
- One straight deck at 50 degrees carries the note from the fixed intake to the shooter, which fires over the rear bumper. Only rollers move.
- Three motors besides swerve: intake and feed together at 5:1, and one on each shooter shaft at 1:1.
- Every laser part has to fit 19.25 x 10.5 in. `layout.js` prints the smallest rectangle round each side plate.

## Requested by Travis, 2027-01-02

Fixed intake that stays outside the robot. Mostly laser cut plywood, 3D prints, punched tube, lumber and cardboard. No precise shaft lengths. Strength is secondary.

## Not proven

- The note has to bend from flat to 50 degrees at the intake. Try it with a cardboard ramp first.
- Exit speed assumes the note gets 60% of the wheel's surface speed.
- 2024 size limits in the sketch are from memory. Starting with the intake past the frame is knowingly not legal.
- Speaker and note sizes come from the 2024 game manual.
