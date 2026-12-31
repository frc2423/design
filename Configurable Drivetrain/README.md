# 2423 Configurable Drivetrain in 3D Builds

An adjustable copy of the team's Onshape drivetrain, for laying out robots locally before moving to Onshape.

- **Open it:** [2423 Configurable Drivetrain](https://claude.ai/artifact/7xMVQsFz6wofpHrvXcp56w). It starts private to its owner, who has to share it before others can open it.
- **Source of truth:** the Onshape model linked in [AGENTS.md](../AGENTS.md). When it changes, export it again and update this copy.
- **Source files:** `project/` holds the 3D Builds files.

![Preview](preview.png)

## Inputs

| Input | Default | Range here |
|---|---|---|
| Width | 27 in | 22 to 34 in |
| Length | 26 in | 22 to 34 in |
| Bumper Offset Front | 0.25 in | 0.05 to 1.5 in |
| Bumper Offset Sides | 0.25 in | 0.05 to 1.5 in |
| Bumper Ground Clearance | 1.625 in | 0 to 6 in |
| Front Direction | 0 (−Y) | 0 is −Y, 1 is +X, 2 is +Y, 3 is −X |

The defaults were measured from the STEP export of 2026-12-31. The ranges are guesses, not the Onshape limits. Bumper offsets are measured from the frame tubes and apply to both opposite sides.

**Drop Chassis is not included.** The export has it off. Adding it needs a second export with it on.

## Build a robot on it

1. Copy everything in `project/` into the robot's 3D Builds design, except `main.asm.txt`, `design.json`, `manifest.txt` and `build_it.tab.txt`.
2. Copy `main.asm.txt` in as `drivetrain.asm.txt`.
3. Use it in the robot's `main.asm.txt` and set the size there:

```
use drivetrain = assembly("drivetrain.asm", width: 28 inch, length: 26 inch, bumper_front: 2.5 mm, bumper_sides: 0.4 inch)
joint drivetrain_seat = fixed(world, drivetrain.front_plus_y, same_way: true)
```

| Attach to | Gives |
|---|---|
| `front_plus_y` | Front bumper toward +Y, as the FRC design skills expect |
| `ascope_origin` | +X forward, as in robot code. Follows Front Direction |
| `frame_top` | Top of the frame rails, 3.75 in above the floor |
| `pan_top` | Top of the belly pan, 1.75 in above the floor |

Floor is Z 0 and the frame center is X 0, Y 0.

## What is exact and what is not

- **From the export:** module parts, Kraken X60 motors and screws. The Kraken X44 came as loose surfaces, so it was joined into one body. It is good for fit checks, not for measuring fine detail.
- **Redrawn to resize:** rails, belly pan and bumpers. At 27 × 26 in the rails and bumpers match the export's size and volume. The belly pan is 2% heavier because its small corner cutouts are left out.
- **Positions:** the export had no assembly positions. Motors were placed on their pockets in the gearbox, and checked with the bumper and corner positions against the 28 × 26 in model in `cad2ascope-check`.
- **Guesses:** the lightening slot spacing and hole layout at other sizes, the corner bracket following the smaller bumper offset, its material, and the bumper weight. Do not cut a belly pan or rail from this model.
- **Left out:** ring terminals and wiring.
- **Weight:** the total shown leaves out most module parts, which carry no material in the export. Do not use it for a weight budget.
- **Overlaps:** motor shafts with their gears, screws with tapped holes, and wheels with forks by 0.5 mm. These come from the exported parts.
