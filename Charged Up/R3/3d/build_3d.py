"""Writes the 3D Builds source files of the 2023 robot, from the numbers in ../sketch.py.

Run:  python build_3d.py FOLDER     (FOLDER is the design's project folder, with the drivetrain and bought parts in it)

Every custom part is drawn where it sits on the robot, with the lift down, the claw level and the intake on the floor.
Axes: X across the robot, +Y to the front, Z up from the carpet, in inches. Points in this file are (Y, Z) like the sketch's (X, Z).
"""
import contextlib, io, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
S = {"__file__": os.path.join(HERE, "..", "sketch.py")}
_src = open(S["__file__"]).read().replace("json.dump(", "(lambda *a, **k: None)(")
_src = _src.replace('open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "charged-up-r3.json"), "w")', "None")
with contextlib.redirect_stdout(io.StringIO()): exec(_src, S)
g = lambda k: S[k]
P, c, s = g("P"), g("c"), g("s")
SLOPE, START, TRAVEL, PIVOT, CP, CTILT = g("SLOPE"), g("START"), g("TRAVEL"), g("PIVOT"), g("CP"), g("CTILT")
half, CUBE_ROLLER, JACK, jw, TIP, h, along, CU, SCOOP = g("half"), g("CUBE_ROLLER"), g("JACK"), g("jw"), g("TIP"), g("h"), g("along"), g("CU"), g("SCOOP")
uv = lambda k: (P[k]["u"], P[k]["v"])
lift = lambda a, p: (START[0] + a * c - p * s, START[1] + a * s + p * c)      # along the rail, square to it
RIGHT, UP, N, AL = "[1, 0, 0]", "[0, 0, 1]", f"[0, {-s:.6f}, {c:.6f}]", f"[0, {c:.6f}, {s:.6f}]"

n = lambda v: f"{round(v, 4) + 0:g}"
i = lambda v: f"{n(v)} inch"
pt = lambda q: f"[{', '.join(i(v) for v in q)}]"
ALU = ['material "6061-T6"', 'color "#c9cdd2"', "made by laser then drill", 'or made by waterjet then drill']
ALU4 = ['material "7075-T6"', 'color "#c9cdd2"', "made by waterjet then drill", 'or made by cnc_router then drill, material "6061-T6"']
POLY = ['material "Polycarbonate" (density: 1200 kg/m3, modulus: 2.35 GPa, yield: 62 MPa)', 'color "#5d666e"', "made by cnc_router", "or made by laser"]
PRINT = ['material "PA-CF nylon" (density: 1150 kg/m3)', 'color "#24272c"', "made by print", 'or made by machine, material "6061-T6"']
# The middle of the MAXSpline shaft's wall, measured from its CAD file every 5 degrees
SPLINE_CORE = [(0.5271, 0.0), (0.5239, 0.0458), (0.5204, 0.0918), (0.5325, 0.1427), (0.5745, 0.2091), (0.5893, 0.2748), (0.5608, 0.3238), (0.532, 0.3725), (0.4655, 0.3906), (0.3897, 0.3897), (0.3402, 0.4054), (0.3017, 0.4309), (0.2617, 0.4532), (0.2216, 0.4753), (0.1815, 0.4986), (0.1424, 0.5313), (0.1063, 0.6031), (0.0568, 0.6493), (0.0, 0.6493), (-0.0567, 0.6476), (-0.1047, 0.5937), (-0.1422, 0.5306), (-0.1813, 0.498), (-0.2216, 0.4753), (-0.2617, 0.4532), (-0.3017, 0.4309), (-0.3417, 0.4072), (-0.387, 0.387), (-0.4657, 0.3908), (-0.5335, 0.3735), (-0.5639, 0.3256), (-0.5897, 0.275), (-0.5662, 0.2061), (-0.5267, 0.1411), (-0.5227, 0.0922), (-0.5239, 0.0458), (-0.5271, 0.0), (-0.5239, -0.0458), (-0.5227, -0.0922), (-0.5267, -0.1411), (-0.5662, -0.2061), (-0.5897, -0.275), (-0.5639, -0.3256), (-0.5335, -0.3735), (-0.4657, -0.3908), (-0.387, -0.387), (-0.3417, -0.4072), (-0.3017, -0.4309), (-0.2617, -0.4532), (-0.2216, -0.4753), (-0.1813, -0.498), (-0.1422, -0.5306), (-0.1047, -0.5937), (-0.0567, -0.6476), (0.0, -0.6493), (0.0568, -0.6493), (0.1063, -0.6031), (0.1424, -0.5313), (0.1815, -0.4986), (0.2216, -0.4753), (0.2617, -0.4532), (0.3017, -0.4309), (0.3402, -0.4054), (0.3897, -0.3897), (0.4655, -0.3906), (0.532, -0.3725), (0.5608, -0.3238), (0.5893, -0.2748), (0.5745, -0.2091), (0.5325, -0.1427), (0.5204, -0.0918), (0.5239, -0.0458)]
def write(name, text):
    with open(os.path.join(OUT, name + ".txt"), "w") as f: f.write(text.rstrip() + "\n")
def part(name, title, how, body, seat=True):
    write(name + ".part", "partdown 3\npart \"%s\" {\n  %s\n%s\n%s}" % (title, "\n  ".join(how), body, "  // Drawn in place, so it seats on the assembly's origin\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n" if seat else ""))
SLOT = 1.5                                                                         # clears the 1.375 MAXSpline shaft
collar_holes = lambda q: [((q[0] + y, q[1] + z), .201, "collar screws") for z in (-1, 1) for y in (-.5, 0, .5)]   # REV-21-2581 pattern
def plate(name, title, how, pts, x0, x1, rounds=(), holes=(), spline=(), slot=None, corner=.35, why="", extra=""):
    """A flat plate in the side plane from x0 to x1. rounds: (point, radius). holes: (point, diameter, what). slot: a shaft center to open toward the back."""
    b = f"  param thick = {i(abs(x1 - x0))} in 0.06..0.5 inch \"Thickness\"\n" + (f"  // {why}\n" if why else "  // The outline from the 2D sketch\n")
    b += f"  sketch outline_plan on yz({i(min(x0, x1))}) {{\n    body = polygon([{', '.join(pt(q) for q in pts)}], corner: {i(corner)})\n"
    for k, (q, r) in enumerate(rounds): b += f"    eye_{k} = circle(r: {i(r)}, center: {pt(q)})\n"
    b += "    outline = body" + "".join(f" + eye_{k}" for k in range(len(rounds))) + "\n  }\n  plate = extrude(outline_plan, thick)\n"
    kinds = {}
    for q, d, what in holes: kinds.setdefault((what, d), []).append(q)
    for k, ((what, d), qs) in enumerate(kinds.items()):
        key = what.lower().replace(" ", "_").replace("-", "_")
        b += f"  // {what[0].upper() + what[1:].replace('_', ' ')}\n  sketch {key}_plan on yz {{ dots = repeat(circle(d: {i(d)}), at: [{', '.join(pt(q) for q in qs)}]) }}\n  {key} = cut({key}_plan)\n"
    if slot: b += f"  // Open at the back, so the plate slides forward off the shaft once its collar screws are out\n  sketch back_slot_plan on yz {{ gap = polygon([{pt((slot[0] - 3, slot[1] - SLOT / 2))}, {pt((slot[0], slot[1] - SLOT / 2))}, {pt((slot[0], slot[1] + SLOT / 2))}, {pt((slot[0] - 3, slot[1] + SLOT / 2))}]) }}\n  back_slot = cut(back_slot_plan)\n"
    for k, q in enumerate(spline):
        b += f"  // MAXSpline bore, cut with the shaft's own file and 0.1 mm of room\n  spline_bore_{k} = cut(import: \"maxspline.step\", origin: place(origin: [{i(q[0])}, 14.375 inch, {i(-q[1])}], z: [0, 0, 1], x: [0, 1, 0]), gap: 0.1 mm)\n"
        b += f"  // The shaft is a tube, so this also takes out the core that its file leaves behind\n  sketch spline_core_{k}_plan on yz {{ core = polygon([{', '.join(pt((q[0] + y, q[1] + z)) for y, z in SPLINE_CORE)}]) }}\n  spline_core_{k} = cut(spline_core_{k}_plan)\n"
    part(name, title, how, b + extra)
def prism(name, title, how, pts, x0, x1, holes=(), corner=.0, param="Width", extra=""):
    b = f"  param width = {i(x1 - x0)} in 0.1..30 inch \"{param}\"\n  // One outline, pushed through its width\n  sketch side on yz({i(x0)}) {{ outline = polygon([{', '.join(pt(q) for q in pts)}]" + (f", corner: {i(corner)}" if corner else "") + ") }\n  body = extrude(side, width)\n"
    for k, (q, d) in enumerate(holes): b += f"  // Bore {k + 1}\n  sketch bore_{k}_plan on yz {{ dot = circle(d: {i(d)}, center: {pt(q)}) }}\n  bore_{k} = cut(bore_{k}_plan)\n"
    part(name, title, how, b + extra)

