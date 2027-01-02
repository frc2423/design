"""Writes the 3D Builds source files of the Crescendo alpha from the approved sketch (../crescendo-alpha.json).

Run:  python build_3d.py FOLDER     (FOLDER is the design's project folder, with the bought parts' files in it)
Needs shapely. Every custom part is drawn where it sits on the robot.
Points are (Y, Z) in inches: Y toward the intake (the sketch's X), Z up from the carpet. 3D X is minus the sketch's left.
Travis, 2027-01-02: on the 2025 drive base, no bumper needed, laser parts inside 19.25 x 10.5 in (simple parts can be cut by hand instead), no precise shaft lengths.
"""
import json, math, os, sys
from shapely.geometry import LineString, MultiPoint, Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
SK = json.load(open(os.path.join(HERE, "..", "crescendo-alpha.json")))["parts"]
RIGHT, LEFT, UP, DOWN, FRONT, BACK = (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0)
n = lambda v: f"{round(v, 4) + 0:g}"
i = lambda v: f"{n(v)} inch"
pt = lambda q: f"[{', '.join(i(v) for v in q)}]"
vec = lambda q: f"[{', '.join(f'{v:.6f}' for v in q)}]"
PLY = ['material "Birch plywood" (density: 680 kg/m3)', 'color "#d9b98a"', "made by laser"]
LUMBER = ['material "Pine" (density: 500 kg/m3)', 'color "#e2c48d"', "made by saw"]
PRINT = ['material "PA-CF nylon" (density: 1150 kg/m3)', 'color "#24272c"', "made by print"]
POLY = ['material "Polycarbonate" (density: 1200 kg/m3)', 'color "#8fa3b0"', "made by shear then bend"]
def write(f, t): open(os.path.join(OUT, f + ".txt"), "w").write(t.rstrip() + "\n")
def part(f, title, how, body): write(f + ".part", "partdown 3\npart \"%s\" {\n  %s\n%s\n  // Drawn in place, so it seats on the robot's origin\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}" % (title, "\n  ".join(how), body.rstrip()))

# ---- The ramp's own directions: s up the ramp, m square to it
A = math.radians(52); C, S_ = math.cos(A), math.sin(A)
T = (13 + (8.8 - 2.6) / math.tan(A), 2.6)
B = math.radians(25)
P = lambda s, m: (T[0] - s * C + m * S_, T[1] + s * S_ + m * C)               # on the 52 degree ramp
Q = lambda e, m: (T[0] + e * math.cos(B) + m * math.sin(B), T[1] - e * math.sin(B) + m * math.cos(B))   # on the 25 degree entry
ENTRY = 1.7 / math.sin(B)
at = lambda k: (SK[k]["u"], SK[k]["v"])
IN, FEED, TOP, BOT = map(at, ("in_r", "feed_r", "sh_top", "sh_bot"))
SF = (T[0] - FEED[0]) * C + (FEED[1] - T[1]) * S_; SS = SF + 11.9             # where feed and shooter shafts are up the ramp
RAIL0, RAIL_L = .5, 21.0; RAILC = RAIL0 + RAIL_L / 2                          # sloped rail, 21 in, holes every 1/2 in from its middle
near = lambda s: RAILC + (round((s - RAILC) / .5 - .5) + .5) * .5              # the rail's hole nearest to s
PX = (8.5, 8.75)                                                               # side plates
X = lambda q, x: (x, *q)
ring = lambda c, r, k, a0=45: [(c[0] + r * math.cos(math.radians(a0 + 360 * j / k)), c[1] + r * math.sin(math.radians(a0 + 360 * j / k))) for j in range(k)]
def hull(*cs): return MultiPoint([q for p, r in cs for q in Point(p).buffer(r, 5).exterior.coords]).convex_hull
pts = lambda g_: list(g_.exterior.coords)[:-1]
plist = lambda ps: "[" + ", ".join(pt(q) for q in ps) + "]"
CUTS = {}
TURN = {}
def flat(f, title, shape, holes, why, slots=(), how=PLY):
    """A plywood side plate, drawn flat and turned so that it fits the laser as it lies. shape and holes are in the robot's side view."""
    a = rect_of(shape, True); c, s = math.cos(a), math.sin(a); TURN[f] = (0, c, s)
    r = lambda q: (q[0] * c + q[1] * s, q[1] * c - q[0] * s)
    b = f"  // why: {why}\n  // Turned, so that it fits a 19.25 x 10.5 in laser as it lies\n  sketch outline_plan on xy {{ outline = polygon({plist(map(r, pts(shape.simplify(.008))))}) }}\n  plate = extrude(outline_plan, 0.25 inch)\n"
    for nm, d, qs in holes: b += f"  // {nm}\n  sketch {nm.lower().replace(' ', '_')}_plan on xy {{ dots = repeat(circle(d: {i(d)}), at: {plist(map(r, qs))}) }}\n  {nm.lower().replace(' ', '_')} = cut({nm.lower().replace(' ', '_')}_plan)\n"
    for k, (a_, c_, w) in enumerate(slots): b += f"  // Slot for a screw that slides\n  sketch slot_{k}_plan on xy {{ gap = slot(from: {pt(r(a_))}, to: {pt(r(c_))}, width: {i(w)}) }}\n  slot_{k} = cut(slot_{k}_plan)\n"
    part(f, title, how, b); CUTS[f] = shape
def rect_of(shape, angle=False):
    """Smallest rectangle round it that fits the laser, or None."""
    best = None
    for a in range(180):
        r = math.radians(a); q = [(x * math.cos(r) + y * math.sin(r), y * math.cos(r) - x * math.sin(r)) for x, y in shape.exterior.coords]
        w, h = (max(v[j] for v in q) - min(v[j] for v in q) for j in (0, 1))
        if w <= 19.25 and h <= 10.5 and (best is None or w * h < best[0] * best[1]): best, turn = (round(w, 2), round(h, 2)), r
    return turn if angle else best

