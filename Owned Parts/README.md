# Owned parts

Off-the-shelf parts found in the STEP exports of the 2025 and 2026 robots, one STEP file each. Start here when choosing parts for a new robot.

**These are parts the robots were modeled with. Shelf stock has not been counted.**

- `from-robots/`: 130 parts, by category. 39 of them are a best guess at the maker, version or origin.
- `other-versions/`: 40 other sizes of parts in those families, from the manufacturers. The team has not confirmed owning them.
- `parts.csv`: part numbers, quantity on each robot, cut lengths and the name in the export. `question` is the number in the list below.
- `other-versions.csv` and `routed-parts.csv`: the other sizes, and the belts, chain and rope.

| Category | Parts | Best guesses |
|---|---|---|
| Motors | 6 | 0 |
| Motor controllers and power | 9 | 3 |
| Control and sensors | 10 | 6 |
| Swerve modules | 3 | 0 |
| Gearboxes | 15 | 1 |
| Gears and sprockets | 7 | 3 |
| Wheels | 7 | 2 |
| Bearings and bushings | 8 | 0 |
| Shafts, spacers and collars | 15 | 9 |
| Linear motion | 5 | 2 |
| Structure | 19 | 13 |
| Fasteners | 26 | 0 |

Pictures of every part: [1](preview-1.png), [2](preview-2.png).

## Before you use a file

- Shafts, tube and rollers are modeled at the longest length cut for the robots. `parts.csv` has every length.
- Files marked `maker's file` came from the manufacturer, because the robot export had the part in loose pieces.
- Some electronics are simplified models. Check mounting holes against the maker's drawing.
- Wheels of different hardness share one shape. UltraPlanetary 3:1 and 5:1 cartridges have the same outside size as the 4:1 file.

## To clarify

1. **Owned quantities.** Counts are what each robot model contains. Nothing here says what is on the shelf. *Are both robots available to strip for parts, and is there shelf stock to add?*
2. **IMU on the 2025 robot.** A Redux Canandgyro or a Studica navX3. The export gives it a circuit board part name. *Which IMU is it?*
3. **Through Bore Encoders.** V1 (REV-11-1271). V1 and V2 are almost the same outside size. *V1 or V2 on each robot?*
4. **CAN boards on the 2026 robot.** Four SWYFT CANnect Direct V2 and one Inject V2, from their shape and the 4 plus 1 count. I could not reach SWYFT's CAD to confirm. *Is that the kit you have, and is it V2?*
5. **Snap action breakers.** The body matches the 20 and 30 A style, not 40 A. 20 are modeled. *How many of each rating do you have?*
6. **Battery and its connector.** A generic 12 V robot battery with an Anderson SB50 connector. *Which battery brand and how many?*
7. **roboRIO.** The model has no name, so it could be a roboRIO 1 or 2. *Which version, and will you reuse them?*
8. **OV9281 cameras.** Six bare camera boards with lenses on the 2025 robot. *Who makes them, and which lens?*
9. **MAXPlanetary on the 2026 robot.** Drawn as a plain block, so the cartridges inside are unknown. *Which cartridges are in it?*
10. **Box tube.** Seven size and wall combinations. The 0.094 in wall is probably the 0.1 in tube the plugs are made for. The 0.04 in wall is probably REV or SWYFT light tube. *Which brands and walls do you stock?*
11. **Round tube rollers.** 1.25 in and 2 in OD with a 1/16 in wall. Material is not in the export. *Polycarbonate or aluminum?*
12. **Hex shaft.** Cut from 1/2 in rounded hex, plus some 3/8 in. One set is marked 7075. *Which stock do you buy, and which lengths are worth keeping as spares?*
13. **Spacers.** 28 hex spacers are named "Custom Spacer", and four round 9.5 mm spacers have no name. I kept them in the library. *Are these bought, or printed?*
14. **2 in flex wheels.** WCP straight flex wheel, from the "stretch bore" name. *Right maker? Any other hardness in stock?*
15. **3 in compliant wheels.** AndyMark am-3946, 35A. Two of the ten are modeled at 2.6 in across. *Are those two trimmed, or squeezed in the model?*
16. **30T and 40T gears.** Generic 20 DP gears with no maker. The 1/2 in hex ones are the same size as WCP-0706 and WCP-0711. *Which brand are they?*
17. **Top elevator bearing plate.** A ThriftyBot plate, because ELEV-DRIVE-002 follows their part numbers and they sell one by that name. *Bought, or cut by the team?*
18. **T tube connector and straight gussets.** SWYFT SR-TUBECONNECTOR-01, and four gussets with no maker. *Bought, or cut by the team?*
19. **3/8 in nut strip and 1/8 in tube plugs.** No maker in the export. The plugs are the same size as WCP-2067. *Which brands are they?*
20. **Energy chain.** About 1 in wide, drawn as one solid in its bent shape. *Which brand and model?*
21. **Belts, chain and rope.** Listed in routed-parts.csv with no CAD, because the models are bent to fit one robot. *Do you want a stock list by tooth count?*

These looked team-made from their names, shapes or colors, so I left them out. Say so if any of these were bought:

- Gears and pulleys named "Custom", and herringbone gears
- Breaker shroud, modeled as "Shroud (#10 Through)"
- MK5n Swerve Corner (4)
- OrangePi5 case base and lid
- Configurable Crush Block (2)
- Bristle wheel hubs (4)
- 10_32 Spacer (4), 1/2 in OD x 1-1/8 in
- MAXSpline clip (named Part 8) and 3 in MAXSpline plates (named Part 9, two)

Not in either robot model, so not in the library: radio and robot signal light.