class Asm:
    def __init__(self, name, title, note):
        self.name, self.title, self.note = name, title, note
        self.rows = ["  // why: a mirrored part has its X turned around, so its seat needs the same\n  frame mirrored = place(origin: [0, 0, 0], z: [0, 0, 1], x: [-1, 0, 0])"]
    def own(self, *names, mirror=False):
        """Parts drawn in place. mirror adds the other side."""
        for k in names:
            self.rows.append(f"  use {k} = part(\"{k}.part\")\n  joint {k}_seat = fixed(world, {k}.seat, same_way: true)")
            if mirror: self.rows.append(f"  use {k}_left = part(\"{k}.part\", mirror: yz)\n  joint {k}_left_seat = fixed(mirrored, {k}_left.seat, same_way: true)")
    def put(self, k, file, at, z=UP, x=RIGHT, frame="seat", same=True, **par):
        kind = "assembly" if file.endswith(".asm") or file.endswith(".step") else "part"
        args = "".join(f", {a}: {b}" for a, b in par.items())
        self.rows.append(f"  use {k} = {kind}(\"{file}\"{args})\n  frame {k}_at = place(origin: {pt(at)}, z: {z}, x: {x})\n  joint {k}_seat = fixed({k}_at, {k}.{frame}{', same_way: true' if same else ''})")
    def line(self, t): self.rows.append("  " + t)
    def save(self): write(self.name + ".asm", f"partdown 3\n// {self.note}\nassembly \"{self.title}\" {{\n" + "\n".join(self.rows) + "\n}")

# ---- Parts used in several places
def stock(name, title, step, axis, extra=""):
    pass