# ---- Assemblies
class Asm:
    def __init__(s, f, title, note): s.f, s.title, s.note, s.r = f, title, note, ["  // why: a mirrored part has its X turned around, so its seat needs the same\n  frame mirrored = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])"]
    def own(s, *fs, mirror=False):
        for k in fs:
            s.r.append(f"  use {k} = part(\"{k}.part\")\n  joint {k}_seat = fixed(world, {k}.seat, same_way: true)")
            if mirror: s.r.append(f"  use {k}_left = part(\"{k}.part\", mirror: yz)\n  joint {k}_left_seat = fixed(mirrored, {k}_left.seat, same_way: true)")
    def plates(s, f, *xs):
        """The same flat plate at each X of its left face."""
        for k, x in xs: s.put(k, f + ".part", (x, 0, 0), RIGHT, TURN[f])
    def put(s, k, f, o, z=UP, x=RIGHT, frame="seat", **par):
        kind = "part" if f.endswith(".part") else "assembly"
        s.r.append(f"  use {k} = {kind}(\"{f}\"{''.join(f', {a}: {b}' for a, b in par.items())})\n  frame {k}_at = place(origin: {pt(o)}, z: {vec(z)}, x: {vec(x)})\n  joint {k}_seat = fixed({k}_at, {k}.{frame}, same_way: true)")
    def save(s): write(s.f + ".asm", f"partdown 3\n// {s.note}\nassembly \"{s.title}\" {{\n" + "\n".join(s.r) + "\n}")
SCREWS = {}
def side(v): return FRONT if abs(v[1]) < .9 else UP
def bolt(a, k, o, z, length, grip=None, kind="screw.part"):
    """A #10-32 screw. o: where its head sits, z: the way the head faces. grip: how far down the nut sits, None for no nut."""
    a.put(k, kind, o, z, side(z), length=i(length)); SCREWS[(kind, length)] = SCREWS.get((kind, length), 0) + 1
    if grip: a.put(k + "_nut", "nylock.part", tuple(p - q * grip for p, q in zip(o, z)), tuple(-q for q in z), side(z)); SCREWS[("nylock.part", 0)] = SCREWS.get(("nylock.part", 0), 0) + 1

