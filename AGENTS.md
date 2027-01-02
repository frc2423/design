# FRC mechanical design guide

Load the [FRC design skills](#frc-design-skills) and iterate locally in [3D Builds](#local-iteration-in-3d-builds) first, then finish the design in Onshape. Use the [FRCDesign learning course](https://frcdesign.org/learning-course/) as the starting point for Onshape work. The notes below translate its setup and two stages into team practice. Follow the team's manufacturing priorities and the current design brief when course examples use different hardware or processes.

For a redesign, recover the required behavior, interface dimensions and acceptance tests from the brief and prior work. Separate those requirements from choices made in the last CAD model. Sketch alternatives, compare their tradeoffs and record why the selected concept fits. Use prior CAD for measurements and comparison. Build the new feature tree from the functional layout.

## Part selection and manufacturing priorities

For each part, use the first option that meets the load, fit, weight, durability and service requirements. These are the team's available options, in order of preference.

1. **Off-the-shelf parts we already own.** Check team inventory, available quantities and reusable assemblies before designing a custom part. Flag uncertain stock in the bill of materials (BOM).
2. **3D-printed parts.** The team has extensive printing capacity. Default to printing custom parts when feasible. The filament for loaded parts is Onyx (PA6-CF). Choose material and print orientation for the loads, account for heat and creep, and test critical fits with a small sample. Specify fastener retention, print settings that affect strength and any required supports.
3. **Laser-cut aluminum.** The team has no 3-axis metal machining, so custom metal parts are flat profiles cut from sheet. Holes can be drilled, tapped or countersunk from the flat face. Don't draw pockets, steps, holes in a plate's edge, or parts from bar or turned stock. Use for flat parts that need more stiffness, load capacity or dimensional stability than a practical print can provide. Design around available sheet thicknesses and mark holes that need drilling, reaming or tapping.
4. **Laser-cut or CNC-routed polycarbonate.** Choose the process to suit the sheet and available equipment. For routed profiles, allow for cutter radius and tool access.

Record the source or manufacturing method for each BOM item. If none of these options meets the requirements, identify the constraint and discuss it with the team before assuming access to another process.

## Team feedback to apply on every robot

These come from the team's design reviews. Each row in `design-log/design-log.md` says which build it came from. Apply them before showing a new design, and add new ones here when they hold for more than one robot.

### Elevators and lifts

- Use WCP bearing blocks on every elevator, placed as on the 2025 robot. Fit the blocks the team already has first. Four older WCP-0199 blocks are on hand. They plug into the end of a 1/16 in wall tube and need a 1/4 in gap between tubes. WCP-0897 needs 1/2 in.
- On the 2023 robot the team chose rope for the second stage, in a closed loop over a pulley at each end of the middle stage, like the 2025 elevator. Start from that on similar lifts.
- Make each rope pulley mount as one solid Onyx print, as on the 2023 robot. The team trusts a print here, and it replaces a block, a spacer and two plates. Lay the pulley flat in a slot, low and over the middle of its rail, with the axle held on both sides. A pull beside the rail twists a print apart between its layers. Use the 2025 robot's pulley mounts for reference.
- Give a mount that is pulled above its rail a long foot, with screws far apart, so that it can't tip. Estimate its strength in the orientation it will be printed, and pull-test the first print before trusting it.
- Put a flat metal plate on the outside of a printed block that holds a chain axle, so that the block can't twist when the lift pulls.
- Line the base of the lift up with the drivetrain's frame rails. Change the size of either one to get there.

### Joints

- Join plates to tube with nut strip first, then tube plugs. Avoid small aluminum angles.
- Put a tube plug in the end of a post, and use at least two rows of screws side by side, so that the joint can't pivot.
- Don't leave tall posts standing on their own. Add gussets at their feet, and cross tubes or a brace plate between them for stiffness. Check that the battery still comes out.
- Keep small mounts light. Use printed parts, nut strip or tube plugs before adding another tube across the robot.
- Model the holes, screws, nut strip and plugs for every attached part, and recheck the hole grid after a tube changes length.

### Intakes and claws

- Use regular 3 in compliant wheels. The team has shown that they work.
- Keep ground intakes light and simple: one polycarbonate roller, with a bash bar in front to take impacts, like the 2026 robot.
- Make intake plates that go outside the robot from solid 1/4 in polycarbonate. Don't lighten them.
- Where an intake takes a hit, let the hit push it around its pivot, and use the pivot motor to dampen it. Avoid hits that point straight at the pivot, because they buckle the plates. Keep the plates polycarbonate instead of adding aluminum arms, and check them for buckling. On the 2022 robot a printed rib on each plate was needed to pass.
- Bolt arms and intakes to the standard REV MAXSpline shaft collars (REV-21-2581). Leave the plates open at the back, so that they come off with the shaft in place.

### Shooters

- Use the same side plate on both sides where possible, so that the shooter can take a motor on each side.
- Put motors on the inside of the plates, where they are protected.

### Climbers and hard stops

- Don't trust a hard stop on a single bolt that sticks out of a plate. Hold each stop at both ends, and size it for the robot swinging, not only hanging still.
- Put climb speed ahead of a softer landing, as long as the parts that take the hit still pass their strength check.

### Plates and parts

- Choose the shop's method before the shape: flat laser-cut plate or an Onyx print. A stronger part that the team can't make is not a solution.
- Where a print is strong enough, merge neighboring parts into one print, so that there is less to assemble.
- Lightening ribs are 0.140 in to each side of the centerline between holes, so 0.280 in wide. See [Part Lighten defaults](#team-2471-part-lighten-defaults). Lighten after the design review, and check strength again afterward.
- The team's choices of electronics, tube, shaft, gears and chain are in [Owned Parts](Owned%20Parts/README.md). The 2025 and 2026 robots have been stripped for parts, so ask before planning to use more from them.

### Rollers and drives

- Prefer belts over chain for things that rotate continuously, such as rollers. Printed 5 mm HTD pulleys with a stock belt length work well, and one plate can set the shaft spacing without a tensioner.
- Don't hang a MAXPlanetary on the end of a long roller shaft, because it is hard to mount. Bolt the motor to the side plate and drive the shaft with a pulley or 3D-printed 10 DP gears, with a bearing for the shaft in both plates.

### Alpha (prototype) robots

An alpha is the simplest robot that works, built to test ideas. It doesn't have to follow every competition rule, and strength is secondary. [Crescendo Alpha](Crescendo%20Alpha/README.md), for the 2024 game, is the example to start from.

**What to design with**

- Build on top of the 2025 drive base. The team has that exact base for prototyping. Its measured sizes are in the Crescendo Alpha README.
- Use NEO Vortex motors with SPARK Flex controllers, because the team has many of them. A 1/2 in hex shaft can run straight into the motor's bore, without a coupler.
- Use a fixed intake that stays outside the frame if that saves a mechanism.
- Leave off bumpers, at least where they are in the way, such as at the intake.
- Rely on laser-cut plywood, 3D prints, punched tube, 2x4s and other lumber, and even cardboard.
- Fit every laser-cut part in 19.25 x 10.5 in. Cut simple parts by hand instead, such as a rectangle with a few holes. The limit doesn't apply to those, so don't split them.
- Don't ask for precision in assembly. Let shafts stick out past their collars, so that rough lengths work, and use slots where two parts have to meet. Put the spacing that matters, such as belt and gear centers, in one laser-cut plate.

**Process**

1. Agree on the one or two jobs that the alpha has to do, and leave the rest out. Crescendo Alpha only picks up a note and shoots it.
2. Draw the 2D sketch on the 2025 drive base at real size, with the game piece in every position. Show it and wait for approval.
3. List what the design depends on but can't prove, such as how far a game piece bends. Plan a cardboard test for each, to do before anything is cut.
4. Build the 3D version from the sketch, with the manufacturers' CAD for bought parts. Check overlaps, the laser size, and belt and gear spacing.
5. Hand over everything needed to build it: laser files, print files, a drawing with hole positions for each hand-cut part, a parts and cut list, and build steps.
6. Take the team's comments on the 3D design one at a time. For each, change the model, redo the files and the build guide, and say which parts have to be cut or printed again.
7. Record the feedback here and in `design-log/design-log.md`, and the sizes, checks and open questions in the robot's README.
8. Before the first power-up, have a mentor check the robot. Gears, belts and shooter wheels have no guards, so start on blocks, with low current limits.

### Working with the team

- When a design is liked, keep its layout and add a separate mechanism for the missing job. Don't replace what works.
- When a second mechanism picks up a game piece, let it hand the piece to the main claw, so that one mechanism scores.
- Look at the team's 2025 and 2026 robots for a proven version before designing a new mechanism.
- Show the 2D sketch and wait for approval before building in 3D. Include a position for each step of picking up, shooting and climbing.
- Check moving mechanisms at every height and angle again after adding screws, brackets or wires.

## Start with the mechanism

- Research comparable builds on [Chief Delphi](https://www.chiefdelphi.com/) and review relevant [FRCDesign](https://frcdesign.org/) lessons. Use current FIRST drawings for field and game-piece geometry and manufacturer drawings for purchased parts.
- Define reference planes, operating positions, loads, contact points, direction of motion and travel limits before designing the structure. Keep field fixtures and game pieces as reference geometry outside the production assembly.
- State how distances are measured. Distinguish shaft centers, working surfaces, projected distances and true spacing. Check the entire swept path, including hardware, motors and wiring.
- Trace power through every gear mesh and belt. Confirm speed, torque and direction at each output. For compliant mechanisms, estimate compression through the full motion and validate contact with a prototype.

## Team 2423 full-robot workflow

Use the [2026 Main Robot](https://cad.onshape.com/documents/5261ba5e9c008f076372f51a/w/021103eb77ab090e29ae797e/e/92b7f048eff9292d64bdbf33) as the primary architecture reference. Carry forward the useful checks from earlier robots below. The current brief, team stock and season rules determine the actual hardware and dimensions.

### Start every new robot with 2423 Configurable Drivetrain

1. Insert [2423 Configurable Drivetrain V19](https://cad.onshape.com/documents/a00806cf8fc9f2098b1d63ee/v/fa3cc451cdf587d5f5e916b0/e/1548eab9dae75d0b4ffde957) or a newer team-approved version as a linked subassembly inside the season's **Drivetrain Assembly**. V19 adds the configurable cad2ascope origin. Record the version selected. The [2026 Drivetrain Assembly](https://cad.onshape.com/documents/6dda527a45fc8cc4cb823bd5/v/a6bfd55be4fb686493da90b4/e/2ef0e6b6ae726f61a20464b4) illustrates the structure using V18.
2. Set the six physical inputs and the **Front Direction** selector explicitly. Compare candidate footprints against mechanism travel, bumper fit, field access and available modules. Verify the resulting geometry against current rules. The library's input ranges describe what the model accepts.

| Configuration input | 2026 installed example | Check on the new robot |
|---|---|---|
| Width | 28 in | Inside span and side mechanism clearance |
| Length | 26 in | Front and rear packaging and approach distance |
| Bumper Offset Front | 2.5 mm | Front frame gap and attachment access |
| Bumper Offset Sides | 0.4 in | Side gaps and corner fit |
| Bumper Ground Clearance | 1.625 in | Height from the floor at operating ride height |
| Drop Chassis | Off | Floor, belly pan and mechanism clearance |
| Front Direction | −Y based on the front bumper | Added after 2026. Choose −Y, +X, +Y or −X in drivetrain coordinates with programming. |

3. V19 inherits regeneration errors in the 26 × 26 in default configuration. Check Group 1, Mirror 1 and Circular pattern 2 with the chosen dimensions before relying on the model. Read back the inserted instance settings before laying out mechanisms. Confirm module type, handedness and orientation at all four corners. The 2026 assembly used two MK5n A and two MK5n B modules. Check the inventory each season.
4. Keep the module assemblies, perimeter members, belly pan and bumpers supplied by the configurable assembly together. Add season-specific crossmembers, bumper mounts, battery retention, electronics and other brackets in the surrounding drivetrain document. Check the nested BOM before adding any of these items twice. If the shared assembly cannot support a required interface, document the limitation before changing the library.

The **Front Direction** list rotates the local X and Y axes of `ascope_origin` about +Z. It leaves geometry, bumper names and mates unchanged. Confirm the exported forward direction against the actual robot and the software coordinate convention before calibrating cameras. The origin references the belly pan connector with a vertical offset of −1.75 in in the standard frame and −0.75 in in the dropped frame. Recheck both offsets against the wheel contact plane when changing the pan, wheels or modules.

For layout work in 3D Builds, use the adjustable copy in [Configurable Drivetrain](Configurable%20Drivetrain/README.md) in place of a generated frame. It has the same inputs, with width and length limited to 26 to 29.5 in. Its README says how to place it in a robot, and which details are guesses. The Onshape library remains the source of truth.

### Share geometry across subsystem documents

- Keep **Main Sketches** and **Main Robot** together in the top-level document. Fix a named main sketch origin. Establish the floor, frame edge, belly pan and robot center planes from the chosen drivetrain geometry. Keep the main layout independent of downstream mechanism details to avoid circular references.
- Separate context, space allocation, mechanism side views, cross sections and motor or belt planes into named sketches. Carry forward the robot-limit and handoff sketches from the [2024 Main Robot](https://cad.onshape.com/documents/438ff5c88827846eddcebcc2/w/d2ba88c08dbe29bc87c55e9c/e/38e4c98440737d972f8fd932). When a frame dimension changes, check these sketches against the configured base before updating downstream links.
- Give each substantial subsystem a document with **[Subsystem] Parts**, **[Subsystem] Assembly** and an assembly BOM. Derive only the relevant geometry from a named version of Main Sketches. The 2026 drivetrain, intake, indexer, shooter and hopper all reference the main document. Use a named origin or Origin Cube in each subsystem and fasten the assembly to the shared origin or its actual mounting interface.
- Group parts that move together. Put moving mates and travel limits inside the owning assembly. Use separate assemblies for independently serviced units such as roller stacks, as in the [2026 shooter](https://cad.onshape.com/documents/683e1518552f7a9d6b9b01d7/v/5ca0ec335ad325861cfd9e7c/e/9edcd55bb1d5be7cf13d4376). Put relations spanning mechanisms at the lowest assembly containing both.

### Review the integrated robot

- Retain the [2025 Top Level Robot](https://cad.onshape.com/documents/635083fd1f889dbdfc8ef30a/w/10f0abef829305daecb617ed/e/c0fca5c6d6f210ea658ca790) practice of separate **Context** assemblies for field interactions. Insert the linked robot with the relevant field geometry and game pieces. Check approach, handoff, operation and withdrawal without adding field parts to the production BOM.
- Review electrical and vision packaging alongside mechanical CAD. Model the battery removal path, breaker access, power distribution, controller mounts and wire routing space. Place camera view geometry at the intended lens position, pitch and yaw. Check for occlusion through motion. Keep view cones, mocks and layout origins out of production quantities and mass.
- When replacing a mechanism, inspect every top-level mate and relation for references to the previous instance, including suppressed instances. Exercise the replacement through travel. Review active mockups, duplicated alternatives and linked versions before releasing a BOM. Record the chosen configuration and the tested robot revision.

### cad2ascope and AdvantageScope compatibility

Apply the [cad2ascope season setup](https://github.com/FRC1076/cad2ascope/blob/main/templates/robot-repo/docs/robot-model/P1-season-setup.md) to every new robot. Design reusable subsystems for this workflow from the outset. The [author's Onshape checklist](https://www.chiefdelphi.com/t/announcing-cad2ascope-go-from-onshape-to-advantagescope-more-easily/526951/9) explains the conventions.

1. **Export configuration.** Give the main robot assembly an `Export` list with `Full` as the default and `AdvantageScope` as the lightweight view. Pass the selection through to child assemblies where suppression differs. Suppress field and game-piece references, view cones, mockups, wiring, belts, chains and cosmetic detail that the visualization does not need. Hidden parts can still export. Keep the parts that carry required connectors and joints.
2. **Robot frame.** Include exactly one explicit mate connector named `ascope_origin` on the drivetrain. Locate it at the frame perimeter center projected onto the wheel contact plane. Its +X points forward, +Y left and +Z up. Verify it after changing chassis size, drop or wheel diameter. Reuse the drivetrain's connector when present. Check the exported frame before adding a connector at another assembly level.
3. **Grounding.** In the exported robot fix exactly one physical drivetrain part. Constrain all other bodies to the appropriate rigid or moving group. Keep reusable assemblies free to position in their parent. If a layout origin was fixed during design, transfer grounding to the drivetrain for export and check for extra grounded origins, loose parts or disconnected branches.
4. **Mechanism movement.** Use a limited Revolute or Slider for each independent motion to visualize. Assign robot-wide unique names such as `j_intake_pivot` and `j_elevator_stage1`. Use lowercase letters, digits and underscores after `j_`. Planar, Cylindrical, Parallel and Ball mates cannot represent these motions in cad2ascope. For a closed linkage, retain one driving joint and fasten the other joints in the export configuration. Link coupled elevator sliders with a Linear Relation. Verify directions and ratios relative to the parent stage.
5. **Cameras and measurements.** Attach `cam_<PhotonVisionName>` at each lens center with +X looking out of the lens and +Z up. Match the camera name exactly. Place `frame_<name>` connectors at code reference points such as `frame_turret_pivot`. Attach each connector to the part it follows.
6. **Zero and validation.** Agree on sensor zero with programming. Set every `j_` mate to its code zero and save the main assembly Named Position `ascope_zero`. Restore it before exporting `AdvantageScope` as URDF with GLTF meshes, Coarse resolution and “Export rigid subassemblies as a single link” off. Run `cad2ascope inspect export.zip`, confirm every intended joint reports `MOVES`, and investigate unexpected fixed or disconnected links and cut loops. Check the origin, front direction, camera views and full sweep in AdvantageScope. Keep joint names and order, units, ratios and offsets aligned with `cad/advantagescope.yaml` and the robot code. Repeat after changing a linked version or replacing a mechanism.

## FRC design skills

The **frc-design** plugin gives Claude nine skills for designing robots in 3D Builds. It comes from [claude-frc-design-tools](https://github.com/Reissimpson/claude-frc-design-tools), an outside project, and is not stored in this repository. Each person adds it to their own Claude account by following that README. If the skills are missing from a session, say so and work from this guide.

Load the skills that fit the task before designing. Read them again each time, since the plugin can change.

| Skill | Load it for |
|---|---|
| `start-frc-robot` | A new robot or mechanism with no design yet. It draws a 2D sketch, waits for approval, then builds in 3D. |
| `robot-sketch` | A to-scale 2D sketch with moving mechanisms, field pieces, positions and limits. |
| `robot-workflow` | Any design with more than one mechanism. Covers the shared layout, subassemblies, drivetrain, electronics, belly pan and a completeness check. |
| `frc-robot-rulebook` | Any robot design, change, review or parts choice. Engineering rules, shop standards and the final checks. |
| `cad-design-style` | Every CAD change. Design habits and ten checks to run before showing a design. |
| `frc-parts` | Any purchased part. Finds part numbers and adds the manufacturer's CAD with named mounting points. |
| `printed-part-threads` | Any screw that holds in a 3D printed part. |
| `robot-wiring` | Power and CAN wires, plugs, zip ties and cable openings. |
| `cad-viewer` | A fast web viewer for sharing a design and collecting notes on its parts. |

### Order of work

1. Write down the job, the limits from the current game manual and the motor list.
2. Make the 2D sketch and stop for the team's approval. This settles pivots, lengths, travel and packaging.
3. Compare layouts as Krayola CAD where the sketch leaves a choice open. Then build the shared layout and one subassembly for each mechanism in 3D Builds.
4. Add electronics, wires and the belly pan, then run the checks from the skills and from this guide.
5. Show the design in its viewer and work through rounds of notes.
6. Hand off to Onshape as described in [Local iteration in 3D Builds](#local-iteration-in-3d-builds).

Record every correction in `design-log/design-log.md` at the top of this repository, and create the file with the first entry. The skills read it at the start of each round.

### Where the skills and this guide differ

A direct request from the team comes first, then this guide, then the skills. Safety and current competition rules always apply. Use these choices where the two disagree:

| Topic | The skills say | Do this |
|---|---|---|
| Axes and units | The 3D tools use millimeters with X to the right and +Y as the front. The 2D sketch uses inches with +X forward. | Keep the tools' axes inside a 3D Builds design made with them, and note it with the design. Convert at the Onshape handoff: robot X = design Y, and robot Y = −design X. Onshape and robot code stay +X forward, +Y left. |
| Drivetrain | Generate an MK5n frame with `chassis.py`, 27 × 27 in by default. | In 3D Builds, use the adjustable copy in [Configurable Drivetrain](Configurable%20Drivetrain/README.md) instead, and attach robots to its `front_plus_y` frame to keep +Y as the front. In Onshape, start from 2423 Configurable Drivetrain. Compare the two before relying on shared positions. |
| Part selection | Choose parts for the design, not for what is in stock. | Follow the team's priority order, starting with parts we already own. |
| Custom part material | Aluminum for structural plates, cut on a router. | Default to 3D printing where it meets the requirements, then laser-cut aluminum, then polycarbonate. Keep the skills' warning against printing main pivots or parts whose failure drops an arm. Rope pulley mounts can be one-piece Onyx prints. No 3-axis metal machining. |
| Lightening | 1/4 in ribs and a 1/2 in minimum wall, matched to Robot Lighten. | Use the Team 2471 Part Lighten defaults in this guide. Increase them where the load needs it. |
| Stand-ins | Use manufacturer CAD from the start. | Simple envelopes are fine in Krayola and block CAD. Name each one `STAND-IN - part name`. Replace it before cutting any part that mounts to it. |
| Bumper gap | 1/4 in on every side. | Use the offsets chosen in the drivetrain configuration, and check the fit. |
| Belly pan and electronics | Pan on top of the rails with electronics hung underneath. | Treat it as one option. Decide with electrical teammates, and check it against the pan in the configurable drivetrain. |

The skills do not cover cad2ascope. Apply this guide's connector, joint naming and zero position rules in Onshape.

### Limits to keep in mind

- Season limits, motor caps and legal electronics in the skills come from previews or earlier seasons. Verify them in the current manual and team updates.
- Items marked *(unconfirmed)* are guesses. The wiring method and the thread sizes in printed parts have not been proven on a real robot. Print a test sample for critical fits.
- `frc-parts` downloads from manufacturers' sites, which Claude's cloud environment may block. The skill lists the hosts to allow. Without them, attach the STEP files by hand.
- Before cutting a plate that bolts to an MK5n, Thrifty Narrow or Kraken X60, check one hole against the real part. The skills could not read every detail of those files.
- A viewer or sketch page starts private. Anyone it is shared with can also open its earlier versions.

## Local iteration in 3D Builds

Use **3D Builds**, Claude's CAD artifact type, for design iterations before Onshape. It replaces SolidCraft for all new work. Settle the layout and custom part geometry here, then move to Onshape for library parts, team documents, final mates and release. Skip this step for a small change to a design that already lives in Onshape.

The existing `.solidcraft` files and their scripts stay as records of past projects. Do not convert them or build new work on them unless asked.

### Set up a design

1. Create one design from the 3D Builds artifact type for each robot or mechanism. Follow the instructions the type supplies. Its language and commands change between releases, so read them again instead of relying on memory. If 3D Builds is unavailable in the session, say so and ask before using another CAD tool.
2. Record the design link in the project folder's notes, with what it covers and the version last reviewed. Designs start private. Its owner has to share it before teammates can open it.
3. Set floor Z at zero with +Z up. For a design built with the FRC design skills, keep their axes, with +Y as the front, and convert at handoff. Otherwise use +X forward and +Y left. Note the choice with the design. Write each dimension in the unit it was given in.

### Build the model

- Put each dimension that several parts use in one shared layout file as a named, labeled parameter with a sensible range. Have the other parts read it from there.
- Draw each custom part in its own file. Group parts that move together into a subassembly. Use slider and revolute joints with travel limits, link coupled elevator stages by their ratio, and save named poses for stowed, operating and extended positions.
- Follow the Krayola CAD and High Fidelity Block CAD stages below. Label simplified gears, belts, motors and other envelopes as references. Bring in manufacturer CAD with `frc-parts` when the detail matters.
- Give each part its real material and manufacturing method, using the team's order of preference.

### Check before leaving 3D Builds

- Run the exact interference check at each named pose, then check the joints through travel. The quick overlap check that runs with every build uses meshes and can miss small overlaps. Treat an unknown or timed-out result as unchecked.
- Joint limits are independent. Where one joint restricts another, such as lift against wrist angle, record the allowed combinations and check them separately.
- Report stress tests and simulations as estimates. They do not replace the prototype and load checks in this guide.

### Move to Onshape

1. Export the design as STEP at a named pose, normally the joint zero. Convert the axes if the design uses +Y as the front. The file is in millimeters and keeps part names and subassemblies. Read it back and compare the solid count and overall size with the design.
2. Save the STEP and a copy of the design's source files in the project folder with the notes, so the repository holds the version that was handed over.
3. Import the STEP into Onshape as a reference. It carries no parameters, sketches or joints. Rebuild the layout and custom parts as native features from the shared dimensions, insert purchased parts from the library, recreate the mates and limits, and overlay the result on the reference to find differences.
4. Name one source of truth. After the handoff, Onshape holds the released design. For another concept round, update the 3D Builds design first and carry the changed dimensions across once.

One planned import uses far fewer Onshape API calls than iterating there. Follow the API allowance rules below.

## Krayola CAD and High Fidelity Block CAD

Choose the level of detail that answers the current design question. For a new robot or a major redesign, compare layouts first, then resolve the shared geometry of the chosen layout. Work through both stages in 3D Builds before opening Onshape. For a local revision, reuse the existing layout and revisit only the interfaces affected by the change.

### Krayola CAD — Which layout should we pursue?

Chief Delphi also calls this **Crayola CAD** or **Cartoon CAD**. [Torrance’s design progression](https://www.chiefdelphi.com/t/progression-of-cad/440533/2) shows how a team can turn a side sketch into a movable 3D concept. [KrayonCAD](https://www.chiefdelphi.com/t/announcing-krayoncad-a-robot-planning-library-for-onshape/444484) is an optional Onshape library of configurable subsystem models for this stage.

1. Start with scaled side and plan sketches. Use the same robot origin, field references, bumper envelope and game-piece dimensions for each concept.
2. Give each subsystem a distinct color and a few simple solids. Keep moving groups separate. Show stowed, operating and extended poses, the space swept between them and the game-piece path through each handoff. Label assumptions and reserve space for undecided mechanisms.
3. Compare reach, packaging, handoffs, likely collisions, complexity and prototype risk. Skip fastener patterns, tooth profiles and lightening pockets. If a concept depends on grip, compression or timing, run a focused physical test in parallel.
4. Save comparable views, the reason for choosing a layout and the questions still open. Move on when the team can explain how the robot performs each task and where each subsystem fits. [Team 5892’s architecture comparison](https://www.chiefdelphi.com/t/frc-5892-energy-heros-2025-build-thread-open-alliance/479209?page=2) illustrates how to make provisional geometry visible during this decision.

### High Fidelity Block CAD — What must each subsystem fit?

[Team 3005’s High Fidelity Block CAD presentation](https://www.chiefdelphi.com/t/3005-robochargers-high-fidelity-block-cad/470483) describes using a precise shared model to communicate design intent, accommodate changes and start electrical planning early. Apply that approach by making the geometry that affects other designers accurate first.

1. Drive the selected concept from constrained master sketches. Establish shared planes, pivot and shaft axes, contact surfaces, travel limits, mounting faces and handoff locations. Give each shared dimension one source.
2. In block CAD, represent purchased parts with simple reference geometry. Use discs at the correct diameter, width and axial pitch for wheels, cylinders for rollers, and a cylinder or box with a mounting face and shaft for a motor. Locate bearings with shaft axes, seats and flange clearances. Omit individual bearing solids unless a clearance question requires an envelope. Reserve space for connectors, wire bends, battery removal and tool access. Label proxies as references and keep them out of the BOM and fabrication exports.
3. Check the integrated model in all critical poses. For example, a belt may clear the frame in side view while its pulley flange hits a neighboring bearing support. Inspect an axial section through the shaft, locate the belt plane and reserve room for the flange, spacer and retaining screw before assigning the plate design.
4. Publish a named layout revision and identify who owns each shared interface. In 3D Builds, have the detailed parts read the shared layout file. In Onshape, use **Derived** to bring the needed block bodies, datums or layout sketches into the detailed subsystem Part Studio. Reference stable faces and axes, keep dependencies flowing from layout to detail, and avoid copying dimensions by hand. [Chief Delphi’s block CAD discussion](https://www.chiefdelphi.com/t/block-cad-best-practices/504524) covers the tradeoffs of splitting work across documents.
5. As detailed assemblies replace blocks, overlay them at the shared origin and check for departures from the reserved space. Resolve interface changes upstream, update linked versions and recheck neighboring systems. Exclude reference blocks from mass, BOM and manufacturing exports. Finish the hardware, tolerance, motion and fabrication checks below before release.

## Onshape workflow

For the full list of course lessons and their starting values, see [FRCDesign course reference](#frcdesign-course-reference).

### Course setup

- Organize the document by subsystem. Name the layout, Part Studios and assemblies by function. Use the compatibility check to diagnose slow graphics and simplified component configurations for large assemblies. [Documents](https://frcdesign.org/learning-course/course-setup/new-to-onshape/documents-page/) · [Performance](https://frcdesign.org/learning-course/course-setup/new-to-onshape/performance-tuning/)
- Keep Part Studios focused on layouts, interfaces and custom parts. Insert purchased components (COTS) directly in the **assembly** using FRCDesignApp and FRCDesignLib. Match the configuration to team stock and verify the mounting geometry against vendor drawings. Use Onshape Standard Content for common hardware. [Part library](https://frcdesign.org/learning-course/course-setup/required-course-tools/part-library/)
- Use the [FRCDesign recommended custom features](https://frcdesign.org/learning-course/course-setup/required-course-tools/featurescripts/) wherever applicable. Check the library for an existing tool before drawing equivalent geometry or writing a replacement. If a tool cannot meet a requirement, record the reason and the alternative used.

### Choosing and checking Onshape features

| Design task | Preferred tool | What to verify |
|---|---|---|
| Separate frame members | Extrude Individual, then Tube Converter | One solid per cut member, correct tube axis, open ends, wall thickness, inside clearance and anchor holes. Disable automatic hole patterns when the joint needs a custom pattern. |
| Plate profiles | Fillet All Edges | Select the broad plate face, exclude functional corners and inspect each intended radius. Keep the laser-cut profile constant through the thickness. |
| Plate pocketing | Team 2471 Part Lighten | Sketch rib centerlines along load paths. Set perimeter width, rib width and corner size for each plate. Include removable gearbox supports in the review. |
| Shafts and splines | Robot Shaft and Robot Spline Profile | Confirm the stock profile, clocking, end operations, usable length and fits at each interface. |
| Spacers and standoffs | Robot Spacer | Drive lengths from mating faces or shared dimensions. Check bore, outside diameter and contact area. Include thin keepers, pinion spacers and structural standoffs. Add secondary holes after generating the spacer blank. |
| Timing belts and chains | Belt & Chain Gen | Use coplanar pitch circles and the correct belt or chain plane. Check pitch, width, integer tooth or link count, wrap, tensioning range and clearance to flanges and adjacent parts. |

Prefer individually editable features in the Part Studio for dimensions teammates will tune. When a custom feature calls a library tool internally, expose the important inputs, identify the library and version, and document where to edit it. Distinguish nested calls from standalone features in the handoff.

### Team 2471 Part Lighten defaults

Use these starting dimensions for aluminum plates. All values are in inches.

| Feature | Default | How to measure |
|---|---:|---|
| Rib width | 0.140 in each side | From the centerline between holes to the rib edge. The whole rib is 0.280 in wide. |
| Aluminum around bearings | 0.200 in | Radially outward from the bearing seat edge. Add 0.400 in to the seat diameter for the protected circle. |
| Circle around fastener holes | Ø0.300 in | Total diameter of the protected area centered on each hole |
| Outer contour offset | 0.125 in | Inward from the finished outside edge to the pocket |

Keep the hole protection circle separate from the pocket corner diameter. Where the feature uses a shared offset, add protected sketch regions or local overrides for bearings and holes. Verify the remaining material after regeneration. Enlarge the protected area where needed to support the full washer, spacer, bearing flange or other loaded interface.

### Conserve the team's annual Onshape API allowance

- **Plan before connecting.** Start with the supplied links, saved source, configuration records and prior results. Use zero API calls for documentation or local analysis when those inputs suffice. For larger jobs estimate the reads, writes, configuration checks and export polls before starting. Track actual requests by operation, including retries, in the shared client. Treat this as a local count, not the team's remaining balance.
- **Read once and reuse.** Fetch a robot assembly once per revision and configuration with the mate and connector data needed for the review. Use that response for the subsystem inventory, occurrence transforms, mates and source references. Deduplicate linked documents and elements before opening them. Fetch a child feature tree only when the assembly leaves a specific question unanswered.
- **Share results across scripts.** Cache the OpenAPI schema by server and API version, and library definitions by pinned version. Reuse these for parameter types, examples and troubleshooting. For CAD data, key cached results by document, version or microversion, element, configuration and request options. Keep private data in an ignored local cache without credentials or headers. Invalidate affected workspace results after edits or upstream changes. Running duplicate requests in parallel still consumes calls.
- **Prepare edits locally.** Check units, formulas, limits, parameter types and expected geometry before submitting. Skip unchanged writes. Combine related edits where supported and use patterns for repeated components. Inspect returned IDs, feature states and revision tokens before requesting the same information again. Preserve native editability, fresh revision checks and conflict protection.
- **Combine verification.** In one read-only FeatureScript evaluation per tested configuration where practical, collect dimensions, body counts, clearances and collisions. Reuse the results for reports and previews. Test the baseline and cases that exercise changed behavior. For example, check each front direction and include a dropped chassis in one case instead of repeating every direction at every frame size. Preserve required fit, motion and release checks.
- **Avoid repeated remote work.** Read FeatureScript notices before retrying a failed edit. After a timeout, reconcile the result before resubmitting a write. Save translation job IDs, poll with increasing delays and a stopping point, and reuse downloaded files for local checks. For CAD-only reviews, skip exports unless needed to answer the request. Stop when the requested evidence is complete.

### Editing Onshape through the API

- Confirm the document, workspace and target element before writing. Preserve unrelated tabs and user edits. Capture a known working revision, check for intervening changes before updates or restores, and test risky changes in a separate workspace.
- Load credentials through the configured workflow. Never open or display the secrets file, print credentials or signed headers, or put them in source control.
- Resolve the actual Feature Studio and exported feature from a pinned version. A similarly named Part Studio may only be an example. Check the feature specification, source and a configured example for required queries, enum types, lookup paths, units and defaults normally supplied by the UI. Two tools can use different types for the same visible option.
- After each logical change, check compilation, dependent feature states and the linked assembly. For a generic regeneration error, open **FeatureScript notices** for the affected Part Studio and trace the first failed precondition. Refresh face and sketch selections after topology changes. Verify that each selection still resolves to the intended geometry.
- Compare the saved source with the live revision and measure the resulting solids. Check actual lengths, bores, offsets and counts even after a clean rebuild. If a change fails, protect concurrent work and restore the last working state before handing off.

### Stage 1 — From layout to assembly

1. Agree on the robot origin and axes with software. A common origin is the drivebase center at floor level. In the course workflow, place Origin Cube first in each Part Studio. Use its mate connectors as shared references and exclude reference geometry from manufacturing quantities. [Top-down design](https://frcdesign.org/learning-course/stage1/1d/top-down-design/)
2. Sketch the robot envelope, field interfaces and mechanism travel in a Main Layout Sketch Part Studio. Use side and plan views to locate axes, mounting points and working surfaces. Show extreme poses with construction geometry. Keep detailed profiles and hole patterns downstream. Fully constrain the sketches and use symmetry, patterns and named dimensions for shared relationships. [Layout sketches](https://frcdesign.org/learning-course/stage1/1d/layout-sketch/)
3. Use Derived to bring only the needed layout sketches into each subsystem Part Studio. Model related parts together. Project shared interfaces with Use, offset sketch planes from stable datums and mirror repeated geometry. Name features and parts, group features in folders and assign materials for mass estimates. [Part Studios](https://frcdesign.org/learning-course/stage1/1d/part-modeling/)
4. Locate plate holes first. Build the outline around their required edge margins with tangent arcs and lines. Preserve material between loaded holes. Pattern repeated mounting holes from the actual interface and check the pilot and fastener clearances. [Plate workflow](https://frcdesign.org/learning-course/stage1/1a/section2-exercise1/)
5. Choose a motor and reduction from the required output speed and torque under load. Multiply stage ratios and allow for losses. Check gear pitch diameters, tooth compatibility and direction. Set belt or chain centers from pitch, tooth counts and an available integer length using the course calculator functions. Generate the run with Belt & Chain Gen and verify the count, wrap, alignment and tension adjustment. [Gears](https://frcdesign.org/learning-course/stage1/1b/gears/) · [Belts](https://frcdesign.org/learning-course/stage1/1b/belts/) · [Chain](https://frcdesign.org/learning-course/stage1/1b/chain/)
6. Insert parts together at their modeled positions by accepting the insert dialog before placing them in the viewport. Group rigid parts with their origin reference and Fasten that reference to the assembly origin. Use Replicate or patterns for repeated hardware and check every resulting stack. Combine rigid subassemblies with limited Revolute or Slider mates at the moving interfaces. Drag through the travel and inspect remaining degrees of freedom. [Assembly](https://frcdesign.org/learning-course/stage1/1d/assembly-modeling/) · [Moving assemblies](https://frcdesign.org/learning-course/stage2/2b/assembly/)
7. Reserve space for bumpers, battery access, electronics and wiring before pocketing the frame. Keep the battery low and secure. Review connector access and cable routing with electrical teammates and check current rules for bumper geometry and attachment. [Subsystem workflow](https://frcdesign.org/learning-course/stage1/1e/introduction/)

### Stage 1 — Frame, gearbox and subsystem exercises

- **Frame geometry.** Constrain one corner of a rectangular frame around the module envelope. Mirror the rails and crossmembers about the centerlines. For angled frames, use a side sketch to control the slope and joint locations. After converting the extrusions to tubes, check that each cut member is a separate part and that the frame sits at the intended height. [Drivetrain frame](https://frcdesign.org/learning-course/stage1/1a/section1-exercise4/) · [Triangle frame](https://frcdesign.org/learning-course/stage1/1a/section1-exercise6/)
- **Gussets and joints.** Project the tube holes into the gusset sketch and build the perimeter around the joint. In the assembly, check the actual grip length of each rivet and the space for the setting tool. Where a through-bolt could crush thin tubing, fit a block inside the tube across the bolt row. Chamfer its entry and check the bore alignment in section view. [Gussets](https://frcdesign.org/learning-course/stage1/1a/section2-exercise2/) · [Rivets](https://frcdesign.org/learning-course/stage1/1a/section3-exercise1/) · [Crush blocks](https://frcdesign.org/learning-course/stage1/1c/exercise4/)
- **Gearbox packaging.** Draw pitch circles to establish shaft centers and separate outside envelopes for collision checks. For a two-stage reduction, place the first driven gear and second pinion on the same intermediate shaft. Check both mesh planes in section. For a belt output, align pulley grooves and leave room to install the belt. Keep the motor screws accessible after fitting the transmission. [Two-stage gearbox](https://frcdesign.org/learning-course/stage1/1b/exercise2/) · [Gear and belt gearbox](https://frcdesign.org/learning-course/stage1/1b/exercise3/) · [Flipped gearbox](https://frcdesign.org/learning-course/stage1/1c/exercise5/)
- **Direction and torque transfer.** An equal-tooth external gear pair reverses rotation at the same speed. Use this when two outputs need opposite directions and trace each branch to its working surface. For printed pulleys, check for a compatible metal hub or pinion insert to carry torque and resist bore wear. [Direction swap](https://frcdesign.org/learning-course/stage1/1c/exercise6/) · [Printed pulley interfaces](https://frcdesign.org/learning-course/stage1/1c/exercise3/)
- **Telescoping mechanisms.** Choose guide blocks before setting the gap between nested tubes. Check guide engagement at full extension and the clearance between the moving stage and its retaining hardware at full retraction. Use a section view through the retention bolt to verify its path. [Telescoping hook](https://frcdesign.org/learning-course/stage1/1c/exercise4/)
- **Centering and spacing.** In plan view, mirror one wheel about the desired piece centerline to control the opening. Check whether the contact directions guide an offset piece toward the center. Where several spacers share a thickness, evaluate a printed block with aligned bores to simplify assembly. [Indexer centering](https://frcdesign.org/learning-course/stage1/1c/exercise8/) · [Vertical rollers](https://frcdesign.org/learning-course/stage1/1c/exercise7/)
- **Robot integration.** Lay out electronics with room for plugs, wire bends and inspection. Model the bumper profile along the frame and check access to its mounts. Wait until design review is complete to pocket the bellypan and plates. Preserve mounting lands and continuous ribs between supports. [Electronics](https://frcdesign.org/learning-course/stage1/1e/electronics/) · [Bumpers](https://frcdesign.org/learning-course/stage1/1e/exercise4/) · [Bellypan pocketing](https://frcdesign.org/learning-course/stage1/1e/exercise3/)

### Stage 2 — Apply the workflow to mechanisms

- **Intakes.** Sketch the game-piece path first, including off-center entry, handoff and any bumper crossing. Place rollers around that path and check contact velocity at each surface. Maximize capture width within the available envelope. Match roller compliance to the piece and test grip before increasing compression. For floor pickup, the course suggests starting near twice maximum robot speed at the roller surface. For stationary pickup, size speed from transfer time and available torque. Protect exposed structure and provide a sensor location. [Intake rules](https://frcdesign.org/learning-course/stage2/2c/intake-golden-rules/) · [Rollers](https://frcdesign.org/learning-course/stage2/2c/rollers/)
- **Roller and pivot choices.** Compare a driven shaft with a fixed axle carrying a roller on bearings. A fixed axle can brace the sides. For a moving arm, consider transmitting roller power through the pivot axis to keep the motor on the base. Check arm torque, impact loads, backlash and access to the tensioner at both travel limits. [Pivot drive](https://frcdesign.org/learning-course/stage2/2c/zombie-axles/) · [Tensioning](https://frcdesign.org/learning-course/stage2/2b/tensioning/)
- **Shooters.** Start with the desired trajectory and exit speed. Relate wheel diameter and RPM to surface speed, then test slip, compression, wrap and spin. Keep the structure stiff and pulleys close to bearings. Check recovery between shots and isolate friction from misalignment or spacers rubbing outer races. [Exit velocity](https://frcdesign.org/learning-course/stage2/2a/exit-velocity/) · [Friction](https://frcdesign.org/learning-course/stage2/2a/friction-efficiency/)
- **Elevators.** Lay out stage overlap, guides, cable paths, anchors and tensioning access before placing the gearbox and crossmembers. Check stage synchronization and cable clearance at both limits. Use limited Slider mates and a Linear Relation matching the actual rigging ratio. [Rigging](https://frcdesign.org/learning-course/stage2/2d/rigging/) · [Assembly](https://frcdesign.org/learning-course/stage2/2d/assembly/)

### Stage 2 — Motion and adjustment checks

- **Shooter repeatability.** Compare exit speed and spin across the expected range of piece sizes. Check how shaft deflection changes the gap under load. Keep both bearing locations for a belt run on one plate where practical to reduce accumulated alignment error. [Compression and wrap](https://frcdesign.org/learning-course/stage2/2a/compression-wrap/) · [Spin control](https://frcdesign.org/learning-course/stage2/2a/spin-control/) · [Friction](https://frcdesign.org/learning-course/stage2/2a/friction-efficiency/)
- **Dead axle pivots.** Compare tube diameters for bending stiffness, mass and available bushing sizes. Check play at the end of the arm when reversing direction. Inspect hub fit, sprocket alignment and chain slack separately. Reserve a straight run for an inline tensioner or allow the drive mount to slide. [Strength](https://frcdesign.org/learning-course/stage2/2b/strength/) · [Backlash](https://frcdesign.org/learning-course/stage2/2b/backlash/) · [Tensioning](https://frcdesign.org/learning-course/stage2/2b/tensioning/)
- **Cascade elevators.** Let the guide block geometry set the spacing between stages. Trace each cable from anchor to clamp and check the clamp fasteners against the crossmember. For a shared cable with one adjustable end, release the clamp during tensioning so both sides can equalize, then secure it and verify stage alignment. [Elevator blocks](https://frcdesign.org/learning-course/stage2/2d/elevator-blocks/) · [Cable clamps](https://frcdesign.org/learning-course/stage2/2d/cable-clamp/) · [Cable ends](https://frcdesign.org/learning-course/stage2/2d/cable-ends/)

### Review and iteration

Change a driving dimension in a test workspace and verify that the dependent parts, transmission and mates update together. Restore the intended value, inspect the assembly and compare the result with the functional brief. Review the feature tree for fragile references and repeated work. Ask a teammate to check the design and record what to practice next. [Self-review](https://frcdesign.org/learning-course/stage1/1a/focusing-on-improvement/) · [Next steps](https://frcdesign.org/learning-course/next-steps/)

## FRCDesign course reference

This section covers every page of the [FRCDesign learning course](https://frcdesign.org/learning-course/), read on 2027-01-01. Some pages came from copies saved up to three months earlier. Use the map to find the lesson for a task, and the values as starting points. Open the page itself before relying on a detail, because the course changes and much of its geometry is only in images, videos and linked Onshape documents.

### Course map

Add a page name to its module path to get the address. For example, `stage1/1b/` and `belts` give `https://frcdesign.org/learning-course/stage1/1b/belts/`.

| Module | Path | Pages | Open it for |
|---|---|---|---|
| Setup: CAD | `course-setup/` | `new-to-cad` | Why the course uses Onshape |
| Setup: Onshape | `course-setup/new-to-onshape/` | `account-setup`, `performance-tuning`, `documents-page` | Accounts, slow graphics and finding documents |
| Setup: tools | `course-setup/required-course-tools/` | `part-library`, `featurescripts` | Installing FRCDesignApp and the custom features |
| Stage 1 start | `stage1/` | `introduction` | How the course works |
| 1A Onshape fundamentals | `stage1/1a/` | `focusing-on-improvement`, `section1-setup`, `section1-exercise0` to `section1-exercise6` | Self-review, sketches, tubes, drivetrain, box and triangle frames |
| 1A Plates | `stage1/1a/` | `section2-exercise1` to `section2-exercise4` | Plate outlines, gussets, patterns and motor mounts |
| 1A Assemblies | `stage1/1a/` | `section3-exercise1` to `section3-exercise5` | Rivets, Replicate, swerve modules, bolts and a full frame |
| 1B Power transmissions | `stage1/1b/` | `introduction`, `motors`, `shafts-bearings`, `torque-speed`, `gears`, `belts`, `chain`, `exercise1` to `exercise3`, `summary` | Ratios, center distances and gearboxes |
| 1C Practice mechanisms | `stage1/1c/` | `introduction`, `exercise-overview`, `exercise1` to `exercise8`, `summary` | In order: flat intake, dead axle rollers, shooter, telescoping hook, flipped gearbox, direction swap, vertical rollers, indexer centering |
| 1D Design methodology | `stage1/1d/` | `introduction`, `top-down-design`, `project-overview`, `layout-sketch`, `part-modeling`, `assembly-modeling`, `adding-components`, `top-level-assembly`, `summary` | Main layout, Derived, Origin Cube and the robot assembly |
| 1E Subsystem workflow | `stage1/1e/` | `introduction`, `project-overview`, `battery-mounting`, `electronics`, `exercise1` to `exercise5`, `review-summary` | In order: battery holder, electronics, bellypan pocketing, bumpers, bumper mounts |
| 2A Basic shooter | `stage2/2a/` | `introduction`, `project-overview`, `structure-rigidity`, `ball-trajectory`, `exit-velocity`, `compression-wrap`, `spin-control`, `friction-efficiency`, `layout-sketch`, `part-studio`, `assembly`, `summary` | Flywheels, hoods and feeders |
| 2B Dead axle pivot | `stage2/2b/` | `introduction`, `project-overview`, `strength`, `friction`, `power-transmission`, `tensioning`, `backlash`, `layout-sketch`, `part-studio`, `assembly`, `summary` | Arms, wrists and other rotating joints |
| 2C Slapdown intake | `stage2/2c/` | `introduction`, `project-overview`, `intake-golden-rules`, `robustness`, `pivot`, `rollers`, `zombie-axles`, `layout-sketch`, `part-studio`, `assembly`, `summary` | Intakes that reach over the bumper |
| 2D Cascade elevator | `stage2/2d/` | `introduction`, `project-overview`, `elevator-blocks`, `chain-attachment`, `rigging`, `cable-clamp`, `cable-ends`, `drive-system`, `layout-sketch`, `part-studio`, `assembly`, `summary` | Elevators and their rigging |
| After the course | | `next-steps` | Practice projects, design reviews and strategy resources |

The course mentions a Stage 3, which was not published when this was read.

### Where the team guide differs

The team's rules win where the two differ. These are the differences found:

| Topic | The course | Do this |
|---|---|---|
| Drivetrain | Model a 26 × 26 in frame with SDS MK4i modules. Its 1.75 in tube height, 4.625 in wheel box and 4.25 in corner offset belong to that module. | Start from 2423 Configurable Drivetrain and take the offsets from the installed modules. |
| Bumpers | 3/4 in ground clearance and a 1/4 in gap to the frame | Use the chosen drivetrain configuration and the current game manual. |
| Ribs | 0.15 in for gearbox plates, bellypan and bumper mounts, 0.2 in for the battery holder | Use the Team 2471 Part Lighten defaults above. |
| Purchased parts in a Part Studio | Derives block motors, pulleys, gearbox and rigging parts to build around | Insert purchased parts in the assembly. Use an interface sketch or a labeled reference in the Part Studio. |
| Material | 6061 aluminum or 1/4 in polycarbonate plates | Follow the team's part selection order. |
| Verification | Compares the instance count, and sometimes the weight, with a finished example | Use those as a quick check only, then run the checks in this guide. |

### Power transmission values

- **Motors.** CIM class motors, including NEO, Vortex, Falcon 500, Kraken X60 and Cu60, are drawn as a 2.5 in circle with #10-32 mounting holes on a 2 in bolt circle. Some are 60 mm across. Confirm the actual motor, since others such as the Kraken X44 differ.
- **Holes.** The exercises use 0.196 in for #10-32 clearance, 1.125 in for bearing seats, and 1.25 in for the motor boss or 1.5 in where a 12T pinion has to pass through. Adjust for the cutting process.
- **Ratios.** Divide driven teeth by driving teeth for each stage and multiply the stages. Ignoring losses, torque rises as speed falls. The course gives about 30:1 to 200:1 for arms, little or no reduction for shooters and rollers, and no more than 1:2 when speeding up.
- **Gears.** Pitch diameter is teeth divided by diametral pitch, normally 20 DP. Draw tangent pitch circles and enter the fraction, such as `(60/20)`, so the tooth count stays visible.
- **Belts.** FRC belts are normally 5 mm pitch and 9 or 15 mm wide. Use `#PulleyPD_5mm(teeth)` and `#BeltCTC_5mm(belt, pulley1, pulley2)`. Confirm the length is a whole number of teeth in a size that can be bought.
- **Chain.** #25 has 0.25 in pitch and is the usual choice. #35 has 0.375 in pitch and suits very high torque. Use `#SprocketPD_25(teeth)` and `#ChainCTC_25(links, sprocket1, sprocket2)`, with an even number of links. Allow pitch diameter plus one pitch for clearance.
- **Origin Cube supplies these functions.** Make it the first feature in the Part Studio. Keep the formula in the sketch instead of pasting a number from a calculator. Leave belt teeth off in Belt & Chain Gen to keep rebuilds fast.
- **Center distance allowance.** To cut friction, the course shortens belt centers by 0.01 to 0.02 in. Use 0.015 in for rollers linked in series and 0.02 in for intake rollers. Use the exact distance where backlash matters, such as a pivot drive.
- **Shafts.** Common hex sizes are 1/2 and 3/8 in. Rounded hex can run in round bearings. Use no more than two fixed bearings on a shaft. Use bushings for slow, heavily loaded pivots and bearings for fast, lighter loads.

### Modeling habits from the exercises

- Use the fewest dimensions that fully define a sketch, and tie geometry to the origin with symmetry and equal constraints. Use a driven dimension to watch a clearance without controlling it. Hold Shift while sketching to avoid accidental constraints.
- Set tube extrudes to **New** so neighbors do not merge. In Tube Converter, use “centered on tube” for drivetrain rails and “auto offset” for other tubes. Leave about 1/8 in where a slanted tube meets another tube.
- Dimension holes from tube edges, or project one hole and pattern it. Projecting every generated hole breaks the sketch when the tube length changes. Sketch gussets by hand, since the course warns that the gusset feature breaks when tubes change.
- Put motors, gears and belts in the plate sketch first, then holes, then the outline. Pick motor screws that stay reachable past the gear.
- In the assembly, hold Shift to lock a mate connector that is not on the face. Use Replicate for hardware and Assembly Mirror with **Transform** for opposite sides so no duplicate parts are created.
- Keep moving stages out of the base group. Build each moving group as a rigid assembly, with a mate connector owned by its Origin Cube at the pivot, and join them at the level above.
- Run Check Interference and use section views before calling the assembly finished.

### Structure and hardware

- Drivetrain example: 2 × 1 in tube with 1/8 in wall, 2 × 2 in crossmember with 1/16 in wall, and a 1/8 in 6061 bellypan. Hole patterns use 0.5 in spacing.
- Choose rivet grip length from the total thickness joined. The bellypan example uses 3/16 in aluminum rivets with 0.125 to 0.250 in grip. Include at least one bolt and nut at each riveted joint so the rivets do not work loose.
- Measure a bolt's path and round up to the next stock length. Check whether the far side is tapped. Put washers under every bolt in polycarbonate, and under both the head and nut at slotted holes.
- Tube plugs join tube ends without gussets. Nut strips join plates to tubes or to perpendicular plates. Use a crush block or crush plate where a bolt squeezes thin tube.
- Use a metal or pinion insert in printed pulleys. Merge several spacers into one printed block where it eases assembly, and keep matching rollers identical to reduce spares.
- To tension a chain with a sliding gearbox, slot its bolt holes and push on a flat face of the plate with a screw so the chain load cannot move it.

### Battery, electronics and bumpers

- Mount the 13 lb battery as low as possible in a close-fitting holder, with a strong buckle strap 1 or 2 in wide. The example strap wraps both the battery and the bellypan. Its 6.705 × 7.225 in cutout should be checked against the team's batteries.
- Put the main breaker near the battery and power distribution, where people can reach it. Put the IMU near the robot center. Follow the radio maker's mounting guide. Place the signal light where the current manual requires.
- The course says the roboRIO is retired for 2027 and lists SystemCore as the controller. Confirm legal electronics in the current manual.
- The course's fasteners are #10-32 for the PDH, #4-40 for the roboRIO, 1/4-20 for the main breaker, #6-32 for Pigeon 2.0 and #8-32 for Canandgyro. Its Electronic Mounting feature generates the holes.
- Pocketing the bellypan saves about 3 to 4 lb but adds machining time. The example uses a diamond pattern, with every mounting hole tied to a rib.
- Keep bumpers in their own Part Studio and assembly. Mounts need to stop the bumpers from lifting and allow fast changes. The example uses studs in the bumper wood, which drop into slots in four 3/16 in aluminum mounts.

### Mechanism starting points

- **Shooter.** The example uses 4 in wheels, two Kraken X60 motors, a 4:3 reduction and two 4 in brass flywheels, aiming above 12 m/s for the 2020 ball. Flywheel mass shortens recovery and lengthens spin-up. Use solid wheels at high speed, since compliant wheels can expand or fail. Use pulleys larger than 24T on the flywheel. Low-friction hood tape or powered back rollers reduce spin. Power both sides of the feeder for sticky pieces. Estimate spin-up, recovery and speed with the ReCalc flywheel calculator, and set compression by prototype.
- **Shooter layout.** Draw the field target, robot envelope, wheel, compressed wheel circle and ball path in that order. The example's 7 in ball uses 0.5 in of compression at the flywheel. Support the side plates with standoffs and a brace to the drivetrain.
- **Pivot.** Use a fixed 3/4 or 7/8 in round tube as the axle, and bolt a large sprocket to the arm. Both sizes have bushings with a 1.125 in outside diameter that fit common plate sprockets. The example uses 7/8 in tube and a 60T #25 sprocket. Keep live axles for light loads. Use three reduction stages or fewer, counting the sprockets. Shim hex fits and align the sprockets on both sides.
- **Chain tension.** Leave a straight run for an inline tensioner. If it could reach a sprocket, slide or rotate the gearbox instead.
- **Intake.** Make the opening as wide as possible and let the robot center the piece after pickup. Use firm rollers for soft pieces and soft rollers for hard ones. Grippier material is often better than more compression. The example uses 1/4 in polycarbonate main plates, one Kraken at 1.6:1 for three rollers, and drives both arms from one cross shaft to avoid twisting.
- **Intake pivot ratio.** The course suggests about 30:1 to 42:1, checked with an arm calculator. Its example lists 16:1 with 12:48 sprockets as 42:1, but those figures multiply to 64:1, so do not copy it. The example has no absolute encoder and sets zero at the stowed stop or the floor.
- **Roller power through the pivot.** The course calls this a “zombie axle”. The pivot shaft holds the arm and spins to drive the rollers, which keeps the motor on the base.
- **Elevator rigging.** Choose the cable paths before the motors and crossmember, because they set both. In cascade rigging each stage moves the same distance relative to its parent, and the intermediate stages carry more force. Continuous rigging needs less reduction, but the order in which stages move depends on friction.
- **Elevator layout.** Start with the extended side view, then check the retracted view and the front view. Bought blocks from WCP or TTB set the gap between stages. The example drives the first stage by chain, with NEO motors on MAXPlanetary gearboxes.
- **Elevator cables.** Use at least one loop per stage, with a ratcheting spool on one end and a fixed loop on the other. Drill the spool shaft to anchor the cable and use a self-tightening knot. A failed cable end can disable the elevator for a match.
- **Elevator mates.** Use one limited Slider per moving stage and a 1:1 Linear Relation for the cascade example.

## Design for weight, stiffness and service

- Start with a compact perimeter around the required interfaces. Connect bearings, mounting points and structural members with continuous ribs. Give each loaded spacer mount a direct path into a bearing boss, crossmember or substantial perimeter rib. Add a diagonal brace where a mount would otherwise sit on a flexible tab.
- After filleting and pocketing, compare every hole with the intended pattern. Check that each circular hole has a closed boundary and full support under the washer, spacer end or bearing flange. Measure minimum material from the bore edge to the exterior, to pockets and to neighboring holes separately. Inspect both faces where recesses differ. Review a labeled plan view of each plate.
- Set margins from load, material, thickness, manufacturing tolerance and bearing or fastener requirements. Record the tightest margins and their locations. Compare mass or volume before and after pocketing and check stiffness separately. A closed hole alone does not establish adequate support.
- Keep the motor inside the frame where possible. Clock the actual motor model to check the mounting pattern, pilot, wire exit, connector access, shaft shoulder and blind-hole depth. Leave a path to install and remove the motor.
- Support loaded gear shafts on both sides of the gears and pulleys. A removable bearing plate on through-bolted standoffs gives access for assembly. Check the standoffs against the full gear outside diameters, belt runs and pulley flanges.
- Preserve functional inside dimensions when increasing plate thickness. Recalculate the shaft ends, spacers, motor offset, gear and pulley planes, bolt lengths and thread engagement together. Derive related positions from shared datums where possible.

## Model the real parts and hardware

- Never hand-model a purchased component for realistic CAD. Use the configured library model or, if unavailable, the manufacturer's CAD. In Onshape, insert the source part or subassembly into the target assembly. Do not derive or instantiate purchased components in the mechanism Part Studio, including through FeatureScript. Mate one instance to the intended interface and pattern repeated instances where appropriate. Exclude block proxies when inserting the detailed parts.
- Check included accessories, body dimensions, hub width, bore orientation, shaft length, mounting pattern and anchor holes. Keep vendor files alongside the generator. If no suitable model is available, flag the missing part and retain only a labeled planning envelope until an accurate source is available.
- Check both the across-flats and across-corners dimensions of rounded hex stock against bearing IDs. Include bearing width and flange thickness. Keeper washers should overlap the flange and leave the inner race free. Size their stand-offs to the actual flange.
- Flag equal nominal shaft and bore diameters for a tolerance check. Compare the largest permitted shaft with the smallest permitted bore for a slip fit and test actual stock. Check that rotating spacers contact the intended race and clear the seal and stationary hardware.
- Provide axial retention on both ends of each cut shaft. Account for the motor shaft separately. Walk from shoulder to washer through bearings, gears, pulleys and every spacer. Check each sum against the available length and allow for actual tolerances and shimming. A missing spacer behind the pinion can leave the gear free to move.
- Include tube plugs, their anchors through the tube walls, plate bolts, nuts, washers and every spacer in CAD and the BOM. Keep hardware clear of the game piece. Check tube corner radii and weld seams against plug stock.
- Use tapped holes where the plate material and engagement permit. Subtract the washer, stand-off and unthreaded stack from under-head screw length. Verify usable thread depth, bottoming clearance and protrusion. Distinguish clearance holes from tap drills in the DXFs and machining notes. Model smooth threaded interfaces consistently.

## Rebuild and check

State what was verified and where. Distinguish a Part Studio interference check, a rigid assembly insertion and a moving assembly tested through travel. Identify simplified gears, pulley cores, threads and vendor envelopes. A toothed belt over a smooth core can establish packaging but cannot validate tooth engagement. Keep simplified geometry out of fabrication exports until the working profiles and fits are verified.

1. Work inside the project folder. Keep the native CAD reference, source and parameters, vendor inputs, STEP, DXFs, print-ready 3MF or STL files, hardware BOM, spacer list, machining notes and preview together. Record the 3D Builds design link and the Onshape document and version links. Keep a copy of the 3D Builds source files and any build123d generator as applicable. Use relative paths and document units. Validate generators in a scratch copy to protect approved exports.
2. Assert dimensions, angle, belt centers, gear pitch distances, bearing alignment, plate thicknesses, axial sums and hardware counts. Read exported DXFs back to verify units, hole counts, coordinates and diameters.
3. For printed parts, check the exported mesh in the slicer for scale, orientation, wall thickness and unsupported features. For sheet parts, verify the profile against the selected stock and cutting process.
4. Run a full interference check in the native assembly. In Onshape, check representative poses and travel limits. In 3D Builds, run the exact interference check at each named pose and inspect anything it reports as unknown or unchecked. Measure critical fits and inspect an isometric view. Detailed vendor models may take several minutes. Check the pending result before repeating an import. An independent build123d intersection check helps isolate problems.
5. Review access for bolts, shafts and tools. A static interference pass only establishes fit at the modeled pose. Verify gear mesh through rotation, belt tension, strength, wire clearance and game-piece compression separately.
6. Regenerate BOM and cut lists from final geometry. Reconcile CAD bodies with physical items. Count a modeled screw head and shank together and check for accessories already included in purchased assemblies. Group spacers by bore, outside diameter, length, material and secondary operations. Mark spacer lists as subsets of the BOM. Compare ZIP entries with the working files before retiring obsolete revisions. Keep one approved package per project. Respect live CAD lock files and save exports out of temporary folders.
