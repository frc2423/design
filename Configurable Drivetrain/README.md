# 2423 Configurable Drivetrain in 3D Builds

An adjustable copy of the team's Onshape drivetrain, for laying out robots locally before moving to Onshape.

- **Open it:** [2423 Configurable Drivetrain](https://claude.ai/artifact/7xMVQsFz6wofpHrvXcp56w). It starts private to its owner, who has to share it before others can open it.
- **Source of truth:** the Onshape model linked in [AGENTS.md](../AGENTS.md). When it changes, export it again and update this copy.
- **Source files:** `project/` holds the 3D Builds files.

![Standard frame on the left, dropped frame on the right, front bumper hidden](preview.png)

## Inputs

| Input | Default | Range here |
|---|---|---|
| Width | 27 in | 26 to 29.5 in |
| Length | 26 in | 26 to 29.5 in |
| Bumper Offset Front | 0.25 in | 0 to 1 in |
| Bumper Offset Sides | 0.25 in | 0 to 1 in |
| Bumper Ground Clearance | 1 in | 1 to 3 in |
| Drop Chassis | 0 (off) | 0 is off, 1 is on |
| Front Direction | 0 (−Y) | 0 is −Y, 1 is +X, 2 is +Y, 3 is −X |

The bumper limits and defaults are the ones in Onshape. Default width and length were measured from the STEP export of 2026-12-31, which had 1.625 in of bumper ground clearance. Width and length stop at 29.5 in because that is the size of the full-size belly pan, and at 26 in because the pan's module cutouts stop clearing the modules on smaller frames. Onshape may allow other frame sizes. Bumper offsets are measured from the frame tubes and apply to both opposite sides.

**Drop Chassis** lowers the rails and belly pan by 1 in. It swaps in the dropped module corners, adds the lowering blocks over the rail ends, lowers the bottom plates and uses 3.5 in module screws in place of 2.5 in. Wheels, gearboxes, motors and bumpers stay at the same height.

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
| `frame_top` | Top of the frame rails, 3.75 in above the floor, or 2.75 in dropped |
| `pan_top` | Top of the belly pan, 1.75 in above the floor, or 0.75 in dropped |

Floor is Z 0 and the frame center is X 0, Y 0.

## What is exact and what is not

- **From the team's files:** module parts for both heights, lowering blocks, Kraken X60 motors, screws and the full-size belly pan. The Kraken X44 came as loose surfaces, so it was joined into one body. It is good for fit checks, not for measuring fine detail.
- **Belly pan:** the full-size pan, trimmed to the outside of the frame. Its holes, slots and module cutouts stay in place at every size. Its rivet holes line up with the rails only at whole-inch sizes.
- **Redrawn to resize:** rails, bumpers and bumper gap spacers. At 27 × 26 in the rails and bumpers match the export's size and volume.
- **Bumper gap spacers:** eight, one on each outside face of the four corners, as thick as the bumper offset on that side. They follow the team's 0.3 in spacer, and disappear at a zero offset. Below about 0.25 in the #10 screw heads no longer sit flush, so thin gaps need another screw or a plain shim.
- **Positions:** the export had no assembly positions. Motors were placed on their pockets in the gearbox, and checked with the bumper and corner positions against the 28 × 26 in model in `cad2ascope-check`.
- **Guesses:** the hole layout of rails at other sizes, the printed material of the corners, blocks and spacers, the height of the 2 in corner sleeve when dropped, and the bumper weight. Do not cut parts from this model.
- **Module names:** MK5n A and B match the team's module files.
- **Left out:** ring terminals and wiring.
- **Weight:** the total shown leaves out most module parts, which carry no material in the export. Do not use it for a weight budget.
- **Overlaps:** motor shafts with their gears, screws with tapped holes, and wheels with forks by 0.5 mm. These come from the exported parts.