# ---- Small hardware
write("screw.part", """partdown 3
part "Button head screw, #10-32" {
  bought
  designation "#10-32 x {length:inch} in button head cap screw"
  material "Alloy steel" (density: 7800 kg/m3)
  color "#2a2b2e"
  param length = 1.75 inch in 0.25..4 inch "Length"
  // Head. Z points out of it
  sketch head_plan on xy { disc = circle(d: 0.361 inch) - ngon(6, across: 0.125 inch) }
  head = extrude(head_plan, 0.101 inch)
  // rough: a plain shank, with no thread drawn
  sketch shank_plan on xy { disc = circle(d: 0.19 inch) }
  shank = extrude(shank_plan, length, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
for f, t, d, c in (("flat_screw", "Flat head screw, #10-32", "#10-32 x {length:inch} in flat head socket screw", "#2a2b2e"), ("wood_screw", "Wood screw, #10", "#10 x {length:inch} in flat head wood screw", "#c8a24a")):
    write(f + ".part", f"""partdown 3
part "{t}" {{
  bought
  designation "{d}"
  material "Alloy steel" (density: 7800 kg/m3)
  color "{c}"
  param length = 1 inch in 0.25..4 inch "Length"
  // Head, flush with the surface. Z points out of it
  sketch half on xz {{ cone = polygon([[0, 0], [0.19 inch, 0], [0.095 inch, -0.112 inch], [0.095 inch, 0 inch - length], [0, 0 inch - length]]) }}
  body = revolve(half, axis: y)
  // Driver socket
  sketch hex_plan on xy {{ hex = ngon(6, across: 0.125 inch) }}
  socket = cut(hex_plan, depth: 0.08 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
write("nylock.part", """partdown 3
part "Nylock nut, #10-32" {
  // Z points away from the part it clamps
  bought
  designation "#10-32 nylock nut"
  material "Alloy steel" (density: 7800 kg/m3)
  color "#b9bec4"
  sketch hex_plan on xy { hex = ngon(6, across: 0.375 inch) - circle(d: 0.19 inch) }
  nut = extrude(hex_plan, 0.234 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("insert.part", """partdown 3
part "Heat-set insert, #10-32 x 3/8 in" {
  // Z points out of the print
  bought
  designation "#10-32 x 3/8 in tapered heat-set insert, McMaster 93365A156"
  material "360 brass"
  color "#c9a23a"
  sketch ring_plan on xy { ring = circle(d: 0.246 inch) - circle(d: 0.19 inch) }
  body = extrude(ring_plan, 0.375 inch, down: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("tube.part", """partdown 3
part "Box tube 2 x 1, #10 hole grid" {
  // Punched tube, cut to any length. X runs along it, Z is its taller side
  material "6061-T6"
  color "#c9cdd2"
  made by saw
  param length = 21 inch in 1..47 inch "Cut length"
  param wall = 0.0625 inch in 0.03..0.125 inch "Wall"
  let holes = floor((length - 0.4 inch) / 0.5 inch) + 1
  let reach = (holes - 1) * 0.25 inch
  sketch section on yz { outline = rect(1 inch, 2 inch) - rect(1 inch - 2 * wall, 2 inch - 2 * wall) }
  tube = extrude(section, length, both: true)
  // Half-inch grid through the taller faces
  sketch side_grid on xz { dots = repeat(circle(d: 0.201 inch), at: grid(center: [0, 0], count: [holes, 3], step: [0.5 inch, 0.5 inch])) }
  side_holes = cut(side_grid)
  // One row through the 1 in faces
  sketch top_grid on xy { dots = repeat(circle(d: 0.201 inch), at: row(from: [-reach, 0], to: [reach, 0], count: holes)) }
  top_holes = cut(top_grid)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("base_tube.part", open(os.path.join(OUT, "tube.part.txt")).read().replace("Box tube 2 x 1, #10 hole grid", "2025 frame tube, 2 x 1 x 1/8 in").replace("made by saw", 'bought\n  designation ""').replace("wall = 0.0625", "wall = 0.125").replace("(length - 0.4 inch)", "(length - 1 inch)"))
write("spacer.part", "partdown 3\npart \"Wheel spacer, printed\" {\n  %s\n  // why: any length within 1/16 in works, because collars close the stack\n  param length = 2 inch in 0.1..6 inch \"Length\"\n  sketch ring_plan on xy { ring = circle(d: 0.85 inch) - ngon(6, across: 0.52 inch) }\n  body = extrude(ring_plan, length, both: true)\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}" % "\n  ".join(PRINT))

def bought(f, title, step, color, mass, o="[0, 0, 0]", z=UP, x=RIGHT, des=None):
    write(f + ".part", f"partdown 3\npart \"{title}\" {{\n  // The maker's or the team's own file\n  bought\n" + (f"  designation \"{des}\"\n" if des is not None else "") + f"  color \"{color}\"\n  mass {mass}\n  body = import(\"{step}.step\", origin: place(origin: {o}, z: {vec(z)}, x: {vec(x)}))\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}")
bought("wheel_3in", "Compliant wheel, 3 x 1 in, 35A", "wheel_3in", "#2e7d46", "90 g", z=FRONT, x=RIGHT, des="AndyMark am-3946, 1/2 in hex")
bought("wheel_4in", "Stealth wheel, 4 x 1 in, 40A", "wheel_4in", "#33363a", "0.25 lb", z=FRONT, x=RIGHT, des="4 x 1 in stealth wheel, 1/2 in hex")
# why: Vortexes, because the team has many of them (Travis, 2027-01-02). Seat is the face that bolts on, z runs into the motor
bought("vortex", "NEO Vortex motor", "rev_21_1652", "#2a2c30", "0.99 lb", z=FRONT, des="REV-21-1652")
bought("spark_flex", "SPARK Flex motor controller", "rev_11_2159", "#17181a", "0.25 lb", des="REV-11-2159")
bought("maxswerve", "REV MAXSwerve module (on the 2025 base)", "maxswerve", "#8d9298", "5 lb", des="")
bought("belly_pan", "Belly pan (on the 2025 base)", "belly_pan_2025", "#c9cdd2", "4 lb", des="")
bought("battery_holder", "Battery holder (on the 2025 base)", "battery_holder", "#24272c", "0.8 lb", des="")
bought("battery", "Robot battery, 12 V", "robot_battery", "#1d1f22", "13 lb", des="")

# ---- The 2025 drive base, measured from the team's file
ba = Asm("drive_base", "2025 DRIVE BASE", "26 x 26 in, two stacked 2x1 tubes, as in the team's 2025 robot file. Electronics are on the belly pan, but the file does not say where")
for k, (x, y, ax) in enumerate(((12.5, 0, FRONT), (-12.5, 0, FRONT), (0, 12.5, RIGHT), (0, -12.5, RIGHT))):
    ba.put(f"low_rail_{k}", "base_tube.part", (x, y, 1.75), UP, ax, "middle", length=i(15.5)); ba.put(f"high_rail_{k}", "base_tube.part", (x, y, 3.75), UP, ax, "middle", length=i(19))
for k, ((cx, cy), ax) in enumerate((((11, -11), RIGHT), ((11, 11), FRONT), ((-11, 11), LEFT), ((-11, -11), BACK))): ba.put(f"swerve_{k}", "maxswerve.part", (cx, cy, 0), UP, ax)
ba.put("belly_pan", "belly_pan.part", (0, 0, 0), UP, LEFT); ba.put("battery_holder", "battery_holder.part", (0, 0, 0), UP, LEFT)
ba.put("battery", "battery.part", (-12, -4.75, 4.1), UP, FRONT)
ba.save()

# ---- Ramp: a plywood panel, an entry panel and a soft lip, on two punched tubes
ra = Asm("ramp", "RAMP", "A plywood panel under two punched 2x1 tubes. The tubes are also the note's side guides, 15 in apart")
END2 = SS - 1.75
DECK = [near(1.2), near(6.7), near(11.25), near(END2 - 1)]      # where panel screws go up through the rails
STAND_S = (T[0] - 12.5) / C + .15
h1 = [(x, s) for s in DECK for x in (-8, 8)]; hs = [(x, STAND_S) for x in (-6.25, -4.75, 4.75, 6.25)]
from shapely.geometry import box
HAND = set()
def panel(f, title, lo, hi, plain, sunk, why, hand=False):
    """A 17 in wide flat panel, drawn flat. hand: cut with a saw, so the laser's size doesn't count. Its top is Z 0, X across the robot, Y along the slope from the ramp's foot."""
    b = f"  // why: {why}\n  param thick = 0.25 inch in 0.19..0.5 inch \"Plywood\"\n  sketch plan on xy {{ board = rect(17 inch, {i(abs(hi - lo))}, center: [0, {i((lo + hi) / 2)}]) }}\n  panel = extrude(plan, thick, down: true)\n"
    if plain: b += f"  // #10 holes\n  sketch holes_plan on xy {{ dots = repeat(circle(d: 0.21 inch), at: {plist(plain)}) }}\n  screw_holes = cut(holes_plan)\n"
    if sunk: b += f"  // why: these heads sit in the note's way. Use a countersink bit\n  sinks = hole(panel.start, at: {plist(sunk)}, d: 0.21 inch, countersink_d: 0.4 inch)\n"
    part(f, title, [PLY[0], PLY[1], *(["made by saw then drill"] if hand else [PLY[2], "or made by saw then drill"])], b); HAND.update([f] if hand else []); CUTS[f] = box(0, 0, 17, abs(hi - lo))
panel("ramp_panel", "Ramp panel, 1/4 in plywood", 0, END2, h1, hs, "one big rectangle, cut and drilled by hand, so it doesn't have to fit the laser (Travis, 2027-01-02)", True)
eb, EH, LH = Q(0, 0), [(x, 1.7) for x in (-8.05, 8.05)], [(x, ENTRY - .6) for x in (-6.5, 0, 6.5)]
panel("entry_panel", "Entry panel, 1/4 in plywood", -.12, -ENTRY, [(x, -e) for x, e in EH + LH], [], "bends the note in two steps, 25 degrees here and 27 more at the ramp")
lipm = .0625
L0, L1, L2 = ENTRY - 1.1, ENTRY + .05, ENTRY + 1.15
lq = [Q(L0, 0), Q(L1, 0), (Q(L1, 0)[0] + 1.0, .2)]
part("lip", "Soft lip, 1/16 in polycarbonate", POLY, f"""  // why: drags close to the carpet and lifts the note's edge onto the plywood. It bends when it hits something
  sketch strip_plan on yz {{ strip = polygon({plist([lq[0], lq[1], lq[2], (lq[2][0] + .02, lq[2][1] + lipm), (lq[1][0] + lipm * .3, lq[1][1] + lipm), Q(L0, lipm)])}) }}
  strip = extrude(strip_plan, 15 inch, both: true)
  frame face = place(origin: {pt((0, *eb))}, z: {vec((0, math.sin(B), math.cos(B)))}, x: [1, 0, 0])
  sketch holes_plan on face {{ dots = repeat(circle(d: 0.21 inch), at: {plist(LH)}) }}
  screw_holes = cut(holes_plan)
""")
ra.own("lip")
ra.put("ramp_panel", "ramp_panel.part", (0, *P(0, -.25)), (0, S_, C), LEFT)
ra.put("entry_panel", "entry_panel.part", (0, *eb), (0, math.sin(B), math.cos(B)), LEFT)
up = (0, -C, S_); nrm = (0, S_, C); ndn = (0, -S_, -C)
ra.put("rail_right", "tube.part", X(P(RAILC, .75), 8), nrm, up, "middle", length=i(RAIL_L)); ra.put("rail_left", "tube.part", X(P(RAILC, .75), -8), nrm, up, "middle", length=i(RAIL_L))
for sd, x in (("r", 8), ("l", -8)):
    for k, s in enumerate(DECK): bolt(ra, f"deck_screw_{sd}{k}", X(P(s, -.5), x), ndn, 2.75, 2.25)
for k, (x, e) in enumerate(LH): bolt(ra, f"lip_screw_{k}", X(Q(e, lipm), x), (0, math.sin(B), math.cos(B)), .75, .25 + lipm)
# Corner block under each end of the entry panel
cb = [Q(.7, -.25), Q(2.75, -.25), Q(2.75, -.85), Q(.7, -.85)]
cy = [Q(1.0, -.55), Q(2.4, -.55)]
part("corner_block", "Corner block, printed", PRINT, f"""  // why: joins the entry panel to the side plate, with heat-set inserts because the back can't be reached
  sketch side on yz(7.7 inch) {{ block = polygon({plist(cb)}) }}
  body = extrude(side, 0.8 inch)
  // #10-32 inserts, 3/8 in long: two from the side plate, one from the panel
  side_drill = hole(body.end, at: {plist([X(q, 8.5) for q in cy])}, d: 0.246 inch, depth: 0.405 inch)
  frame top = place(origin: {pt(X(Q(1.7, -.25), 8.05))}, z: {vec((0, math.sin(B), math.cos(B)))}, x: [1, 0, 0])
  sketch top_plan on top {{ dot = circle(d: 0.246 inch) }}
  top_drill = cut(top_plan, depth: 0.405 inch)
""")
ra.own("corner_block", mirror=True)
nq = (0, math.sin(B), math.cos(B))
for sd, g_ in (("r", 1), ("l", -1)):
    for k, q in enumerate(cy): ra.put(f"block_insert_{sd}{k}", "insert.part", X(q, g_ * 8.5), (g_, 0, 0), FRONT); bolt(ra, f"block_screw_{sd}{k}", X(q, g_ * 8.75), (g_, 0, 0), .5)
    ra.put(f"panel_insert_{sd}", "insert.part", X(Q(1.7, -.25), g_ * 8.05), nq, RIGHT); bolt(ra, f"panel_screw_{sd}", X(Q(1.7, 0), g_ * 8.05), nq, .5)

# ---- Intake side plates: one design, used on both sides
RI = [(near(2.3), .75), (near(4.8), .75), (near(SF + 2.7), 1.25)]   # the last one sits clear of the 48T gear
RI = [P(s, m) for s, m in RI]
dl = math.dist(IN, FEED); td = ((FEED[0] - IN[0]) / dl, (FEED[1] - IN[1]) / dl)
ip = Polygon([Q(ENTRY - .1, -.25), Q(2.9, -.95), Q(.6, -.95), P(.6, -.25), P(SF + 1.5, -.25), *pts(hull((FEED, 1.45)))][:5])
ip = ip.union(hull((IN, .95), (FEED, 1.42), (P(1.2, .3), .5))).union(hull((FEED, 1.42), (P(SF + 1.1, .3), .5), (P(5, .3), .5))).union(hull((IN, .95), (Q(ENTRY - .35, .1), .3), (Q(1, 0), .3)))
# Gears: 10 DP and printed (Travis, 2027-01-02), because a MAXPlanetary is hard to mount on the end of a long shaft
N1, N2, GC = 12, 48, 3.02                                                      # 0.02 in over the exact 3.00, for printed teeth and hand-built plates
MM = 4.1; MS = SF - math.sqrt(GC ** 2 - (MM - 2.7465) ** 2); MOT = P(MS, MM)     # the motor sits inside the plate, above the note's path
ip = ip.union(hull((FEED, 1.42), (MOT, 1.42), (IN, .95))).union(hull((FEED, 1.42), (RI[2], .55), (P(SF + 1.1, .3), .5), (P(SF, .3), .5)))
ip = ip.buffer(.3, 5).buffer(-.3, 5); ip = Polygon(ip.exterior)
GH = ring(MOT, 1, 4, 45 - 52)                                                   # four of the SPARK Flex's tapped holes
flat("intake_plate", "Intake side plate, 1/4 in plywood", ip, [("Shaft holes", 1.125, [IN, FEED, MOT]), ("Motor screws", .201, GH), ("Rail screws", .201, RI), ("Block screws", .201, cy)],
     "one plate holds both shafts, so it sets the belt's tension. The same plate fits both sides, and only the left one uses the motor's holes")

# ---- Drive of the intake: one NEO Vortex and printed 10 DP gears, 4:1, on the feed shaft, and a belt to the front shaft
it = Asm("intake", "INTAKE AND FEED", "One NEO Vortex and printed 10 DP gears, 4:1, on the feed shaft, 5 mm HTD belt 1:1 to the front shaft")
it.plates("intake_plate", ("intake_plate", 8.5), ("intake_plate_left", -8.75))
for sd, g_ in (("r", 1), ("l", -1)):
    for k, q in enumerate(RI): bolt(it, f"rail_screw_{sd}{k}", X(q, g_ * 7.5), (-g_, 0, 0), 1.75, 1.25)
def shaft(a, k, p, x0, x1): a.put(k, "wcp_0914.part", X(p, (x0 + x1) / 2), UP, RIGHT, "middle", length=i(x1 - x0))
def stack(a, k, p, wheel, xs, ends):
    for j, x in enumerate(xs): a.put(f"{k}_wheel_{j}", wheel, X(p, x), RIGHT, FRONT)
    for j in range(len(xs) - 1): a.put(f"{k}_spacer_{j}", "spacer.part", X(p, (xs[j] + xs[j + 1]) / 2), RIGHT, FRONT, length=i(xs[j + 1] - xs[j] - 1))
    for j, (x0, x1) in enumerate(ends): a.put(f"{k}_end_spacer_{j}", "spacer.part", X(p, (x0 + x1) / 2), RIGHT, FRONT, length=i(x1 - x0))
FL = .0625                                                                     # bearing flange, on the inside of the plate
def bearing(a, k, p, g_):
    """Flange inside the plate, barrel in the plywood, then a collar inside."""
    a.put(f"{k}_bearing", "wcp_0785.asm", X(p, g_ * (8.5 - FL + .15625)), (-g_, 0, 0) if BEAR_UP else (g_, 0, 0), FRONT, "middle")
    a.put(f"{k}_collar", "am_1526.asm", X(p, g_ * (8.5 - FL - .25)), RIGHT, FRONT, "middle")
BEAR_UP = True
W5, W4 = (-6, -3, 0, 3, 6), (-4.5, -1.5, 1.5, 4.5); CI = 8.5 - FL - .5
PT, HUB = 18, .12; PW = 14.3 / 25.4 + HUB                                      # teeth, and how far a pulley stands off the plate
for k, p in (("front", IN), ("feed", FEED)):
    bearing(it, k + "_right", p, 1)
    stack(it, k, p, "wheel_3in.part", W5, [(6.5, CI), (-CI, -6.5)])
    it.put(f"{k}_pulley", "pulley_18t.part", X(p, 8.75 + PW), LEFT, FRONT); it.put(f"{k}_outer_collar", "am_1526.asm", X(p, 8.75 + PW + .25), RIGHT, FRONT, "middle")
bearing(it, "front_left", IN, -1); bearing(it, "feed_left", FEED, -1)
shaft(it, "front_shaft", IN, -9.3, 9.95); shaft(it, "feed_shaft", FEED, -10.05, 9.95)
# Belt, not chain, because it turns all the time (Travis, 2027-01-02). 130T on 18T pulleys wants 11.024 in between shafts.
# The plate has them 0.02 in closer, which is the course's allowance for intake rollers, so nothing has to tighten it
BELT = 130; BC = (BELT - PT) * 5 / 2 / 25.4; assert .01 <= BC - dl <= .025, (BC, dl)
RO = (PT * 5 / math.pi - 1.143) / 2                                            # tooth tips, mm
from shapely.ops import unary_union
teeth = Point(0, 0).buffer(RO, 32).difference(unary_union([Point((RO - .5) * math.cos(2 * math.pi * k / PT), (RO - .5) * math.sin(2 * math.pi * k / PT)).buffer(1.65, 8) for k in range(PT)])).buffer(-.3, 4).buffer(.3, 4)
part("pulley_18t", "Belt pulley, 18T 5 mm HTD, printed", PRINT, f"""  // why: printed with its flanges and its spacer in one piece. The upper flange slopes, so it prints without supports
  sketch teeth_plan on xy {{ teeth = polygon([{", ".join(f"[{x:.3f} mm, {y:.3f} mm]" for x, y in pts(teeth))}]) }}
  teeth = extrude(teeth_plan, 13 mm)
  sketch lower_plan on xy {{ rim = circle(r: 16.25 mm) }}
  lower_flange = extrude(lower_plan, 1.2 mm)
  sketch upper_plan on xz {{ half = polygon([[0, 11 mm], [{RO + .15:.3f} mm, 11 mm], [16.25 mm, {11 + 16.1 - RO:.3f} mm], [16.25 mm, 14.3 mm], [9.525 mm, 14.3 mm], [9.525 mm, {14.3 + HUB * 25.4:.3f} mm], [0, {14.3 + HUB * 25.4:.3f} mm]]) }}
  // The sloped flange, and the hub that keeps it off the plate
  upper_flange = revolve(upper_plan, axis: y)
  sketch bore_plan on xy {{ hex = ngon(6, across: 0.52 inch) }}
  bore = cut(bore_plan)
""")
write("belt.part", f"""partdown 3
part "Belt, 5 mm HTD, {BELT}T, 9 mm wide" {{
  // rough: a smooth band. Teeth are not drawn
  bought
  designation "5 mm HTD belt, {BELT} teeth (650 mm), 9 mm wide"
  color "#1d1e20"
  mass 25 g
  sketch run on yz {{
    outer = slot(from: [0, 0], to: [{i(dl)}, 0], width: {2 * RO + 3.48:.3f} mm)
    inner = slot(from: [0, 0], to: [{i(dl)}, 0], width: {2 * RO + .02:.3f} mm)
    outline = outer - inner
  }}
  band = extrude(run, 9 mm, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
it.put("belt", "belt.part", X(IN, 8.75 + PW - 6.1 / 25.4), (0, -td[1], td[0]), RIGHT)
# Gears, outside the left plate. The motor is inside it, so its shaft is short and has a bearing right beside the pinion
GX = -9.0; tg = math.degrees(math.atan2(FEED[1] - MOT[1], FEED[0] - MOT[0]))
def gear(f, title, teeth, shift, turn, hub, why, holes=""):
    part(f, title, PRINT, f"""  // why: {why}
  sketch teeth_plan on xy {{ teeth = gear({teeth}, module: 2.54 mm, shift: {shift}, backlash: 0.2 mm, turn: {turn:.4f} deg) - ngon(6, across: 0.52 inch){holes} }}
  teeth = extrude(teeth_plan, 0.5 inch)
  // why: the hub runs on the bearing's inner ring and keeps the teeth off the screw heads
  sketch hub_plan on xy(0.5 inch) {{ hub = circle(d: 0.75 inch) - ngon(6, across: 0.52 inch) }}
  hub = extrude(hub_plan, {i(hub)})
""")
gear("gear_12t", "Pinion, 12T 10 DP, printed", N1, .3, 0, .1875, "small, for 4:1 in one step")
gear("gear_48t", "Gear, 48T 10 DP, printed", N2, -.3, 180 - 180 / N2 + tg * (1 + N1 / N2), .25, "on the feed shaft's own bearing, so nothing hangs on the shaft's end", " - spin(circle(d: 0.9 inch, center: [1.45 inch, 0]), count: 6)")
# Both with Z to the right and X to the front, so the teeth mesh as drawn
it.put("gear_pinion", "gear_12t.part", X(MOT, GX - .5), RIGHT, FRONT); it.put("gear_big", "gear_48t.part", X(FEED, GX - .5), RIGHT, FRONT)
it.put("feed_gear_collar", "am_1526.asm", X(FEED, GX - .76), RIGHT, FRONT, "middle"); it.put("pinion_collar", "am_1526.asm", X(MOT, GX - .76), RIGHT, FRONT, "middle")
it.put("pinion_bearing", "wcp_0785.asm", X(MOT, -(8.75 + FL - .15625)), LEFT if BEAR_UP else RIGHT, FRONT, "middle")   # flange outside, because the motor covers the inside
dwn = (0, math.cos(math.radians(-52)), math.sin(math.radians(-52)))             # the connector side, away from the feed wheels
for w, f in (("motor", "vortex.part"), ("controller", "spark_flex.part")): it.put(f"intake_{w}", f, X(MOT, -8.5), RIGHT, dwn)
for k, q in enumerate(GH): bolt(it, f"motor_screw_{k}", X(q, -8.75), LEFT, .5)
shaft(it, "pinion_shaft", MOT, -10.15, -4.7); it.put("motor_back_collar", "am_1526.asm", X(MOT, -5.05), RIGHT, FRONT, "middle")
it.save()

# ---- Shooter: two motors straight on two shafts
TIE = P(SS - 3.35, 4.1); RS = [P(s, .75) for s in (near(SS - 3.1), near(SS - 1.1), near(SS + .9))]
BEAM_Z = 4.75 + 7.5 + .4; BEAM_T = BEAM_Z + 1.5; PU = SK["post_r"]["u"]
BK = [(2.4, BEAM_T + .95), (4.1, BEAM_T + .95)]
sp = hull((TOP, 1.42), (TIE, .9), (RS[0], .5), (BOT, 1.42)).union(hull((BOT, 1.42), (BK[0], .45), (BK[1], .45), (RS[0], .5))).union(hull((BOT, 1.42), (TOP, 1.42), (RS[2], .5)))
sp = sp.intersection(Polygon([(-20, BEAM_T + .05), (40, BEAM_T + .05), (40, 60), (-20, 60)])); sp = Polygon(sp.buffer(.3, 5).buffer(-.3, 5).exterior)
ty = [(TIE[0] - .4 * C, TIE[1] + .4 * S_), (TIE[0] + .4 * C, TIE[1] - .4 * S_)]
flat("shooter_plate", "Shooter side plate, 1/4 in plywood", sp, [("Shaft holes", 1.125, [TOP, BOT]), ("Motor screws", .201, ring(TOP, 1, 4, 52) + ring(BOT, 1, 4, 52)), ("Rail screws", .201, RS), ("Beam screws", .201, BK), ("Tie screws", .2, ty)],
     "one design for both sides. Each shaft has its motor on one side and a bearing on the other")
sh = Asm("shooter", "SHOOTER", "Two NEO Vortexes, each with its roller shaft running straight into the motor's hex bore. Top motor on the left, bottom motor on the right")
sh.plates("shooter_plate", ("shooter_plate", 8.5), ("shooter_plate_left", -8.75))
part("tie", "Cross tie, 2x2 lumber", LUMBER, f"""  // why: keeps the tops of the shooter plates apart. Cut it to the width of a ramp panel
  frame end = place(origin: {pt(X(TIE, 0))}, z: [1, 0, 0], x: {vec((0, -C, S_))})
  sketch section on end {{ square = rect(1.5 inch, 1.5 inch) }}
  stick = extrude(section, 17 inch, both: true)
""")
sh.own("tie")
for sd, g_ in (("r", 1), ("l", -1)):
    for k, q in enumerate(RS): bolt(sh, f"plate_screw_{sd}{k}", X(q, g_ * 7.5), (-g_, 0, 0), 1.75, 1.25)
    for k, q in enumerate(ty): bolt(sh, f"tie_screw_{sd}{k}", X(q, g_ * 8.75), (g_, 0, 0), 2, kind="wood_screw.part")
for k, p, g_ in (("top", TOP, -1), ("bottom", BOT, 1)):                        # g_: the motor's side
    bearing(sh, k, p, -g_)
    up7 = (0, math.cos(math.radians(97)), math.sin(math.radians(97)))           # turned 7 degrees, so its tapped holes meet the plate's
    for w, f in (("motor", "vortex.part"), ("controller", "spark_flex.part")): sh.put(f"{k}_{w}", f, X(p, g_ * 8.75), (g_, 0, 0), up7)
    for j, q in enumerate(ring(p, 1, 4, 52)): bolt(sh, f"{k}_motor_screw_{j}", X(q, g_ * 8.5), (-g_, 0, 0), .5)
    # why: the shaft slides through the plate into the motor, so its length can be off by 1/2 in. Two collars at the bearing keep it from sliding out
    a, b = sorted((g_ * 10.5, -g_ * 9.45)); shaft(sh, f"{k}_shaft", p, a, b)
    sh.put(f"{k}_outer_collar", "am_1526.asm", X(p, -g_ * 9.07), RIGHT, FRONT, "middle"); sh.put(f"{k}_motor_collar", "am_1526.asm", X(p, g_ * (8.5 - FL - .25)), RIGHT, FRONT, "middle")
    stack(sh, k, p, "wheel_4in.part", W4, [(-CI, -5), (5, CI)])
sh.save(); ra.save()

# ---- Legs: posts on the side rails, a 2x4 across, gussets, and two printed stands that set the angle
le = Asm("legs", "LEGS", "Two punched posts, one 2x4 and four plywood gussets hold up the shooter. Two printed stands set the ramp's angle")
for sd, g_ in (("right", 1), ("left", -1)): le.put(f"post_{sd}", "tube.part", (g_ * 12.5, PU, 4.75 + 3.75), FRONT, UP, "middle", length=i(7.5))
part("beam", "Cross beam, 2x4 lumber", LUMBER, f"""  // why: a 2x4 is really 1.5 x 3.5 in. It lies flat on the posts
  sketch section on yz {{ board = rect(3.5 inch, 1.5 inch, center: {pt((PU, BEAM_Z + .75))}) }}
  board = extrude(section, 26 inch, both: true)
""")
le.own("beam")
GR = [(PU + d, 3.75) for d in (-3, 0, 3.5)]; GP = [(PU, z) for z in (6.5, 9.0, 11.0)]
gs = hull((GR[0], .5), (GR[2], .4), (GR[2], .7)).union(hull((GR[0], .6), (GP[2], .6), (GR[2], .6))); gs = Polygon(gs.intersection(box(PU - 3.6, 3.0, PU + 3.95, 20)).exterior)
flat("gusset", "Post gusset, 1/4 in plywood", gs, [("Rail screws", .201, GR), ("Post screws", .201, GP)], "four alike, one on each face of a post. They replace the sketch's 1x2 braces, which had nothing to bolt to")
le.plates("gusset", ("gusset", 13), ("gusset_left", -13.25), ("gusset_in_r", 11.75), ("gusset_in_l", -12))
for sd, g_ in (("r", 1), ("l", -1)):
    for k, q in enumerate(GR + GP): bolt(le, f"gusset_screw_{sd}{k}", X(q, g_ * 13.25), (g_, 0, 0), 2, 1.5)
pz = 12.25
part("post_cap", "Post cap, printed", PRINT, f"""  // why: plugs into the post and holds the 2x4 with two wood screws from below
  sketch plug_plan on xy({i(pz)}) {{ plug = rect(0.85 inch, 1.85 inch, center: {pt((12.5, PU))}, corner: 0.1 inch) }}
  plug = extrude(plug_plan, 1.7 inch, down: true)
  sketch top_plan on xy({i(pz)}) {{ top = rect(1 inch, 3.5 inch, center: {pt((12.5, PU))}, corner: 0.15 inch) }}
  cap = extrude(top_plan, 0.4 inch)
  // Wood screws up into the beam
  wood_holes = hole(cap.top, at: {plist([(12.5, PU - 1.37), (12.5, PU + 1.37)])}, d: 0.2 inch)
  // The gussets' top screw goes through here too
  sketch cross_plan on yz {{ dot = circle(d: 0.21 inch, center: {pt((PU, 11.0))}) }}
  cross_hole = cut(cross_plan)
""")
le.own("post_cap", mirror=True)
part("beam_bracket", "Beam bracket, printed", PRINT, f"""  // why: slots let the plate settle up or down 1/4 in, so the 2x4 and posts need no exact height
  sketch section on xz({i(-1.7)}) {{ ell = polygon({plist([(8.75, BEAM_T), (10.35, BEAM_T), (10.35, BEAM_T + .3), (9.1, BEAM_T + .35), (9.1, BEAM_T + 1.5), (8.75, BEAM_T + 1.5)])}) }}
  body = extrude(section, 3.1 inch, down: true)
  // Wood screws into the beam
  sketch foot_plan on xy({i(BEAM_T + 1)}) {{ dots = repeat(circle(d: 0.2 inch), at: {plist([(9.85, 2.4), (9.85, 4.1)])}) }}
  foot_holes = cut(foot_plan, depth: 1.2 inch)
  // Slots to the side plate
  sketch slot_plan on yz {{ a = slot(from: {pt((BK[0][0], BK[0][1] - .25))}, to: {pt((BK[0][0], BK[0][1] + .25))}, width: 0.21 inch)
    b = slot(from: {pt((BK[1][0], BK[1][1] - .25))}, to: {pt((BK[1][0], BK[1][1] + .25))}, width: 0.21 inch) }}
  slots = cut(slot_plan)
""")
le.own("beam_bracket", mirror=True)
# Stand: a wedge on the front rail, bolted through the rail from its outer face
und = lambda y, m=-.5: P(0, m)[1] + (P(0, m)[0] - y) * math.tan(A)
st = [(12, 4.75), (13, 4.75), (13, 3.2), (13.35, 3.2), (13.35, und(13.35)), (12, und(12))]
part("stand", "Ramp stand, printed", PRINT, f"""  // why: its top sets the ramp to 52 degrees. To try another angle, print another pair
  sketch side on yz(4 inch) {{ wedge = polygon({plist(st)}) }}
  body = extrude(side, 3 inch)
  // Window, to save print time
  sketch window_plan on yz(4 inch) {{ gap = polygon({plist([(12.3, 5.35), (13.0, 5.35), (13.0, und(13.0) - .75), (12.3, und(12.3) - .75)])}) }}
  window = cut(window_plan)
  // Two screws through the frame rail
  sketch rail_plan on xz {{ dots = repeat(circle(d: 0.21 inch), at: {plist([(4.5, 3.75), (6.5, 3.75)])}) }}
  rail_holes = cut(rail_plan)
  // #10-32 inserts for the ramp panel
  frame top = place(origin: {pt((0, *P(STAND_S, -.5)))}, z: {vec(nrm)}, x: [-1, 0, 0])
  sketch insert_plan on top {{ dots = repeat(circle(d: 0.246 inch), at: {plist([(-4.75, 0), (-6.25, 0)])}) }}
  insert_drill = cut(insert_plan, depth: 0.405 inch)
""")
le.own("stand", mirror=True)
for sd, g_ in (("r", 1), ("l", -1)):
    for k, d in enumerate((-1.37, 1.37)): bolt(le, f"cap_wood_{sd}{k}", (g_ * 12.5, PU + d, pz), DOWN, 1.5, kind="wood_screw.part")
    for k, y in enumerate((2.4, 4.1)): bolt(le, f"bracket_wood_{sd}{k}", (g_ * 9.85, y, BEAM_T + .3), UP, 1.25, kind="wood_screw.part")
    for k, q in enumerate(BK): bolt(le, f"bracket_screw_{sd}{k}", X(q, g_ * 8.5), (-g_, 0, 0), 1, .6)
    for k, x in enumerate((4.5, 6.5)): bolt(le, f"stand_screw_{sd}{k}", (g_ * x, 13.35, 3.75), FRONT, 1.75, 1.35)
    for k, x in enumerate((4.75, 6.25)): le.put(f"stand_insert_{sd}{k}", "insert.part", X(P(STAND_S, -.5), g_ * x), nrm, RIGHT); bolt(le, f"stand_panel_screw_{sd}{k}", X(P(STAND_S, -.25), g_ * x), nrm, .5, kind="flat_screw.part")
le.save()

# ---- The note, and the whole robot
write("note.part", """partdown 3
part "Note, 14 in foam ring" {
  // The game piece, for looking only. It can be hidden
  bought
  designation ""
  color "#f08020"
  mass 235 g
  sketch half on xz { dot = circle(d: 2 inch, center: [6 inch, 0]) }
  ring = revolve(half, axis: y)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
NS = SF - .5
ns = [f'  use note = part("note.part")', f"  // The note, held between the feed wheels and the shooter. why: it stops here until the shooter is up to speed\n  frame note_at = place(origin: {pt((0, *P(SF + 1.6, 1)))}, z: {vec(nrm)}, x: [1, 0, 0])\n  joint note_seat = fixed(note_at, note.seat, same_way: true)"]
write("main.asm", "partdown 3\n// Crescendo alpha robot, on the team's 2025 drive base. +Y is the intake end, and Z 0 is the carpet. Numbers come from the approved sketch\nassembly \"Crescendo alpha robot\" {\n" + "\n".join(f"  use {k} = assembly(\"{k}.asm\")\n  joint {k}_seat = fixed(world, {k}.world, same_way: true)" for k in ("drive_base", "ramp", "intake", "shooter", "legs")) + "\n" + "\n".join(ns) + "\n}")
bad = []
for k, s in CUTS.items():
    r = rect_of(s); print(f"{k:18} {r}"); bad += [k] if r is None and k not in HAND else []
print("TOO BIG FOR THE LASER:", bad or "none"); print("belt centers", round(dl, 3), "exact", round(BC, 3))
json.dump([[a, b, c] for (a, b), c in sorted(SCREWS.items())], sys.stdout); print()