write("maxspline.part", f"""partdown 3
part "MAXSpline shaft (REV-21-2520)" {{
  // The team's own part from the owned parts library, cut to length. X runs along it
  bought
  material "6061-T6"
  color "#3a3d42"
  param length = 19.2 inch in 1..28.75 inch "Cut length"
  stock = import("maxspline.step", origin: place(origin: [0, 14.375 inch, 0], z: [0, 0, 1], x: [0, 1, 0]))
  end_a = split(by: yz(length / 2), half: 0)
  end_b = split(by: yz(-length / 2), half: 1)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
for nm, title, col, mass in (("wheel_3in", "Compliant wheel, 3 x 1 in (AndyMark am-3946)", "#2e7d46", "90 g"), ("bearing_1375", "Flanged bearing, 1/2 in rounded hex", "#8d9298", "24 g"), ("battery", "Robot battery, 12 V", "#26282c", "6.05 kg")):
    write(nm + ".part", f"""partdown 3
part "{title}" {{
  // The team's own part from the owned parts library
  bought
  color "{col}"
  mass {mass}
  body = import("{nm}.step")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
write("x60.part", """partdown 3
part "Kraken X60 motor (WCP-0940)" {
  // The drivetrain's own file. The origin is the front face, and Z points out along the shaft
  bought
  color "#404040"
  mass 544 g
  motor = import("kraken_x60.step")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("gearbox.part", """partdown 3
part "STAND-IN - MAXPlanetary, two stages" {
  // rough: outside size only, from REV's input stage and two cartridges. The ratio is in the assembly
  bought
  color "#33363b"
  mass 560 g
  param length = 2.68 inch in 2..4 inch "Motor face to output face"
  param shaft = 0.75 inch in 0.25..2 inch "Output shaft past the face"
  // Housing, 2.44 x 2 in
  sketch housing_plan on xy { outline = rect(2.44 inch, 2 inch, corner: 0.2 inch) }
  housing = extrude(housing_plan, length)
  // Room for the motor's shaft
  sketch shaft_room_plan on xy(1.6 inch) { round = circle(d: 0.9 inch) }
  shaft_room = cut(shaft_room_plan, depth: 1.6 inch)
  // Four tapped holes in the front face
  sketch tapped_plan on xy(length) { dots = repeat(circle(d: 0.196 inch), at: [[0.7071 inch, 0.7071 inch], [-0.7071 inch, 0.7071 inch], [-0.7071 inch, -0.7071 inch], [0.7071 inch, -0.7071 inch]]) }
  tapped = cut(tapped_plan, depth: 0.5 inch)
  // 1/2 in hex output
  sketch output_plan on xy(length) { hex = ngon(6, across: 0.5 inch) }
  output = extrude(output_plan, shaft)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame output_face = place(origin: [0, 0, length], z: [0, 0, 1], x: [1, 0, 0])
}""")
def loop(name, title, mat, color, made, width, thick):
    write(name + ".part", f"""partdown 3
part "{title}" {{
  // rough: a smooth loop. The teeth and links are left out
  {mat}
  color "{color}"
  {made}
  param a = 1.25 inch in 0.3..8 inch "Pitch diameter at the origin"
  param b = 1.25 inch in 0.3..8 inch "Pitch diameter at the other end"
  param centers = 6 inch in 1..40 inch "Center distance"
  param width = {width} in 0.1..1 inch "Width"
  let t = {thick}
  // Runs around two circles on the YZ plane, from the origin along +Y
  sketch run on yz {{
    outer = slot(from: [0, 0], to: [centers, 0], width: a + t, end_width: b + t)
    inner = slot(from: [0, 0], to: [centers, 0], width: a - t, end_width: b - t)
    outline = outer - inner
  }}
  belt = extrude(run, width, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
loop("belt", "Timing belt, 5 mm HTD, 9 mm wide", 'material "Neoprene" (density: 1250 kg/m3)', "#17181a", "bought", "9 mm", "0.12 inch")
loop("rope", "4 mm Dyneema rope (TTB-0056)", 'material "Dyneema" (density: 700 kg/m3)', "#d8d2b8", "bought", "4 mm", "4 mm")
loop("chain", "#25 roller chain", 'material "Chain steel, with its gaps" (density: 3900 kg/m3)', "#7b7f85", "bought", "0.3 inch", "0.2 inch")
write("pulley.part", """partdown 3
part "Printed pulley, 5 mm HTD" {
  // rough: a smooth rim at the belt's inner size. Cut the real teeth before printing
  material "PA-CF nylon" (density: 1150 kg/m3)
  color "#24272c"
  made by print
  or made by machine, material "6061-T6"
  param teeth: count = 20 in 14..48 "Teeth"
  param width = 9.2 mm in 9..16 mm "Belt width"
  param bore = 0.55 inch in 0.3..1.5 inch "Hole for the shaft"
  let pitch = teeth * 5 mm / pi
  // Rim under the belt
  sketch rim_plan on yz { ring = circle(d: pitch - 0.125 inch) - circle(d: bore) }
  rim = extrude(rim_plan, width, both: true)
  // Flanges that keep the belt on
  sketch flange_plan on yz(width / 2) { ring = circle(d: pitch + 0.14 inch) - circle(d: bore) }
  flange_a = extrude(flange_plan, 0.05 inch)
  sketch flange_b_plan on yz(-width / 2 - 0.05 inch) { ring = circle(d: pitch + 0.14 inch) - circle(d: bore) }
  flange_b = extrude(flange_b_plan, 0.05 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("nut_strip.part", """partdown 3
part "Nut strip, 1/2 in square, tapped #10-32 (WCP-0336)" {
  // WCP's own file, cut to length. X runs along it. Holes along Y sit at its middle and every 1/2 in, and holes along Z halfway between them
  material "6061-T6"
  color "#b9bec4"
  bought
  or made by saw
  param length = 2 inch in 0.5..6 inch "Cut length"
  strip = import("nut_strip.step")
  end_a = split(by: yz(length / 2), half: 0)
  end_b = split(by: yz(-length / 2), half: 1)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
TUBE = """partdown 3
part "Box tube with #10 hole grid, 1/16 in wall" {
  // WCP's pre-drilled tube, 2 x 1 (WCP-0895) or 1 x 1 (WCP-0924), drawn so that it can be cut to any length. X runs along it, Z is its taller side
  material "6061-T6"
  color "#c9cdd2"
  bought
  or made by saw then drill
  param length = 31 inch in 1.5..47 inch "Cut length"
  param tall = 2 inch in 1..2 inch "Taller side"
  param wall = 0.0625 inch in 0.03..0.125 inch "Wall"
  param axles: count = 0 in 0..1 "Axle holes: 0 is off, 1 is on"
  param axle_a = -14 inch in -23..23 inch "First axle from the middle"
  param axle_b = 14 inch in -23..23 inch "Second axle from the middle"
  param end_gap = 0.4 inch in 0.3..1 inch "Least room for holes at both ends together"
  let holes = floor((length - end_gap) / 0.5 inch) + 1
  let rows = round(tall / 1 inch) * 2 - 1
  let reach = (holes - 1) * 0.25 inch
  // Hollow section
  sketch section on yz { outline = rect(1 inch, tall) - rect(1 inch - 2 * wall, tall - 2 * wall) }
  tube = extrude(section, length, both: true)
  // Half-inch grid through the taller faces
  sketch side_grid on xz { dots = repeat(circle(d: 0.196 inch), at: grid(center: [0, 0], count: [holes, rows], step: [0.5 inch, 0.5 inch])) }
  side_holes = cut(side_grid)
  // One row through the 1 in faces
  sketch top_grid on xy { dots = repeat(circle(d: 0.196 inch), at: row(from: [-reach, 0], to: [reach, 0], count: holes)) }
  top_holes = cut(top_grid)
  // Holes for the chain pulleys' axles. With axles off they stay as small as the grid
  sketch axle_plan on xz { dots = repeat(circle(d: 0.19 inch + axles * 0.37 inch), at: [[axle_a * axles, 0], [axle_b * axles, 0]]) }
  axle_holes = cut(axle_plan)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}"""
write("tube.part", TUBE)
def drilled(name, title, plane, pts, d=.201):
    """The same tube with holes of its own, for a joint that misses the half-inch grid. Points are from the tube's middle."""
    extra = f"  // Match drilled for this robot, off the half-inch grid\n  sketch own_plan on {plane} {{ dots = repeat(circle(d: {i(d)}), at: [{', '.join(pt(q) for q in pts)}]) }}\n  own_holes = cut(own_plan)\n"
    write(name + ".part", TUBE.replace("Box tube with #10 hole grid, 1/16 in wall", title).replace("  frame middle", extra + "  frame middle"))
for nm, title, col, mass, at in (("wcp_0897", "WCP inline clamping bearing block (WCP-0897)", "#b9bec4", "90 g", "[0, 0, 0]"), ("wcp_0199", "WCP inline bearing block (WCP-0199)", "#b9bec4", "171 g", "[0, 0, 0]"), ("rope_pulley", "Rope pulley, 4 mm Dyneema (ThriftyBot ELEV-PULLEY-002)", "#26282c", "45 g", "[3.75 inch, -2.7875 inch, 34.5 inch]"), ("tube_plug", "Tube plug, 2 x 1 x 1/16 in, tapped #10-32 (WCP-0374 and WCP-0379)", "#26282c", "35 g", "[0, 0, 0]"), ("shaft_collar", "MAXSpline shaft collar, two piece (REV-21-2581)", "#1d1f22", "81 g", "[0, 0, 0]")):
    write(nm + ".part", f"""partdown 3
part "{title}" {{
  // {"The maker's file, less the tiny balls in its needle-size bearings. Z 0 sits on the tube it clamps to, and its bearings roll on a tube 1/2 in away" if nm == "wcp_0897" else "The maker's file. Its plug slides into the end of a 2 x 1 tube with a 1/16 in wall, and its bearings roll on a tube 1/4 in away" if nm == "wcp_0199" else "From the team's owned parts library"}
  bought
  color "{col}"
  mass {mass}
  body = import("{nm}.step", origin: place(origin: {at}, z: [0, 0, 1], x: [1, 0, 0]))
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
def links(t1, t2, cc):
    p = .25; return 2 * cc / p + (t1 + t2) / 2 + ((t2 - t1) / (2 * math.pi)) ** 2 * p / cc
def chain_center(t1, t2, near):
    best = None
    for L in range(20, 400, 2):
        lo, hi = .5, 60
        for _ in range(60):
            m = (lo + hi) / 2
            if links(t1, t2, m) < L: lo = m
            else: hi = m
        if best is None or abs(lo - near) < abs(best[0] - near): best = (lo, L)
    return best
sd = lambda t: .25 / math.sin(math.pi / t)                                       # sprocket pitch diameter
toward = lambda a, b, d: (a[0] + (b[0] - a[0]) * d / math.dist(a, b), a[1] + (b[1] - a[1]) * d / math.dist(a, b))
def run(A, k, file, a, b, x, da, db):
    """A belt or chain from point a to point b at side position x."""
    L = math.dist(a, b); t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    A.put(k, file + ".part", (x, *a), z=f"[0, {-t[1]:.6f}, {t[0]:.6f}]", a=i(da), b=i(db), centers=i(L))
OUTX, XROT = "[1, 0, 0]", "[0, 1, 0]"                                               # an axis that points to +X

# ---- Mast: fixed to the frame
def block(A, k, x, out, a, up, kind="wcp_0897"):
    """A WCP-0897 on a rail's side face at x. out is the side its bearings face (+1 is +X), up says which way its bearing end points along the rail. A WCP-0199 plugs into the rail's end at a instead, and x is the rail's middle."""
    zx = (out, 0, 0); y = (0, up * c, up * s)
    x_ = (y[1] * 0 - y[2] * 0, y[2] * zx[0], -y[1] * zx[0])
    A.put(k, f"{kind}.part", (x, *lift(a, 0)), z=f"[{out}, 0, 0]", x=f"[0, {x_[1]:.6f}, {x_[2]:.6f}]")
# Where the bearing blocks sit, along their own rails. why: the top ones are as high and the low ones as low as they go, so that the rails overlap most at full lift
BLOCK_TOP, BLOCK_LOW = 29.25, 1.75                                                   # WCP-0897, between the mast and the middle stage
STAGE_END, CAR_END = 30.0, 1.5                                                     # where the tubes end that the team's four WCP-0199 plug into, between the middle stage and the carriage
CX = 10.35                                                                         # carriage rail middle. why: a WCP-0199 needs a 1/4 in gap between tubes, and a WCP-0897 needs 1/2 in
# Second stage rope: a closed loop over a pulley at each end of the middle stage, like the 2025 robot. Pulley places along the rail, height above its middle, and rope circle
ROPE_A, ROPE_B, ROPE_P, ROPE_D = 6.2, 28.9, 2.5, .94
ROPE_X = 10.875                                                                    # why: 3/4 in between the cheeks, from 10.5 to 11.25, with the pulley in the middle
STRAND = (ROPE_P - ROPE_D / 2, ROPE_P + ROPE_D / 2)                                 # the lower strand is tied to the mast, the upper one to the carriage
XH = 11.5                                                                          # screws into the top of the middle stage's rail at the high end
HIGH_SCREWS, LOW_SCREWS = (24.0, 25.5, 27.0, 27.5), (3.5, 4.5, 7.0)                   # along the rail
ARM_SCREWS, SIDE_SCREWS = (25.25, 26.25, 27.25, 27.75), (4.75, 6.25, 7.75)
TIE = TIE_A = 9.25                                                                 # carriage tie along the rail
XS = 11.7875                                                                       # screws into the top of the middle stage's rail. why: off the grid, because the carriage's bearing blocks roll along the inner half of the rail's top
TA = 4.0                                                                           # middle stage tie along the rail
PIVOT_SCREWS = [(11.75, 2.5), (11.75, 3.0), (4.25, 5.0), (4.25, 5.5), (4.25, 6.0), (4.25, 6.5)]
exec(open(os.path.join(HERE, "hardware.py")).read())
mast = Asm("mast", "MAST", "Fixed rails, posts, ties, lift drive and the ground intake's pivot plates")
rail_mid = lambda x: (x, *lift(15.5, 0))
AX = (DRIVE_A, IDLE_A, DRIVE_P) = (7.5, 29.0, -2.5)                                   # drive chain: along the rail, and below its middle
shaft = lift(DRIVE_A, DRIVE_P); idle = lift(IDLE_A, DRIVE_P)
cc, L1 = chain_center(16, 16, 2.95)
motor = (shaft[0] - cc * .41, shaft[1] - cc * math.sqrt(1 - .41 ** 2))
NOTE = {"lift motor chain": L1}
POST = {"front": (11.25, 15.0), "rear": (8.25, 9.0)}                               # middle height and length. They stand on the side rails, whose middles are at 13.1 too
def plug(A, k, at, up, x): A.put(k, "tube_plug.part", at, z=up, x=x)
for side, sg in (("right", 1), ("left", -1)):
    mast.put(f"rail_{side}", "tube.part", rail_mid(sg * 13.1), z=N, x=AL, frame="middle", length=i(31))
    for nm, y in (("front", 3.5), ("rear", -3.5)):
        v, b = POST[nm]                                                   # why: the stage's bearing blocks roll along the rail's underside, so the posts stop short and the gussets join them
        mast.put(f"post_{nm}_{side}", "tube.part", (sg * 13.1, y, v), z="[0, 1, 0]", x=UP, frame="middle", length=i(b), end_gap=i(.9))
        plug(mast, f"plug_{nm}_top_{side}", (sg * 13.1, y, v + b / 2 - .375), "[0, 1, 0]", RIGHT)
        plug(mast, f"plug_{nm}_base_{side}", (sg * 13.1, y, v - b / 2 + .375), "[0, 1, 0]", "[-1, 0, 0]")
        mast.put(f"base_plate_{nm}_{side}", "post_base_plate.part", (0, y, 0), **({} if sg > 0 else {"x": "[-1, 0, 0]", "mirror": "yz"}))
    plug(mast, f"plug_rear_tie_{side}", (sg * 12.125, -3.5, 9.25), UP, f"[0, {sg}, 0]")
    plug(mast, f"plug_front_tie_{side}", (sg * 12.125, 3.5, 5.75), UP, f"[0, {sg}, 0]")
    block(mast, f"block_{side}", sg * 12.6, -sg, BLOCK_TOP, 1)
    mast.put(f"drive_sprocket_{side}", "wcp_0558.asm", (sg * 12.3, *shaft), z=OUTX, x=XROT, frame="middle")
    mast.put(f"top_sprocket_{side}", "wcp_0558.asm", (sg * 12.3, *idle), z=OUTX, x=XROT, frame="middle")
    run(mast, f"lift_chain_{side}", "chain", shaft, idle, sg * 12.3, sd(16), sd(16))
    mast.put(f"top_axle_{side}", "wcp_0914.part", (sg * 12.98, *idle), frame="middle", length=i(1.84))
mast.put("rear_tie", "tube.part", (0, -3.5, 9.25), frame="middle", length=i(25.2), end_gap=i(.9))
mast.put("front_tie", "tube.part", (0, 3.5, 5.75), frame="middle", length=i(25.2), end_gap=i(.9))
mast.put("lift_shaft", "wcp_0914.part", (0, *shaft), frame="middle", length=i(27.82))
for side, sg in (("right", 1), ("left", -1)): mast.put(f"lift_shaft_bearing_{side}", "bearing_1375.part", (sg * 13.6, *shaft), z=OUTX if sg > 0 else "[-1, 0, 0]", x=XROT)
mast.put("lift_shaft_bearing_inner", "bearing_1375.part", (4.75, *shaft), z="[-1, 0, 0]", x=XROT)
mast.put("lift_gearbox", "gearbox.part", (4.75 + 2.68, *motor), z="[-1, 0, 0]", x=UP)
mast.put("lift_motor", "x60.part", (4.75 + 2.68, *motor), z="[-1, 0, 0]", x="[0, 0, -1]")   # its power plug points down
mast.put("motor_sprocket", "wcp_0558.asm", (4.23, *motor), z=OUTX, x=XROT, frame="middle")
mast.put("shaft_sprocket", "wcp_0558.asm", (4.23, *shaft), z=OUTX, x=XROT, frame="middle")
run(mast, "motor_chain", "chain", motor, shaft, 4.23, sd(16), sd(16))
mast.put("lift_plate_strip", "nut_strip.part", (5.0, -4.25, 9.25), z=RIGHT, x=UP, frame="middle", length=i(2.25))
plate("lift_gearbox_plate", "Lift gearbox plate, 1/4 in aluminum", ALU, [(motor[0] - 1.35, motor[1] - 1.1), (-4.0, 8.5), (-4.0, 10.6), (shaft[0] + .9, shaft[1]), (shaft[0], shaft[1] + .95), (shaft[0] - .95, shaft[1]), (motor[0] - 1.35, motor[1] + 1.1)], 4.5, 4.75,
      rounds=[(shaft, .95)], holes=[(motor, 1.2, "gearbox nose"), (shaft, 1.126, "shaft bearing")] + [((-4.25, z), .201, "nut strip screws") for z in (9.0, 9.5, 10.0)] + [((motor[0] + math.cos(t) * 1.0, motor[1] + math.sin(t) * 1.0), .201, "gearbox screws") for t in [math.pi / 4 + k * math.pi / 2 for k in range(4)]],
      why="Holds the gearbox and the lift shaft, so the chain's center distance is set by one plate")
mast.own("lift_gearbox_plate")
rz = lambda y, p=0: START[1] + (y - START[0]) * s / c + p / c                       # height of the rail line at y
# Screws from a gusset into a post: three into the tube plug at its top, then two rows of two below
POST_ROWS = lambda top: [(-.5, top), (0, top), (.5, top), (-.5, top - 1), (.5, top - 1), (-.5, top - 2), (.5, top - 2)]
plate("post_base_plate", "Post base plate, 1/4 in aluminum", ALU, [(-3, 1.85), (3, 1.85), (3, 3.65), (1, 5.3), (1, 6.7), (-1, 6.7), (-1, 5.3), (-3, 3.65)], 13.6, 13.85,
      extra="  // Flat heads, flush on the bumper side\n" + "".join(f"  {k} = hole(plate.right, at: [{', '.join(pt(q) for q in qs)}], d: 0.201 inch, countersink_d: 0.39 inch)\n" for k, qs in (("frame_rail_screws", [(y, z) for y in (-2.5, 0, 2.5) for z in (2.25, 3.25)]), ("post_screws", [(-.5, 4.25), (0, 4.25), (.5, 4.25), (-.5, 5.25), (.5, 5.25), (-.5, 6.25), (.5, 6.25)]), ("tie_screws", [(0, 5.25), (0, 5.75), (0, 6.25)]))), corner=.25, why="Ties a post to the side of the frame rail it stands on. It sits in the bumper gap, so its screws are flush")
plate("rear_gusset", "Rear mast gusset and lift shaft plate, 1/4 in aluminum", ALU, [(-4.5, 9.95), (-2.5, 9.95), (-2.5, rz(-2.5) - 1.2), (-.6, rz(-.6) - 1.0), lift(16, .95), lift(8.5, .95), lift(6.5, -1.0), (shaft[0] - .9, shaft[1] + .2), (shaft[0] - .6, shaft[1] - .8)], 13.6, 13.85,
      rounds=[(shaft, .95)], holes=[(shaft, 1.126, "shaft bearing")] + [((-3.5 + y, z), .201, "post and rail screws") for y, z in POST_ROWS(12.25)] + [(lift(a, q_), .201, "post and rail screws") for a in (9.25, 11.75, 14.25) for q_ in (-.5, .5)], why="Joins the rear post to the sloped rail and carries the lift shaft's bearing")
plate("front_gusset", "Front mast gusset, 1/4 in aluminum", ALU, [(2.5, 15.95), (4.5, 15.95), (4.5, rz(4.5) - 1.1), lift(24.5, -.95), lift(25, .95), lift(18, .95), lift(17.5, -.9), (2.5, rz(2.5) - 1.6)], 13.6, 13.85,
      holes=[((3.5 + y, z), .201, "post and rail screws") for y, z in POST_ROWS(18.25)] + [(lift(a, q_), .201, "post and rail screws") for a in (19.25, 21.75, 24.25) for q_ in (-.5, .5)], why="Joins the front post to the sloped rail")
mast.own("rear_gusset", "front_gusset", mirror=True)
q = [lift(a, p) for a, p in ((27.6, -1), (30.4, -1), (30.4, -2.6), (29.6, -3.4), (28.4, -3.4), (27.6, -2.6))]
prism("top_axle_block", "Top chain axle block", PRINT, q, 12.74, 13.6, [(idle, 1.126)] + [(lift(a, -1.35), .25) for a in (28.0, 30.0)], .15, "Width, the same as the rail")
# why: the chain pulls 1.4 in inboard of this plate, so the printed block alone would twist. Three of its five rail screws are the bearing block's own
plate("top_axle_plate", "Top chain axle plate, 1/4 in aluminum", ALU4, [lift(26.3, -.9), lift(26.3, .9), lift(30.4, .9), lift(30.4, -1.7), lift(28.9, -3.3), lift(27.6, -1.7)], 13.6, 13.85,
      rounds=[(idle, .95)], holes=[(idle, 1.126, "axle bearing")] + [(lift(a, q_), .201, "rail screws") for a, q_ in ((26.75, 0), (27.75, 0), (BLOCK_TOP, -.5), (BLOCK_TOP, 0), (BLOCK_TOP, .5))] + [(lift(a, -1.35), .201, "block screws") for a in (28.0, 30.0)], why="Holds the outer end of the top chain axle and ties it to the rail, so the printed block can't twist")
mast.own("top_axle_block", "top_axle_plate", mirror=True)
for side, sg in (("right", 1), ("left", -1)):
    mast.put(f"top_bearing_outer_{side}", "bearing_1375.part", (sg * 13.6, *idle), z=OUTX if sg > 0 else "[-1, 0, 0]", x=XROT)
    mast.put(f"top_bearing_inner_{side}", "bearing_1375.part", (sg * 12.99, *idle), z="[-1, 0, 0]" if sg > 0 else OUTX, x=XROT)
# Clamps that tie each chain to the part it moves. Drawn across the robot, one inch along the rail
def clamp(name, title, pts, a0, a1, x, seat, ats):
    b = f"  param length = {i(a1 - a0)} in 0.5..3 inch \"Length along the rail\"\n  // Cross section in X and height above the rail's middle, pushed along the rail\n  sketch section on xz {{ l = polygon([{', '.join(pt(q) for q in pts)}]) }}\n  body = extrude(section, length, both: true)\n"
    dots = ", ".join(pt((x, (a - (a0 + a1) / 2))) for a in ats); up = 1 if seat > 0 else -1
    b += f"  // Screws into the nut strip inside the rail, with room for the heads\n  sketch screw_plan on xy({i(up * 4)}) {{ dots = repeat(circle(d: 0.201 inch), at: [{dots}]) }}\n  screws = cut(screw_plan, both: true)\n" + (f"  sketch head_plan on xy({i(4)}) {{ dots = repeat(circle(d: 0.35 inch), at: [{dots}]) }}\n  heads = cut(head_plan, depth: {i(4 - seat)})\n" if up > 0 else f"  sketch head_plan on xy({i(seat)}) {{ dots = repeat(circle(d: 0.35 inch), at: [{dots}]) }}\n  heads = cut(head_plan, depth: 3 inch)\n")
    write(name + ".part", f"partdown 3\npart \"{title}\" {{\n  " + "\n  ".join(PRINT) + f"\n{b}  // why: the seat is on the rail's middle line, so the part follows the slope\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}")
def flat(name, title, how, outlines, a0, holes, extra="", why=""):
    """Plates lying on a rail. outlines: (points in X and along the rail, bottom, top). holes: (x, a), through everything. a0 is where the part's own zero sits along the rail."""
    b = f"  // {why}\n" if why else ""
    for k, (pts, p0, p1) in enumerate(outlines): b += f"  sketch plan_{k} on xy({i(p0)}) {{ outline = polygon([{', '.join(pt((x, a - a0)) for x, a in pts)}]) }}\n  plate_{k} = extrude(plan_{k}, {i(p1 - p0)})\n"
    if holes: b += f"  sketch screw_plan on xy {{ dots = repeat(circle(d: 0.201 inch), at: [{', '.join(pt((x, a - a0)) for x, a in holes)}]) }}\n  screws = cut(screw_plan, both: true)\n"
    part(name, title, how, b + extra)
bore_along = lambda key, x, p, d: f"  sketch {key}_plan on xz {{ dot = circle(d: {i(d)}, center: {pt((x, p))}) }}\n  {key} = cut({key}_plan, both: true)\n"
BAR = ['material "6061-T6"', 'color "#c9cdd2"', "made by machine"]
# why: the rope runs through the middle of the plate's thickness, so its pull doesn't twist the plate
flat("rope_arm", "Rope arm, fixed rail, 1/2 in aluminum", BAR, [([(13.6, 25.0), (13.6, 28.05), (10.6, 28.05), (10.6, 26.95), (12.1, 26.95), (12.6, 26.3), (12.6, 25.0)], 1.75, 2.25)], 26.5, [(13.1, a) for a in ARM_SCREWS], bore_along("rope_hole", ROPE_X, STRAND[0], .19), "Ties the rope's lower strand to the fixed rail. The rope passes through with a knot on each side")
flat("rope_arm_spacer", "Spacer under the rope arm, 3/4 x 1 in aluminum bar", BAR, [([(13.6, 25.0), (13.6, 28.05), (12.6, 28.05), (12.6, 25.0)], 1.0, 1.75)], 26.5, [(13.1, a) for a in ARM_SCREWS])
LUG_P = STRAND[1]
flat("rope_lug", "Rope lug, carriage, 3/4 in aluminum bar", BAR, [([(9.85, 6.9), (11.1, 6.9), (11.1, 7.3), (10.4, 7.3), (10.4, 8.0), (11.1, 8.0), (11.1, 8.4), (9.85, 8.4)], LUG_P - .375, LUG_P + .375)], 7.5, [],
     bore_along("rope_hole", ROPE_X, LUG_P, .19) + f"  // Tapped 3/8-24 for the tension screw\n  sketch tension_plan on xz({i(.65)}) {{ dot = circle(d: 0.375 inch, center: {pt((ROPE_X, LUG_P))}) }}\n  tension_low = cut(tension_plan, depth: 0.5 inch)\n"
     + f"  // Tapped #10-32 for the side plate's screws\n  sketch side_screw_plan on yz(10.6 inch) {{ dots = repeat(circle(d: 0.159 inch), at: [[-0.35 inch, {i(LUG_P)}], [0.65 inch, {i(LUG_P)}]]) }}\n  side_screws = cut(side_screw_plan, depth: 0.8 inch)\n", "Both ends of the rope are knotted in its window")
plate("rope_side_plate", "Rope side plate, carriage, 3/8 in aluminum", ALU, [lift(*q) for q in ((4.2, -.85), (8.15, -.85), (8.15, .8), (8.4, 1.1), (8.4, 3.345), (6.9, 3.345), (6.9, 2.5), (5.4, 1.1), (4.2, .9))], 9.475, 9.85, corner=.15,
      holes=[(lift(a, q_), .201, "rail screws") for a in SIDE_SCREWS for q_ in (-.5, .5)] + [(lift(a, LUG_P), .201, "lug screws") for a in (7.15, 8.15)], why="Takes the rope's pull straight into the side of the carriage rail, along the plate")
clamp("stage_chain_clamp", "Chain clamp, middle stage to lift chain 1", [(11.5, -1.0), (12.1, -1.0), (12.1, -1.72), (12.15, -1.72), (12.15, -2.1), (11.5, -2.1)], 7.7, 8.9, XS, -1.5, (8.0, 8.5))
for side, sg in (("right", 1), ("left", -1)):
    for k_ in ("rope_arm", "rope_arm_spacer"): mast.put(f"{k_}_{side}", f"{k_}.part", (0, *lift(26.5, 0)), z=N, **({} if sg > 0 else {"x": "[-1, 0, 0]", "mirror": "yz"}))
# Ground intake pivot plates and drive
PC = 5.75
cc2, L2 = chain_center(16, 48, 3.43)
NOTE["intake pivot chain"] = L2
m2 = toward(CP, (CP[0] - 3.1, CP[1] + 1.5), cc2)
plate("intake_pivot_plate", "Ground intake pivot plate, 1/4 in aluminum", ALU4, [(CP[0] + .9, CP[1] + 1.0), (m2[0] + .5, m2[1] + 1.25), (m2[0] - 1.35, m2[1] + 1.1), (m2[0] - 1.35, m2[1] - 1.0), (4.0, 7.0), (4.0, 4.7), (6.0, 4.9), (10.9, 3.9), (11.3, 1.95), (11.97, 1.95), (11.97, 4.9), (CP[0] + 1.3, CP[1] - .6)], 5.5, 5.75, corner=.3,
      rounds=[(CP, 1.45)], holes=[(CP, 1.854, "MAXSpline bearing"), (m2, 1.2, "gearbox nose")] + [((m2[0] + math.cos(t) * 1.0, m2[1] + math.sin(t) * 1.0), .201, "gearbox screws") for t in [math.pi / 4 + k * math.pi / 2 for k in range(4)]] + [((y, z), .201, "nut strip screws") for y, z in PIVOT_SCREWS],
      why="Carries the intake's pivot, and on the right also its gearbox. Stands on the front frame rail and the front mast tie")
mast.own("intake_pivot_plate", mirror=True)
for side, sg in (("right", 1), ("left", -1)):
    mast.put(f"pivot_bearing_{side}", "rev_29_3295.asm", (sg * 5.663, *CP), z=OUTX if sg > 0 else "[-1, 0, 0]", x=XROT, frame="middle")
    mast.put(f"pivot_foot_strip_{side}", "nut_strip.part", (sg * 6.0, 11.75, 2.75), z=RIGHT, x=UP, frame="middle", length=i(1.25))
    mast.put(f"pivot_brace_strip_{side}", "nut_strip.part", (sg * 6.0, 4.25, 5.75), z=RIGHT, x=UP, frame="middle", length=i(2.25))
mast.put("intake_gearbox", "gearbox.part", (5.5 - 2.68, *m2), z=OUTX, x=XROT)
mast.put("intake_pivot_motor", "x60.part", (5.5 - 2.68, *m2), z=OUTX, x=XROT)
mast.put("intake_motor_sprocket", "wcp_0558.asm", (6.1, *m2), z=OUTX, x=UP, frame="middle")
run(mast, "intake_pivot_chain", "chain", m2, CP, 6.1, sd(16), sd(48))
mast.line(f"// Where the other mechanisms join\n  frame slide_up = place(origin: {pt((0, *START))}, z: {AL}, x: {RIGHT})\n  frame intake_axis = place(origin: {pt((0, *CP))}, z: {RIGHT}, x: [0, 1, 0])")
hw_mast(mast)
mast.save()

# ---- Middle stage
# Rope pulley mounts. Each pulley sits between two plates, so its axle is held at both ends.
# why: the rope pulls 1.5 in above the rail, which tips the mount. A long foot turns that into a small pull on screws that are 3.5 in from where it pivots
def pulley_mount(nm, a0, sgn, x0, outline, extra_plates):
    far = a0 + sgn * .89                                                            # middle of the spacer behind the pulley
    pins = [(lift(far, q_), .201, "spacer screws") for q_ in (2.15, 2.85)]
    tapped = [(q, .159, w) for q, _, w in pins]
    seat = f"  // The shoulder seats 1/4 in deep, and the thread holds in the rest\n  sketch shoulder_plan on yz({i(x0 + .25)}) {{ dot = circle(d: 0.25 inch, center: {pt(lift(a0, ROPE_P))}) }}\n  shoulder = cut(shoulder_plan, depth: 0.25 inch)\n"
    ALU2 = ['material "7075-T6"', 'color "#c9cdd2"', "made by machine"]
    plate(f"rope_mount_{nm}", f"Rope pulley mount, {nm} end, 1/2 in aluminum", ALU2, [lift(*q) for q in outline], x0, x0 + .5, corner=.08, holes=tapped + [(lift(a0, ROPE_P), .159, "axle thread")], extra=seat + "".join(f"  frame rail_screw_{k}_at = place(origin: {pt((XS if nm == 'low' else XH, *lift(a, 4)))}, z: {N}, x: {RIGHT})\n  rail_screw_{k} = hole(rail_screw_{k}_at, at: [0, 0], d: 0.201 inch)\n" for k, a in enumerate(LOW_SCREWS if nm == "low" else HIGH_SCREWS)) + ("" if nm == "low" else "".join(f"  // Room for the heads of the bearing block's own screws\n  frame head_room_{k}_at = place(origin: {pt((11.6, *lift(a, 1.14)))}, z: {N}, x: {RIGHT})\n  sketch head_room_{k}_plan on head_room_{k}_at {{ dot = circle(d: 0.42 inch) }}\n  head_room_{k} = cut(head_room_{k}_plan, depth: 0.3 inch)\n" for k, a in enumerate((29.75,))) + f"  // A slot from above for one of the bearing block's screws, which holds the mount too\n  frame head_slot_at = place(origin: {pt((11.6, *lift(29.25, 4)))}, z: {N}, x: {RIGHT})\n  sketch head_slot_plan on head_slot_at {{ dot = circle(d: 0.35 inch) }}\n  head_slot = cut(head_slot_plan, depth: 2.5 inch)\n  frame block_screw_at = place(origin: {pt((11.6, *lift(29.25, 4)))}, z: {N}, x: {RIGHT})\n  block_screw = hole(block_screw_at, at: [0, 0], d: 0.201 inch)\n"), why="The outer side of the mount, standing on the rail on its edge")
    lo, hi = sorted((a0 - sgn * .4, a0 + sgn * 1.14))
    box = [lift(*q) for q in ((lo, 1.9), (hi, 1.9), (hi, 3.1), (lo, 3.1))]
    for k, (w, x1, x2) in extra_plates.items(): plate(f"rope_{k}_{nm}", f"Rope pulley {w}, {nm} end, 1/4 in aluminum", ALU4, box, x1, x2, corner=.15, holes=pins + [(lift(a0, ROPE_P), .252, "axle")])
    lo, hi = sorted((far - .25, far + .25))
    prism(f"rope_spacer_{nm}", f"Spacer behind the rope pulley, {nm} end, 3/4 in aluminum bar", BAR, [lift(*q) for q in ((lo, 1.93), (hi, 1.93), (hi, 3.07), (lo, 3.07))], 10.5, 11.25, [(q, d) for q, d, _ in pins], .03)
pulley_mount("low", ROPE_A, -1, 11.5, [(3.02, 1), (7.3, 1), (7.3, 1.5), (6.78, 1.5), (6.78, 3.1), (5.06, 3.1), (5.06, 1.8), (3.02, 1.8)], {"cheek": ("inner cheek", 10.25, 10.5), "doubler": ("outer cheek", 11.25, 11.5)})
pulley_mount("high", ROPE_B, 1, 11.25, [(23.5, 1), (29.98, 1), (29.98, 3.1), (28.15, 3.1), (28.15, 1.5), (23.5, 1.5)], {"cheek": ("inner cheek", 10.25, 10.5)})
stage = Asm("stage", "LIFT, middle stage", "Slides on the mast. The carriage slides on it at the same rate")
for side, sg in (("right", 1), ("left", -1)):
    stage.put(f"rail_{side}", f"stage_rail_{side}.part", (sg * 11.6, *lift(STAGE_END / 2, 0)), z=N, x=AL, frame="middle", length=i(STAGE_END))
    block(stage, f"block_low_{side}", sg * 12.1, sg, BLOCK_LOW, -1)
    block(stage, f"block_high_{side}", sg * 11.6, -sg, STAGE_END, 1, "wcp_0199")
    for e, a in (("low", ROPE_A), ("high", ROPE_B)): stage.put(f"pulley_{e}_{side}", "rope_pulley.part", (sg * ROPE_X, *lift(a, ROPE_P)), z=N)
    run(stage, f"rope_{side}", "rope", lift(ROPE_A, ROPE_P), lift(ROPE_B, ROPE_P), sg * ROPE_X, ROPE_D, ROPE_D)
    stage.put(f"clamp_{side}", "stage_chain_clamp.part", (0, *lift(8.3, 0)), z=N, **({} if sg > 0 else {"x": "[-1, 0, 0]", "mirror": "yz"}))
stage.put("tie", "stage_tie.part", (0, *lift(TA, 2.3)), z=AL, frame="middle", length=i(24.2))
stage.own("rope_mount_low", "rope_mount_high", "rope_cheek_low", "rope_cheek_high", "rope_doubler_low", "rope_spacer_low", "rope_spacer_high", mirror=True)
stage.line(f"frame on_mast = place(origin: {pt((0, *START))}, z: {AL}, x: {RIGHT})\n  frame slide_up = place(origin: {pt((0, *START))}, z: {AL}, x: {RIGHT})")
hw_stage(stage)
stage.save()

# ---- Carriage, with the wrist drive
car = Asm("carriage", "LIFT, carriage and wrist drive", "Carries the claw")
for side, sg in (("right", 1), ("left", -1)):
    car.put(f"rail_{side}", "tube.part" if sg > 0 else "carriage_rail_left.part", (sg * CX, *lift((31 + CAR_END) / 2, 0)), z=N, x=AL, frame="middle", length=i(31 - CAR_END))
    block(car, f"block_{side}", sg * CX, sg, CAR_END, -1, "wcp_0199")
    car.put(f"rope_lug_{side}", "rope_lug.part", (0, *lift(7.5, 0)), z=N, **({} if sg > 0 else {"x": "[-1, 0, 0]", "mirror": "yz"}))
    car.put(f"wrist_bearing_{side}", "rev_29_3295.asm", (sg * 9.687, *PIVOT), z="[-1, 0, 0]" if sg > 0 else OUTX, x=XROT, frame="middle")
car.own("rope_side_plate", mirror=True)
car.put("tie", "tube.part", (0, *lift(TIE, 0)), z=AL, frame="middle", length=i(19.7), end_gap=i(.9))
for side, sg in (("right", 1), ("left", -1)):
    plug(car, f"tie_plug_{side}", (sg * 9.375, *lift(TIE, 0)), AL, f"[0, {sg * s:.6f}, {-sg * c:.6f}]")
cc3, L3 = chain_center(16, 48, 16.2)
NOTE["wrist chain"] = L3
m3 = toward(PIVOT, lift(13.1, 1.96), cc3)
GX = 8.0                                                             # the nut strip inside it lands on the tie's hole grid at 7.75
car.put("wrist_gearbox", "gearbox.part", (GX - 2.68, *m3), z=OUTX, x=AL)
car.put("wrist_motor", "x60.part", (GX - 2.68, *m3), z=OUTX, x=V(neg(ALv)))                  # its power plug points down the rail
car.put("wrist_motor_sprocket", "wcp_0558.asm", (8.72, *m3), z=OUTX, x=UP, frame="middle")
run(car, "wrist_chain", "chain", m3, PIVOT, 8.72, sd(16), sd(48))
al = lambda q: ((q[0] - START[0]) * c + (q[1] - START[1]) * s, -(q[0] - START[0]) * s + (q[1] - START[1]) * c)
ma, mp = al(m3)
plate("wrist_gearbox_plate", "Wrist gearbox plate, 1/4 in aluminum", ALU, [lift(8.2, .5), lift(10.2, .5), lift(ma - 1.3, mp - 1.3), lift(ma + 1.35, mp - 1.2), lift(ma + 1.35, mp + 1.2), lift(ma - 1.35, mp + 1.25), lift(8.2, 1.7)], GX, GX + .25,
      holes=[(m3, 1.2, "gearbox nose")] + [((m3[0] + math.cos(t) * 1.0, m3[1] + math.sin(t) * 1.0), .201, "gearbox screws") for t in [math.pi / 4 + math.radians(SLOPE) + k * math.pi / 2 for k in range(4)]] + [(lift(TIE + d_, .75), .201, "nut strip screws") for d_ in (-.75, -.25, .25, .75)], why="Holds the wrist gearbox on the carriage tie")
car.own("wrist_gearbox_plate")
car.put("gearbox_plate_strip", "nut_strip.part", (GX - .25, *lift(TIE, .75)), z=RIGHT, x=AL, frame="middle", length=i(2.25))
pz = PIVOT[1]
plate("wrist_bracket", "Wrist bracket, 1/4 in aluminum", ALU4, [(PIVOT[0] + 1.2, pz + .6), (PIVOT[0] - .4, pz + 1.3), lift(al(PIVOT)[0] - 9.0, .95), lift(al(PIVOT)[0] - 9.0, -.95), lift(al(PIVOT)[0] + .6, -.95)], 9.6, 9.85,
      rounds=[(PIVOT, 1.45)], holes=[(PIVOT, 1.854, "MAXSpline bearing")] + [(lift(20.75 + 2 * k, 0), .201, "rail screws") for k in range(4)], why="Bolts to the inside of the carriage rail and carries the wrist bearing")
car.own("wrist_bracket", mirror=True)
car.line(f"frame on_stage = place(origin: {pt((0, *START))}, z: {AL}, x: {RIGHT})\n  frame wrist_axis = place(origin: {pt((0, *PIVOT))}, z: {RIGHT}, x: [0, 1, 0])")
hw_carriage(car)
wires_carriage(car)
car.save()

# ---- Claw
claw = Asm("claw", "CLAW", "Three identical rollers and one motor. Forward pulls in a cone, backward pulls in a cube")
rolls = {"front": uv("roll_front"), "middle": uv("roll_mid"), "cube": uv("roll_cube")}
ga, gb = uv("gear_a"), uv("gear_b")
mo = uv("intake_motor")
claw.put("wrist_shaft", "wrist_shaft.part", (0, *PIVOT), length=i(19.7))
claw.put("wrist_sprocket", "rev_21_1964.asm", (8.72, *PIVOT), z=OUTX, x=UP, frame="middle")
ck = [h(*q) for q in ((half + .85, -.45), (half + .85, .6), (2.75, 3.6), (2.6, 6.0), (.9, 6.1), (-1.5, 6.1), (-3.0, 5.9), (-10.8, 5.9), (-10.8, 6.75), (-12.2, 6.75), (-12.4, 5.9), (-16.6, 3.2), (-17.2, 1.5), (-16.6, .1), (CUBE_ROLLER - .6, -.85), (CUBE_ROLLER + .6, -.85), (CUBE_ROLLER + 2.2, .9), (-4.6, .9), (-half - .7, -.85), (half + .4, -.85))]
big = [(ga, 1.126, "jack shaft bearings"), (gb, 1.126, "jack shaft bearings")] + [(q, 1.126, "roller bearings") for q in rolls.values()]
hub = collar_holes(PIVOT)
ties = {"front": h(1.72, 5.22), "rear": h(-11.5, 6.24)}
x44 = [((mo[0] + .6875 * math.cos(t), mo[1] + .6875 * math.sin(t)), .201, "motor screws") for t in [math.radians(30 + 60 * k) for k in range(6)]]
tie_h = [(q, .201, "tie screws") for q in ties.values()] + [((h(-4.6, 0)[0] + d_, h(0, 5.3375)[1]), .201, "nut strip screws") for d_ in (-.5, .5)]
stand = [(h(*q), .201, "standoff screws") for q in STANDOFFS]
plate("claw_plate_right", "Claw side plate, right, 1/8 in aluminum", ALU4, ck, 6.0, 6.125, rounds=[(PIVOT, 1.5)], slot=PIVOT, holes=big + hub + x44 + [(mo, .8, "motor pilot")] + [(PIVOT, 1.5, "wrist shaft clearance")] + tie_h + stand)
plate("claw_plate_left", "Claw side plate, left, 1/8 in aluminum", ALU4, ck, -6.125, -6.0, rounds=[(PIVOT, 1.5)], slot=PIVOT, holes=big[2:] + hub + [(PIVOT, 1.5, "wrist shaft clearance")] + tie_h)
claw.own("claw_plate_right", "claw_plate_left")
for side, sg in (("right", 1), ("left", -1)): claw.put(f"collar_{side}", "shaft_collar.part", (sg * 5.75, *PIVOT), x="[0, -1, 0]")
fz = h(0, 0)[1]
plate("claw_outer_plate", "Claw outer bearing plate, 1/8 in aluminum", ALU, [h(half + .8, -.4), h(half + .8, .4), h(half + .75, 2.3), h(JACK + .9, jw + .2), h(JACK + .5, jw + .85), h(-JACK - .5, jw + .85), h(-JACK - .9, jw + .2), h(-half - .75, 2.3), h(-half - .8, .4), h(-half - .8, -.4), h(-half - .3, -.8), h(-half + .5, -.75), h(0, 1.6), h(half - .5, -.75), h(half + .3, -.8)], 7.6, 7.725, holes=[big[0], big[1], big[2], big[3]] + stand, corner=.2, why="Gives the two jack shafts and the front rollers a second bearing outside the belts")
claw.own("claw_outer_plate")
for k, q in rolls.items():
    lo, hi = {"front": (-7.5, 7.85), "middle": (-6.4, 7.85), "cube": (-7.5, 6.4)}[k]
    claw.put(f"{k}_shaft", "wcp_0914.part", ((lo + hi) / 2, *q), frame="middle", length=i(hi - lo))
    for w in range(6): claw.put(f"{k}_wheel_{w}", "wheel_3in.part", (-3.75 + 1.5 * w, *q), z="[0, 1, 0]", x=UP)
    for side, sg in (("right", 1), ("left", -1)):
        claw.put(f"{k}_bearing_{side}", "bearing_1375.part", (sg * 5.875, *q), z=OUTX if sg > 0 else "[-1, 0, 0]", x=XROT)
t45 = math.radians(4.5)
for k, q in (("a", ga), ("b", gb)):
    claw.put(f"jack_shaft_{k}", "wcp_0914.part", (6.86, *q), z=UP if k == "a" else f"[0, {-math.sin(t45):.6f}, {math.cos(t45):.6f}]", frame="middle", length=i(1.96))
    claw.put(f"gear_{k}", "wcp_0711.asm", (6.6, *q), z=OUTX, x="[0, 1, 0]" if k == "a" else f"[0, {math.cos(t45):.6f}, {math.sin(t45):.6f}]", frame="middle")
    claw.put(f"jack_bearing_{k}", "bearing_1375.part", (5.875, *q), z=OUTX, x=XROT)
for k, q in (("a", ga), ("b", gb), ("middle", rolls["middle"]), ("front", rolls["front"])):
    claw.put(f"outer_bearing_{k}", "bearing_1375.part", (7.475, *q), z=OUTX, x=XROT)
for k, q, x in (("a", ga, 7.18), ("b", gb, 7.18), ("middle", rolls["middle"], 7.18), ("front", rolls["front"], 7.18), ("front_left", rolls["front"], -7.0), ("cube", rolls["cube"], -7.0)):
    claw.put(f"pulley_{k}", "pulley.part", (x, *q))
p20 = 20 * g("PITCH") / math.pi
run(claw, "belt_middle", "belt", ga, rolls["middle"], 7.18, p20, p20)
run(claw, "belt_front", "belt", gb, rolls["front"], 7.18, p20, p20)
run(claw, "belt_cube", "belt", rolls["front"], rolls["cube"], -7.0, p20, p20)
plate("claw_motor_spacer", "Spacer under the claw motor", PRINT, [(mo[0] - .3, mo[1] - .3), (mo[0] + .3, mo[1] - .3), (mo[0] + .3, mo[1] + .3), (mo[0] - .3, mo[1] + .3)], 5.8, 6.0, rounds=[(mo, .8)], holes=x44 + [(mo, .8, "motor pilot")], corner=.05, why="Moves the motor clear of the bearing beside it")
claw.own("claw_motor_spacer")
claw.put("motor", "kraken_x44.part", (5.8, *mo), z=OUTX, x="[0, -1, 0]")                  # why: its power plug then points up, away from the cone
ph = math.degrees(math.atan2(mo[1] - ga[1], mo[0] - ga[0]))
claw.put("pinion", "wcp_1016.asm", (6.6, *mo), z=OUTX, x=f"[0, {math.cos(math.radians(ph*(1+40/16)+180+11.25)):.6f}, {math.sin(math.radians(ph*(1+40/16)+180+11.25)):.6f}]", frame="middle")
for k, q in ties.items(): claw.put(f"tie_{k}", "tube.part", (0, *q), frame="middle", tall="1 inch", length=i(12.0))
t0 = P["tip_stop"]
b = f"""  // Block behind the cone's tip, bolted to the front tie
  sketch block_plan on yz(-2.9 inch) {{ outline = polygon([{pt(h(-1.2, TIP))}, {pt(h(1.2, TIP))}, {pt(h(1.2, TIP + 1.0))}, {pt(h(-.7, TIP + 1.0))}, {pt(h(-1.2, TIP + .6))}]) }}
  block = extrude(block_plan, 5.4 inch)
  // Cup that centers the tip
  frame cup_at = place(origin: [0, {i(h(0, 0)[0])}, {i(h(0, TIP)[1])}], z: [0, 0, -1])
  sketch cup_plan on xy({i(h(0, TIP)[1] + .3)}) {{ round = circle(d: 2.1 inch, center: [0, {i(h(0, 0)[0])}]) }}
  cup = cut(cup_plan, depth: 0.3 inch)
  // Heat-set inserts for the screws through the tie
  frame front_at = place(origin: [0, {i(h(1.2, 0)[0])}, {i(h(0, 5.22)[1])}], z: [0, 1, 0], x: [1, 0, 0])
  inserts = hole(front_at, at: [[-2.25 inch, 0], [2.25 inch, 0]], d: 0.25 inch, depth: 0.55 inch)
"""
part("cone_socket", "Cone tip socket", PRINT, b.replace("  frame cup_at = place(origin: [0, %s, %s], z: [0, 0, -1])\n" % (i(h(0, 0)[0]), i(h(0, TIP)[1])), ""))
plate("cube_stop", "Cube back stop, 1/8 in polycarbonate", POLY, [h(-12, 5.5875), h(-3.1, 5.5875), h(-3.1, 5.7125), h(-12, 5.7125)], -5.95, 5.95, corner=.0)
prism("cube_stop", "Cube back stop, 1/8 in polycarbonate", POLY, [h(-12, 5.5875), h(-3.1, 5.5875), h(-3.1, 5.7125), h(-12, 5.7125)], -5.95, 5.95,
      extra=f"  // Screws down into the nut strips\n  strip_screws = hole(body.top, at: [{', '.join(pt((x_, h(-4.6, 0)[0] + d_)) for x_ in (-5.75, 5.75) for d_ in (-.25, .25))}], d: 0.201 inch)\n")
claw.own("cone_socket", "cube_stop")
for side, sg in (("right", 1), ("left", -1)):
    claw.put(f"stop_strip_{side}", "nut_strip.part", (sg * 5.75, *h(-4.6, 5.3375)), x="[0, 1, 0]", frame="middle", length=i(1.75))
claw.line(f"frame wrist_axis = place(origin: {pt((0, *PIVOT))}, z: {RIGHT}, x: [0, 1, 0])")
hw_claw(claw)
wires_claw(claw)
claw.save()

# ---- Ground intake
gi = Asm("ground_intake", "GROUND INTAKE", "One powered roller, a bent scoop and a bash bar in front. Hands cubes up to the claw")
R8 = math.radians
cm = uv("cube_motor"); bb = uv("bash"); gt = along(3.9, 6.22)
gi.put("pivot_shaft", "maxspline.part", (0, *CP), length=i(15.9))
gi.put("pivot_sprocket", "rev_21_1964.asm", (6.1, *CP), z=OUTX, x=UP, frame="middle")
arm = [tuple(q) for q in P["cube_arm"]["pts"]]
tx, tz = math.cos(R8(CTILT)), math.sin(R8(CTILT))
SQ = along(SCOOP - .1225, 3.4); SC = (SQ[0] - .25 * tx, SQ[1] - .25 * tz)              # nut strip behind the scoop: its face on the sheet, and its middle
edge = [k for k, q in enumerate(arm) if math.dist(q, (15.883, 8.728)) < .01 or math.dist(q, (17.733, 5.524)) < .01]
assert len(edge) == 2
for k in edge: arm[k] = (arm[k][0] - .4 * tx, arm[k][1] - .4 * tz)                     # why: the sketch's plate ends right behind the scoop, and the strip's screws need metal around them
bar = [((bb[0] - .5 * k * math.sin(R8(12)), bb[1] + .5 * k * math.cos(R8(12))), .201, "bash bar screws") for k in (-1, 1)]
hub2 = collar_holes(CP)
x44b = [((cm[0] + .6875 * math.cos(t), cm[1] + .6875 * math.sin(t)), .201, "motor screws") for t in [math.radians(30 + 60 * k) for k in range(6)]]
ARMH = [((18.3, 9.7), .201, "arm screws"), ((18.5, 12.0), .201, "arm screws")]
com = [(CU, 1.126, "roller bearings"), (CP, 1.5, "pivot shaft clearance"), (gt, .201, "tie screws")] + [((SC[0] - d_ * tz, SC[1] + d_ * tx), .201, "nut strip screws") for d_ in (-.5, .5)] + bar + hub2 + ARMH
plate("intake_plate_right", "Ground intake side plate, right, 1/4 in polycarbonate", POLY, arm, 7.5, 7.75, rounds=[(CP, 1.5), (CU, .95)], slot=CP, holes=com + x44b + [(cm, .8, "motor pilot")], corner=.5)
plate("intake_plate_left", "Ground intake side plate, left, 1/4 in polycarbonate", POLY, arm, -7.75, -7.5, rounds=[(CP, 1.5), (CU, .95)], slot=CP, holes=com, corner=.5)
gi.own("intake_plate_right", "intake_plate_left")
# why: the polycarbonate alone folds sideways in a light hit, so aluminum carries it from the hub to just past the tie, and only the tip flexes
plate("intake_arm", "Ground intake arm, 1/4 in aluminum", ALU4, [(9.6, 8.3), (15.7, 9.2), (18.6, 9.1), (19.1, 9.6), (19.1, 12.2), (18.4, 12.5), (16.9, 11.35), (9.7, 10.5)], 7.75, 8.0, rounds=[(CP, 1.5)], slot=CP, holes=[(CP, 1.5, "pivot shaft clearance"), (gt, .201, "tie screws")] + hub2 + ARMH, corner=.3, why="Bolts over the side plate, on the collar's six screws, the tie and two more. Only the polycarbonate past it flexes in a hit")
gi.own("intake_arm", mirror=True)
for side, sg in (("right", 1), ("left", -1)): gi.put(f"collar_{side}", "shaft_collar.part", (sg * 7.25, *CP), x="[0, -1, 0]")
gi.put("roller_tube", "wcp_1278.part", (0, *CU), frame="middle", length=i(14.5))
gi.put("roller_shaft", "wcp_0914.part", (.3, *CU), frame="middle", length=i(16.3))
write("roller_plug.part", """partdown 3
part "Printed roller plug" {
  material "PA-CF nylon" (density: 1150 kg/m3)
  color "#24272c"
  made by print
  or made by turn, material "6061-T6"
  param tube_bore = 1.87 inch in 1..3 inch "Inside of the roller tube"
  param depth = 1 inch in 0.5..2 inch "Depth in the tube"
  // Plug with a hole for the 1/2 in hex shaft
  sketch plug_plan on yz { ring = circle(d: tube_bore) - circle(d: 0.56 inch) }
  plug = extrude(plug_plan, depth, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
for side, sg in (("right", 1), ("middle", 0), ("left", -1)): gi.put(f"roller_plug_{side}", "roller_plug.part", (sg * 6.7, *CU))
for side, sg in (("right", 1), ("left", -1)): gi.put(f"roller_bearing_{side}", "bearing_1375.part", (sg * 7.5, *CU), z=OUTX if sg > 0 else "[-1, 0, 0]", x=XROT)
gi.put("motor", "kraken_x44.part", (7.5, *cm), z=OUTX, x=XROT)
gi.put("motor_pulley", "pulley.part", (8.16, *cm), teeth="16", bore=i(.4))
gi.put("roller_pulley", "pulley.part", (8.16, *CU), teeth="30")
run(gi, "roller_belt", "belt", cm, CU, 8.16, 16 * g("PITCH") / math.pi, 30 * g("PITCH") / math.pi)
gi.put("bash_bar", "tube.part", (0, *bb), z=f"[0, {-math.sin(R8(12)):.6f}, {math.cos(R8(12)):.6f}]", frame="middle", length=i(15.0))
gi.put("tie", "tube.part", (0, *gt), z=f"[0, {-math.sin(R8(CTILT)):.6f}, {math.cos(R8(CTILT)):.6f}]", frame="middle", tall="1 inch", length=i(15.0))
d = lambda a, n_: pt(along(a, n_))
b = f"""  param width = 14.9 inch in 10..16 inch "Width"
  // One sheet with a single bend: the mouth side, then the back
  sketch side on yz {{ sheet = stroke([{d(SCOOP - .06, -1.2)}, {d(SCOOP - .06, 5.65)}, {d(SCOOP + 4.6, 5.65)}], width: 0.125 inch) }}
  scoop = extrude(side, width, both: true)
  // Screws into the nut strips behind the sheet
  strip_screws = hole(scoop.near({pt((0, *SQ))}), at: [{", ".join(pt((x_, SQ[0] - d_ * tz, SQ[1] + d_ * tx)) for x_ in (-7.25, 7.25) for d_ in (-.75, .75))}], d: 0.201 inch)
"""
part("scoop", "Scoop, one bent 1/8 in polycarbonate sheet", [POLY[0], POLY[1], "made by cnc_router then bend", "or made by laser then bend"], b)
gi.own("scoop")
e1, e2 = f"[0, {-tx:.6f}, {-tz:.6f}]", f"[0, {-tz:.6f}, {tx:.6f}]"                        # away from the mouth, along the sheet
for side, sg in (("right", 1), ("left", -1)):
    gi.put(f"scoop_strip_{side}", "nut_strip.part", (sg * 7.25, *SC), z=e1, x=e2, frame="middle", length=i(2.25))
gi.line(f"frame intake_axis = place(origin: {pt((0, *CP))}, z: {RIGHT}, x: [0, 1, 0])")
hw_intake(gi)
gi.save()

# ---- Electronics
el = Asm("electronics", "ELECTRONICS", "On the belly pan. Only the lift's wires are drawn so far")
T = 1.75
el.put("battery", "battery.part", (0, -11.5 + .0, 5.25), z=UP, x="[-1, 0, 0]")
write("battery_tray.part", """partdown 3
part "Battery tray" {
  material "PA-CF nylon" (density: 1150 kg/m3)
  color "#24272c"
  made by print
  or made by print, material "PETG"
  // Tray that stops the battery from sliding
  sketch base_plan on xy { outline = rect(7.6 inch, 3.4 inch, corner: 0.2 inch) }
  base = extrude(base_plan, 1.6 inch)
  // Pocket for the battery, with a little room
  sketch pocket_plan on base.top { pocket = rect(7.16 inch, 3.06 inch) }
  pocket = cut(pocket_plan, depth: 1.4 inch)
  // #10 holes to the belly pan
  screws = hole(pocket.floor, at: grid(center: [0, 0], count: [2, 2], step: [5 inch, 2 inch]), d: 0.201 inch, countersink_d: 0.39 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
el.put("battery_tray", "battery_tray.part", (0, -10.0, T))
for k, f, ttl, m, sp in (("pdh", "pdh", "Power hub, REV PDH", "540 g", ""), ("breaker", "breaker", "Main breaker, 120 A", "200 g", ""), ("pigeon", "pigeon", "Pigeon 2.0", "20 g", "")):
    write(k + ".part", f"""partdown 3
part "{ttl}" {{
  // The team's own part from the owned parts library
  bought
  color "{'#c8372d' if k == 'breaker' else '#2c2f34'}"
  mass {m}
  body = import("{f}.step")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
el.put("power_hub", "pdh.part", (0, -3.45, T), x="[0, 1, 0]")
el.put("main_breaker", "breaker.part", (-2.5, -7.05, T))
el.put("systemcore", "systemcore.asm", (0, 2.6, T), frame="base", same=False)
el.put("gyro", "pigeon.part", (4.0, 1.9, T))
el.put("radio", "wcp_1538.asm", (0, 6.1, T), frame="base", same=False)
el.put("signal_light", "am_3583.asm", (-12.7, 0, 3.75), frame="base", same=False)
hw_electronics(el)
el.save()

wires_fixed()
# ---- The whole robot
H = S["HIGH"] / 2; pos = S["positions"]
names = {"start": "start", "floor_cube": "floor_cube", "carry_cube": "rest", "hand_off": "handoff", "high_cube": "cube_high", "shelf_cube": "shelf_cube", "shelf_cone": "shelf_cone", "low": "cone_low", "mid": "cone_mid", "high": "cone_high"}
poses = "\n".join(f"  pose {b} = [lift: {i(pos[a]['v']['stage'])}, wrist: {n(pos[a]['v']['head'])} deg, intake: {n(pos[a]['v']['cuber'])} deg]" for a, b in names.items())
write("main.asm", f"""partdown 3
// 2023 robot, Charged Up. +Y is the front, and Z 0 is the carpet. At the Onshape handoff, robot X is design Y and robot Y is minus design X.
// Every position comes from "Charged Up/R3/sketch.py" in the team's repository. Its README has the order that the joints must move in.
assembly "Charged Up R3" {{
  // The team's configurable drivetrain. why: bumper gaps and ground clearance are the team's own defaults
  use drivetrain = assembly("drivetrain.asm", width: 27.2 inch, length: 26 inch, bumper_front: 0.25 inch, bumper_sides: 0.375 inch, bumper_ground: 1 inch)
  joint drivetrain_seat = fixed(world, drivetrain.front_plus_y, same_way: true)
  use electronics = assembly("electronics.asm")
  joint electronics_seat = fixed(world, electronics.world, same_way: true)
  use mast = assembly("mast.asm")
  joint mast_seat = fixed(world, mast.world, same_way: true)
  // The lift: both stages move the same distance, tied by a closed rope loop on each side
  use wiring = assembly("wiring.asm")
  joint wiring_seat = fixed(world, wiring.world, same_way: true)
  use stage = assembly("stage.asm")
  joint lift = prismatic(mast.slide_up, stage.on_mast, same_way: true, limit: 0..{n(TRAVEL)} inch, at: 0 inch)
  use carriage = assembly("carriage.asm")
  joint lift_2 = prismatic(stage.slide_up, carriage.on_stage, same_way: true, follows: lift, ratio: 1)
  // The claw: 0 is level, 90 is folded up for driving
  use claw = assembly("claw.asm")
  joint wrist = revolute(carriage.wrist_axis, claw.wrist_axis, same_way: true, limit: -60..90 deg, at: 90 deg)
  // The ground intake: 0 is on the floor, 62 is its rest, 90 is the handoff and 112 is the start position
  // why: one roller and a bash bar like the 2026 robot, chosen by the team to take impacts better
  use ground_intake = assembly("ground_intake.asm")
  joint intake = revolute(mast.intake_axis, ground_intake.intake_axis, same_way: true, limit: 0..112 deg, at: 62 deg)
{energy_chain()}
  // Positions from the approved sketch. Lift is the travel of each stage
{poses}
}}""")
print("wires, inches:", {k: round(v, 1) for k, v in WIRE_LENGTH.items()}); print("chains, links:", NOTE); print("intake motor", m2, "wrist motor", m3, "lift motor", motor, "lift shaft", shaft, "idle", idle)
