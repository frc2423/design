"""Writes the 3D Builds source files of the 2022 robot, from the numbers in ../layout.py.

Run:  python build_3d.py FOLDER     (FOLDER is the design's project folder, with the drivetrain and bought parts in it)
Needs shapely.

Every custom part is drawn where it sits on the robot, in the start position: telescopes down, tipping arms forward, intake stowed.
Points in this file are (X, Z) like the sketch's, in inches, X toward the front. In 3D the front is +Y, and design X is minus robot Y.
"""
import math, os, sys
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import layout as Y
OUT = sys.argv[1]
RIGHT, UP, FRONT, LEFT = "[1, 0, 0]", "[0, 0, 1]", "[0, 1, 0]", "[-1, 0, 0]"
n = lambda v: f"{round(v, 4) + 0:g}"
i = lambda v: f"{n(v)} inch"
pt = lambda q: f"[{', '.join(i(v) for v in q)}]"
# The team cuts flat sheet by laser and prints in Onyx (PA6-CF). It has no 3 axis metal machining (Travis, 2027-01-02)
ALU = ['material "6061-T6"', 'color "#c9cdd2"', "made by laser then drill"]
ALU7 = ALU                                      # the plates that take the climb. 6061, since 7075 sheet is poorly suited to laser cutting
POLY = ['material "Polycarbonate" (density: 1200 kg/m3, modulus: 2.35 GPa, yield: 62 MPa)', 'color "#5d666e"', "made by cnc_router then bend", "or made by laser then bend"]
FLAT_POLY = POLY[:2] + ["made by cnc_router then drill"]     # never by laser: 1/4 in polycarbonate chars
PRINT = ['material "PA-CF nylon" (density: 1150 kg/m3)', 'color "#24272c"', "made by print"]
PADS = PRINT[:1] + ['color "#2f6fd6"', "made by print"]   # stops, in Onyx like every print
SEAT = "  // Drawn in place, so it seats on the assembly's origin\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n"


def write(name, text):
    with open(os.path.join(OUT, name + ".txt"), "w") as f: f.write(text.rstrip() + "\n")


def part(name, title, how, body):
    write(name + ".part", "partdown 3\npart \"%s\" {\n  %s\n%s\n%s}" % (title, "\n  ".join(how), body, SEAT))


# ---- Plates: circles round what the plate holds, joined by straight tangents, then triangular pockets
disc = lambda p, r: Point(p).buffer(r, 6)
def hull(*cs): return MultiPoint([q for p, r in cs for q in disc(p, r).exterior.coords]).convex_hull
def soften(s, r=.3): return s.buffer(-r, 6).buffer(2 * r, 6).buffer(-r, 6)
def ring(pts): return [q for q in list(pts.coords)[:-1]]


RIB = .28  # whole width: 0.14 in each side of the center line between holes (Travis, 2027-01-01)

def pockets(shape, holes, nodes, ribs, rib=RIB, edge=.25, least=.35, extra=(), corner=.13):
    """What can be taken out between the ribs. nodes: name to (point, solid radius). holes: (point, diameter, what)."""
    keep = [shape.exterior.buffer(edge)] + [disc(p, r) for p, r in nodes.values()] + [disc(p, d / 2 + (.2 if d > .7 else .15)) for p, d, _ in holes] + [LineString([nodes[a][0], nodes[b][0]]).buffer(rib / 2, cap_style=2) for a, b in ribs] + list(extra)
    left = shape.difference(unary_union(keep)).buffer(-corner, 4).buffer(corner, 4)
    out = [g.simplify(.012) for g in getattr(left, "geoms", [left]) if g.area > least]
    for g in out:
        if g.interiors: print("LOOSE ISLAND in a pocket near", [tuple(round(v, 1) for v in Polygon(h).centroid.coords[0]) for h in g.interiors], file=sys.stderr)
    return out


def plate(name, title, how, shape, x0, x1, holes=(), cut=(), spline=(), slot=None, why="", slots=()):
    """A flat plate in the side plane from design X x0 to x1. cut: pocket outlines. slot: a shaft center, and the way it opens."""
    s = shape.simplify(.008)
    b = f"  param thick = {i(abs(x1 - x0))} in 0.06..0.5 inch \"Thickness\"\n" + (f"  // why: {why}\n" if why else "")
    b += f"  sketch outline_plan on yz({i(min(x0, x1))}) {{\n    outline = polygon([{', '.join(pt(q) for q in ring(s.exterior))}])\n  }}\n  plate = extrude(outline_plan, thick)\n"
    if cut: b += "  // Pockets between the ribs, to save weight\n  sketch pocket_plan on yz {\n" + "".join(f"    p{k} = polygon([{', '.join(pt(q) for q in ring(g.exterior))}])\n" for k, g in enumerate(cut)) + "  }\n  pockets = cut(pocket_plan)\n"
    kinds = {}
    for q, d, what in holes: kinds.setdefault((what, d), []).append(q)
    for (what, d), qs in kinds.items():
        key = what.lower().replace(" ", "_").replace("-", "_")
        b += f"  // {what[0].upper() + what[1:]}\n  sketch {key}_plan on yz {{ dots = repeat(circle(d: {i(d)}), at: [{', '.join(pt(q) for q in qs)}]) }}\n  {key} = cut({key}_plan)\n"
    for k, (a, c, w) in enumerate(slots):
        b += f"  // Slot for adjusting\n  sketch slot_{k}_plan on yz {{ s = stroke([{', '.join(pt(q) for q in a)}], width: {i(w)}) }}\n  slot_{k} = cut(slot_{k}_plan)\n"
    if slot:
        q, (dx, dz) = slot; nx, nz = -dz, dx; w = .75
        b += f"  // Open to one side, so the plate comes off the shaft sideways once its collar screws are out\n  sketch back_slot_plan on yz {{ gap = polygon([{', '.join(pt((q[0] + u * dx + v * nx, q[1] + u * dz + v * nz)) for u, v in ((0, -w), (3, -w), (3, w), (0, w)))}]) }}\n  back_slot = cut(back_slot_plan)\n"
    part(name, title, how, b)


def prism(name, title, how, pts, x0, x1, holes=(), why="", param="Width"):
    b = f"  param width = {i(x1 - x0)} in 0.1..30 inch \"{param}\"\n" + (f"  // why: {why}\n" if why else "") + f"  // One outline, pushed through its width\n  sketch side on yz({i(x0)}) {{ outline = polygon([{', '.join(pt(q) for q in pts)}]) }}\n  body = extrude(side, width)\n"
    for k, (q, d) in enumerate(holes): b += f"  // Bore {k + 1}\n  sketch bore_{k}_plan on yz {{ dot = circle(d: {i(d)}, center: {pt(q)}) }}\n  bore_{k} = cut(bore_{k}_plan)\n"
    part(name, title, how, b)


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
        """at is (design X, robot X, Z)."""
        kind = "assembly" if file.endswith(".asm") or file.endswith(".step") else "part"
        args = "".join(f", {a}: {b}" for a, b in par.items())
        self.rows.append(f"  use {k} = {kind}(\"{file}\"{args})\n  frame {k}_at = place(origin: {pt(at)}, z: {z}, x: {x})\n  joint {k}_seat = fixed({k}_at, {k}.{frame}{', same_way: true' if same else ''})")
    def both(self, k, file, at, z=UP, x=RIGHT, **o):
        """The same bought part on both sides, mirrored in place but not in shape."""
        flip = lambda v: {RIGHT: LEFT, LEFT: RIGHT}.get(v, v)
        self.put(k + "_right", file, at, z, x, **o); self.put(k + "_left", file, (-at[0], *at[1:]), flip(z), flip(x) if flip(z) == z else x, **o)
    def line(self, t): self.rows.append("  " + t)
    def save(self): write(self.name + ".asm", f"partdown 3\n// {self.note}\nassembly \"{self.title}\" {{\n" + "\n".join(self.rows) + "\n}")


# ---- Bought parts, from the makers' own files
def bought(name, title, step, color, mass, at="[0, 0, 0]", z=UP, x=RIGHT, note="The maker's own file"):
    write(name + ".part", f"""partdown 3
part "{title}" {{
  // {note}
  bought
  color "{color}"
  mass {mass}
  body = import("{step}.step", origin: place(origin: {at}, z: {z}, x: {x}))
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
KIT = "AndyMark's own file, less its screws, nuts and bearing balls. The hook plane is YZ, and the tube's middle is the origin"
bought("winch_kit", "Climber in a box winch kit, 2 in (AndyMark am-4664)", "am_4664_winch", "#b9bec4", "1 lb", note=KIT)
bought("bearing_kit_20", "Climber in a box bearing kit, 2.0 to 1.5 in (AndyMark am-4662)", "am_4662_bearing", "#b9bec4", "0.75 lb", note=KIT)
bought("bearing_kit_15", "Climber in a box bearing kit, 1.5 to 1.0 in (AndyMark am-4661)", "am_4661_bearing", "#b9bec4", "0.65 lb", note=KIT)
bought("slider_15", "Slider blocks for the 1.5 in tube (AndyMark am-4631)", "am_4631_slider", "#e8e8e2", "0.08 lb", note=KIT)
bought("slider_10", "Slider blocks for the 1.0 in tube (AndyMark am-4630)", "am_4630_slider", "#e8e8e2", "0.06 lb", note=KIT)
bought("bearing_1375", "Flanged bearing, 1/2 in rounded hex", "bearing_1375", "#8d9298", "24 g", note="From the team's owned parts library")
bought("wheel_3in", "Compliant wheel, 3 x 1 in (AndyMark am-3946)", "wheel_3in", "#2e7d46", "90 g", note="From the team's owned parts library")
bought("wheel_4in", "Stealth wheel, 4 x 1 in, 1/2 in hex", "wheel_4in", "#33363a", "0.25 lb", note="From the team's owned parts library")
bought("shaft_collar", "MAXSpline shaft collar, two piece (REV-21-2581)", "shaft_collar", "#1d1f22", "81 g", note="From the team's owned parts library")
bought("pdh", "Power hub, REV PDH", "pdh", "#2c2f34", "540 g", note="From the team's owned parts library")
write("x60.part", """partdown 3
part "Kraken X60 motor (WCP-0940)" {
  // The drivetrain's own file. The origin is the front face, and Z points out along the shaft
  bought
  color "#404040"
  mass 1.2 lb
  motor = import("kraken_x60.step")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("maxspline.part", """partdown 3
part "MAXSpline shaft (REV-21-2520)" {
  // The team's own part from the owned parts library, cut to length. X runs along it
  bought
  material "6061-T6"
  color "#3a3d42"
  param length = 26.4 inch in 1..28.75 inch "Cut length"
  stock = import("maxspline.step", origin: place(origin: [0, 14.375 inch, 0], z: [0, 0, 1], x: [0, 1, 0]))
  end_a = split(by: yz(length / 2), half: 0)
  end_b = split(by: yz(-length / 2), half: 1)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("gearbox.part", """partdown 3
part "STAND-IN - REV MAXPlanetary" {
  // rough: the outside size only, measured from REV's input stage, cartridge and hex output. The ratio is in the assembly
  bought
  color "#33363b"
  param stages: count = 1 in 1..3 "Cartridges"
  mass 430 g + (stages - 1) * 150 g
  let length = 1.54 inch + stages * 0.5 inch
  // Housing, 2.44 x 2 in
  sketch housing_plan on xy { outline = rect(2.44 inch, 2 inch, corner: 0.2 inch) }
  housing = extrude(housing_plan, length)
  // Room for the motor's shaft, and the 1/2 in hex output bore
  sketch shaft_room_plan on xy(length) { round = circle(d: 0.56 inch) }
  shaft_room = cut(shaft_room_plan, depth: 0.5 inch)
  sketch motor_room_plan on xy(1.5 inch) { round = circle(d: 0.9 inch) }
  motor_room = cut(motor_room_plan, depth: 1.5 inch)
  // #10-32 mounting holes on a 2 in circle
  screws = hole(housing.top, at: ring(center: [0, 0], d: 2 inch, count: 4, start: 45 deg), d: 0.159 inch, depth: 0.5 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame output_face = place(origin: [0, 0, length], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("belt.part", """partdown 3
part "Timing belt, 5 mm HTD, 9 mm wide" {
  // rough: a smooth loop. The teeth are left out
  material "Neoprene" (density: 1250 kg/m3)
  color "#17181a"
  bought
  param a = 1.25 inch in 0.3..8 inch "Pitch diameter at the origin"
  param b = 1.25 inch in 0.3..8 inch "Pitch diameter at the other end"
  param centers = 6 inch in 1..40 inch "Center distance"
  let t = 0.12 inch
  // Runs around two circles on the YZ plane, from the origin along +Y
  sketch run on yz {
    outer = slot(from: [0, 0], to: [centers, 0], width: a + t, end_width: b + t)
    inner = slot(from: [0, 0], to: [centers, 0], width: a - t, end_width: b - t)
    outline = outer - inner
  }
  belt = extrude(run, 9 mm, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("pulley.part", """partdown 3
part "Printed pulley, 5 mm HTD" {
  // rough: a smooth rim at the belt's inner size. Cut the real teeth before printing
  material "PA-CF nylon" (density: 1150 kg/m3)
  color "#24272c"
  made by print
  param teeth: count = 20 in 14..60 "Teeth"
  param width = 9.2 mm in 9..16 mm "Belt width"
  param bore = 0.55 inch in 0.3..2.1 inch "Hole for the shaft"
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
write("tube.part", """partdown 3
part "Box tube with #10 hole grid" {
  // WCP's pre-drilled tube, 2 x 1 or 1 x 1, drawn so that it can be cut to any length. X runs along it, Z is its taller side
  material "6061-T6"
  color "#c9cdd2"
  bought
  or made by saw then drill
  param length = 31 inch in 1..47 inch "Cut length"
  param tall = 1 inch in 1..2 inch "Taller side"
  param wall = 0.0625 inch in 0.03..0.125 inch "Wall"
  param axles: count = 0 in 0..1 "Axle hole: 0 is off, 1 is on"
  param axle = 0 inch in -23..23 inch "Axle from the middle"
  let holes = floor((length - 0.4 inch) / 0.5 inch) + 1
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
  // Hole for an axle. With axles off it stays as small as the grid
  sketch axle_plan on xz { dots = circle(d: 0.19 inch + axles * 0.37 inch, center: [axle * axles, 0]) }
  axle_holes = cut(axle_plan)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("square_tube.part", """partdown 3
part "Climber tube, 1/16 in wall (AndyMark)" {
  // From the climber kit, cut to length. Z runs along it. Match drill it from the kit's plates, as AndyMark's guide says
  material "6061-T6"
  color "#c9cdd2"
  bought
  or made by saw then drill
  param length = 25 inch in 2..30 inch "Cut length"
  param size = 2 inch in 1..2 inch "Outside"
  sketch section on xy { outline = rect(size, size) - rect(size - 0.125 inch, size - 0.125 inch) }
  tube = extrude(section, length)
  // The winch kit's one bolt that goes through the tube
  param bolt: count = 0 in 0..1 "Winch kit bolt: 0 is off, 1 is on"
  sketch bolt_plan on yz { dot = circle(d: 0.02 inch + bolt * 0.181 inch, center: [0.38 inch, 5.875 inch]) }
  bolt_hole = cut(bolt_plan)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("plug.part", """partdown 3
part "Tube plug, #10-32" {
  // rough: a plain block the size of WCP's plugs (WCP-2066, 2067 and 2069). Y points into the tube
  material "6061-T6"
  color "#9aa0a6"
  bought
  param tall = 0.74 inch in 0.7..1.9 inch "Taller side"
  param wide = 0.74 inch in 0.7..0.9 inch "Other side"
  param two: count = 0 in 0..1 "Screws: 0 is one, 1 is two"
  sketch section on xz { outline = rect(tall, wide) }
  plug = extrude(section, 0.75 inch, down: true)
  // Tapped for the screws through the part that the tube ends on
  taps = hole(plug.front, at: [[-0.5 inch * two, 0], [0.5 inch * two, 0]], d: 0.159 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("standoff.part", """partdown 3
part "Standoff, 3/8 in rounded hex, tapped #10-32" {
  // X runs along it
  material "7075-T6"
  color "#1b1c1f"
  bought
  or made by saw then thread
  param length = 10.5 inch in 0.5..14 inch "Length"
  sketch section on yz { hex = ngon(6, across: 0.375 inch) - circle(d: 0.159 inch) }
  body = extrude(section, length, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("roller_plug.part", """partdown 3
part "Printed roller plug" {
  material "PA-CF nylon" (density: 1150 kg/m3)
  color "#24272c"
  made by print
  param tube_bore = 1.87 inch in 1..3 inch "Inside of the roller tube"
  param depth = 1 inch in 0.5..2 inch "Depth in the tube"
  // Plug with a hole for the 1/2 in hex shaft
  sketch plug_plan on yz { ring = circle(d: tube_bore) - circle(d: 0.56 inch) }
  plug = extrude(plug_plan, depth, both: true)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
PITCH = 5 / 25.4
pd = lambda t: t * PITCH / math.pi
def belt_length(t1, t2, cc): return 2 * cc / PITCH + (t1 + t2) / 2 + ((t2 - t1) / (2 * math.pi)) ** 2 * PITCH / cc
def belt_center(t1, t2, near):
    """The center distance nearest to `near` for a belt whose tooth count is a multiple of 5."""
    best = None
    for L in range(40, 400, 5):
        lo, hi = .5, 60
        for _ in range(60):
            m = (lo + hi) / 2
            if belt_length(t1, t2, m) < L: lo = m
            else: hi = m
        if best is None or abs(lo - near) < abs(best[0] - near): best = (lo, L)
    return best
NOTE = {}
def toward(a, b, d): L = math.dist(a, b); return a[0] + (b[0] - a[0]) * d / L, a[1] + (b[1] - a[1]) * d / L
def run(A, k, a, b, x, t1, t2):
    """A belt from point a to point b at design X x."""
    L = math.dist(a, b); t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    A.put(k, "belt.part", (x, *a), z=f"[0, {-t[1]:.6f}, {t[0]:.6f}]", a=i(pd(t1)), b=i(pd(t2)), centers=i(L))
    NOTE[k] = f"{t1}T to {t2}T, {belt_length(t1, t2, L):.2f} teeth, {L:.3f} in"
ring_of = lambda c, r, k, a0=45: [(c[0] + r * math.cos(math.radians(a0 + 360 * q / k)), c[1] + r * math.sin(math.radians(a0 + 360 * q / k))) for q in range(k)]
gear_holes = lambda c: [(q, .201, "gearbox screws") for q in ring_of(c, 1, 4)] + [(c, 1.2, "gearbox nose")]
x44_holes = lambda c: [(q, .201, "motor screws") for q in ring_of(c, .6875, 6, 30)] + [(c, .8, "motor pilot")]
x60_holes = lambda c: [(q, .201, "motor screws") for q in ring_of(c, 1, 4)] + [(c, .8, "motor pilot")]
collar_holes = lambda q, a=0: [((q[0] + y * math.cos(a) - z * math.sin(a), q[1] + y * math.sin(a) + z * math.cos(a)), .201, "collar screws") for z in (-1, 1) for y in (-.5, 0, .5)]   # REV-21-2581
def bearing(A, k, x, p, out, thick=.25):
    """x is the plate's inner face. The flange, 1/4 in up the bearing, lands on the far face."""
    A.put(k, "bearing_1375.part", (x + (1 if out > 0 else -1) * (thick - .25), *p), z=RIGHT if out > 0 else LEFT, x=FRONT)
def shaft(A, k, a, b, p): A.put(k, "wcp_0914.part", ((a + b) / 2, *p), frame="middle", length=i(b - a))

# ---- Where things stand. Design X of each layer, for the right side
TELE_X, ARM_X = 9.0, 11.25
PLATE = .125                                    # shooter and hopper plates
SP = 5.25                                       # inside of the shooter plates
HP = 9.225                                      # inside of the hopper plates, which end flush with the arm posts at 9.35
CROSS_ARM, CROSS_TELE = -4.5, 2.0               # cross tubes, on the rails' hole grid
WINCH_Z = 6.25                                  # clears the swerve gearboxes, whose tops are at 6.16
POST_R, POST_F = (2.0, 3.75, 23.75), (13.5, 3.75, 21.25)
IN, PV = Y.IN_PIVOT, Y.PIVOT
FEED, FLY = Y.FEED, (Y.FLY[0], round(Y.FLY[1], 3))

# ---- Frame: what ties the mechanisms to the drivetrain
fr = Asm("frame", "FRAME, cross tubes, posts and arm towers", "Everything here bolts to the drivetrain's rails")
fr.put("cross_arm", "tube.part", (0, CROSS_ARM, 2.75), frame="middle", length=i(24.5), tall="2 inch", wall="0.125 inch")
fr.put("cross_telescope", "tube.part", (0, CROSS_TELE, 2.75), frame="middle", length=i(25), tall="2 inch", wall="0.125 inch")
def plug(A, k, at, into, tall=UP, **o):
    """at: where the tube ends. into: the way into the tube."""
    A.put(k, "plug.part", at, z={RIGHT: FRONT, LEFT: FRONT, UP: RIGHT, "[0, 0, -1]": RIGHT, FRONT: RIGHT, "[0, -1, 0]": RIGHT}[into], x="[%s]" % ", ".join(n(v) for v in cross(into, {RIGHT: FRONT, LEFT: FRONT, UP: RIGHT, "[0, 0, -1]": RIGHT, FRONT: RIGHT, "[0, -1, 0]": RIGHT}[into])), **o)
def cross(a, b):
    a, b = ([float(v) for v in t.strip("[]").split(",")] for t in (a, b)); return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]
for nm, x, e in (("arm", CROSS_ARM, 12.25), ("telescope", CROSS_TELE, 12.5)):
    plug(fr, f"plug_{nm}_right", (e, x, 2.75), LEFT, tall="1.74 inch", two=1); plug(fr, f"plug_{nm}_left", (-e, x, 2.75), RIGHT, tall="1.74 inch", two=1)
def post(A, k, x, px, z0, z1, wall="0.0625 inch", **o):
    A.both(k, "tube.part", (x, px, (z0 + z1) / 2), z=FRONT, x=UP, frame="middle", length=i(z1 - z0), wall=wall, **o)
    for s, g in (("right", 1), ("left", -1)): plug(A, f"{k}_plug_{s}", (g * x, px, z0), UP)
post(fr, "arm_post", ARM_X - 1.4, CROSS_ARM, 3.75, 10.25, "0.125 inch", axles=1, axle=i(PV[1] - 7.0))
POST_X = 6.0 - .125
post(fr, "shooter_post_rear", POST_X, *POST_R, "0.125 inch")
post(fr, "shooter_post_front", POST_X, *POST_F, "0.125 inch")
# Side to side bracing of the shooter's uprights (Travis, 2027-01-02): foot gussets, two cross tubes and a brace plate
def flat_xz(name, title, shape, y0, holes, cut=(), why=""):
    """A flat 1/8 in plate in the front plane. Its middle is at Y y0."""
    row = lambda g: ", ".join(pt(q) for q in ring(g))
    b = f"  // why: {why}\n  sketch outline_plan on xz({i(FLAT * y0)}) {{ outline = polygon([{row(shape.simplify(.008).exterior)}]) }}\n  plate = extrude(outline_plan, 0.125 inch, both: true)\n"
    if cut: b += "  // Pockets between the ribs, to save weight\n  sketch pocket_plan on xz {\n" + "".join(f"    p{k} = polygon([{row(g.exterior)}])\n" for k, g in enumerate(cut)) + "  }\n  pockets = cut(pocket_plan)\n"
    part(name, title, ALU, b + f"  // Screws, #10\n  sketch screws_plan on xz {{ dots = repeat(circle(d: 0.201 inch), at: [{', '.join(pt(q) for q, _, _ in holes)}]) }}\n  screws = cut(screws_plan)\n")
FLAT = -1                                        # the xz plane faces back, toward -Y
for nm, y0, xs in (("front", 12.9375, (4.5, 6.5)), ("rear", 1.4375, (4.25, 6.75))):
    gh_ = [((x, z), .201, "") for x in xs for z in (2.25, 3.25)] + [((POST_X, z), .201, "") for z in (5.5, 7.5, 9.5)]
    wires_ = [(6.72, 3.75), (6.3, 6.4)], [(5.45, 7.0), (5.3, 3.55)]                     # leaves room for the main battery wire, a CAN wire and the left flywheel's wires
    g_ = Polygon([(xs[0] - .35, 1.9), (xs[1] + .35, 1.9), (xs[1] + .35, 3.45)] + wires_[0] + [(6.3, 9.9), (5.45, 9.9)] + wires_[1] + [(xs[0] - .35, 3.55)])
    flat_xz(f"foot_gusset_{nm}", "Foot gusset for a shooter post, 1/8 in aluminum", soften(g_, .12), y0, gh_, why="one screw in a tube plug lets the post rock sideways. Its feet are screws 2 in or more apart")
fr.own("foot_gusset_front", "foot_gusset_rear", mirror=True)
TIES = (13.5, 20.5)                              # the lower one leaves the battery room to lift out over the bumper
for nm, z in zip(("low", "high"), TIES):
    fr.put(f"front_tie_{nm}", "tube.part", (0, POST_F[0], z), frame="middle", length=i(2 * SP)); plug(fr, f"front_tie_{nm}_plug_right", (SP, POST_F[0], z), LEFT); plug(fr, f"front_tie_{nm}_plug_left", (-SP, POST_F[0], z), RIGHT)
bh = [((x, z), .201, "") for x in (-4, -1.5, 1.5, 4) for z in TIES]
bs = box(-5.15, TIES[0] - .4, 5.15, TIES[1] + .4).buffer(-.3).buffer(.3)
bn = {f"{a}{b}": ((x, z), .3) for a, z in zip("lh", TIES) for b, x in enumerate((-4, -1.5, 1.5, 4))}; bn["c"] = ((0, sum(TIES) / 2), .3)
flat_xz("front_brace", "Front brace plate, 1/8 in aluminum", bs, 12.9375, bh, pockets(bs, bh, bn, [("l0", "c"), ("l3", "c"), ("h0", "c"), ("h3", "c")], edge=.28), why="keeps the two front posts and their ties square, so the shooter can't rack sideways")
fr.own("front_brace")
# Arm tower: one plate carries the arm's axle, the back stop, the intake's pivot and its stow stop
STOP = Y.arm_pt(Y.OFF - 1.25, Y.STOP_V, Y.ARM_BACK); STOPS = [Y.arm_pt(Y.OFF - 1.25, Y.STOP_V + d, Y.ARM_BACK) for d in (-.5, .5)]
STOW_STOP = (-8.3, 17.9)
ROW = [(x, z) for x in (-6, -5, -4, -3, -2) for z in (2.25, 3.25)]
LEAF = (-1.9, 13.2)                              # where the front leaf spring bolts on
mod = box(-15, 0, -6.3, 6.25)                    # the swerve module behind it
tower = unary_union([hull(((-6.1, 2.3), .4), ((-1.9, 2.3), .4), ((-1.9, 3.3), .4), ((-6.1, 3.3), .4)), hull(((-5.9, 3.3), .6), ((-2.1, 3.3), .6), (PV, .95)),
                     hull((IN, 1.17), (PV, .95)), hull((PV, .95), *[(q, .62) for q in STOPS]), hull((STOPS[1], .62), (STOPS[0], .62), (STOW_STOP, .62)), hull((IN, 1.17), (STOW_STOP, .5)), hull((PV, .95), (LEAF, .45)), hull((STOPS[0], .62), (LEAF, .45))])
tower = soften(Polygon(tower.exterior).difference(mod).difference(box(-20, -5, 5, 1.85)), .25)
tower = max(getattr(tower, "geoms", [tower]), key=lambda g: g.area)
LEAF_H = [(LEAF[0] - .15, LEAF[1] + .05), (LEAF[0] - .65, LEAF[1] + .05)]
th = [(q, .201, "rail screws") for q in ROW] + [(PV, 1.126, "arm axle bearing"), (IN, 1.854, "MAXSpline bearing"), *[(q, .201, "stop tube screws") for q in STOPS]] + [((STOW_STOP[0] + d, STOW_STOP[1]), .201, "stow stop screws") for d in (-.25, .25)] + [(q, .201, "leaf spring screws") for q in LEAF_H]
tn = {"rail0": ((-6, 3.25), .5), "rail1": ((-2, 3.25), .35), "pv": (PV, 1.05), "in": (IN, 1.3), "stop": (STOP, .9), "stow": (STOW_STOP, .5), "leaf": (LEAF, .4)}
tower_cut = pockets(tower, th, tn, [("in", "pv"), ("pv", "stop"), ("stop", "stow"), ("in", "stow"), ("in", "stop"), ("pv", "leaf"), ("stop", "leaf"), ("rail0", "pv"), ("rail1", "pv")], rib=.85, edge=.6, corner=.25, extra=[hull(((-6, 2.25), .3), ((-2, 3.25), .3), ((-6, 3.25), .3), ((-2, 2.25), .3))])
plate("arm_tower", "Arm tower, 1/4 in aluminum", ALU7, tower, 12.25, 12.5, th, tower_cut, why="one plate carries the arm's axle, its stops and the intake's pivot, so the landing on the old bar goes straight into the side rail")
fr.own("arm_tower", mirror=True)
# Each stop is a short 2x1 tube held at both ends, by the tower outside and the hopper plate inside. Its flat side meets the tipped arm (Travis, 2027-01-02)
ab = math.radians(Y.ARM_BACK); sv = (-math.sin(ab), math.cos(ab)); sn_ = (sv[1], -sv[0])        # along the arm, and toward it
sdir = lambda v, s=1: f"[0, {s * v[0]:.6f}, {s * v[1]:.6f}]"
S0, S1 = HP + PLATE, 12.25
for s, g in (("right", 1), ("left", -1)):
    fr.put(f"stop_tube_{s}", "tube.part", (g * (S0 + S1) / 2, *STOP), z=sdir(sv), frame="middle", length=i(S1 - S0), tall="2 inch")
    for nm, x, q in (("out", S1, g), ("in", S0, -g)): fr.put(f"stop_plug_{nm}_{s}", "plug.part", (g * x, *STOP), z=sdir((-sv[1], sv[0]), q), x=sdir(sv), tall="1.74 inch", two=1)
sp_ = lambda a, b: (STOP[0] + a * sn_[0] + b * sv[0], STOP[1] + a * sn_[1] + b * sv[1])
part("back_stop", "Back stop pad, print thicker or thinner to adjust", PADS, f"""  // why: the balance point is a guess. This pad's thickness moves the next bar on or off the telescope's line
  sketch pad_plan on yz(9.7 inch) {{ pad = polygon([{', '.join(pt(sp_(a, b)) for a, b in ((.5, -.95), (.75, -.95), (.75, .95), (.5, .95)))}]) }}
  pad = extrude(pad_plan, 2.45 inch)
""")
fr.own("back_stop", mirror=True)
fr.own("stow_stop", mirror=True)
# Leaf spring: the arm leans on it, and the bar can push the arm 6 degrees past it
a0 = Y.arm_pt(Y.OFF + .5, 6.5); a1 = Y.arm_pt(Y.OFF + .5, 8.6)
part("arm_leaf", "Front leaf spring, 1/8 in polycarbonate", POLY, f"""  // why: holds the arm at its forward angle, and gives when a bar pushes the arm aside
  // rough: its thickness is a guess. Cut a few and keep the one that gives 6 degrees
  let w = 0.125 inch
  sketch strip on yz(10.75 inch) {{ leaf = stroke([{pt((a0[0] + .07, a0[1]))}, {pt((a1[0] + .07, a1[1]))}], width: w) }}
  leaf = extrude(strip, 1 inch)
  // Foot that bolts to the tower
  sketch foot_plan on yz(11.75 inch) {{ foot = polygon([{', '.join(pt(q) for q in ((LEAF_H[1][0] - .3, LEAF[1] - .3), (a0[0] + .14, LEAF[1] - .3), (a0[0] + .14 + (a1[0] - a0[0]) * .2, a0[1]), (LEAF_H[1][0] - .3, LEAF[1] + .4)))}]) }}
  foot = extrude(foot_plan, 0.5 inch)
""") if False else None
bear = lambda A, k, x, p: (A.put(k + "_right", "rev_29_3295.asm", (x, *p), z=RIGHT, x=FRONT, frame="middle"), A.put(k + "_left", "rev_29_3295.asm", (-x, *p), z=LEFT, x=FRONT, frame="middle"))
bear(fr, "intake_bearing", 12.421, IN)
for s, g in (("right", 1), ("left", -1)):
    shaft(fr, f"arm_axle_{s}", *sorted((g * 9.3, g * 12.55)), PV)
    bearing(fr, f"arm_axle_bearing_{s}", g * 12.25, PV, g)
fr.line(f"// Where the other mechanisms join\n  frame arm_axis = place(origin: {pt((0, *PV))}, z: {RIGHT}, x: {FRONT})\n  frame intake_axis = place(origin: {pt((0, *IN))}, z: {RIGHT}, x: {FRONT})")
fr.save()

# ---- Telescopes
TX = Y.TUBE_X
def hook(name, place, x0):
    """Hook plate in the 2D sketch's shape. place turns a point relative to the bar into a robot point."""
    s = Polygon([place(q) for q in Y.HOOK]).buffer(-.06, 6).buffer(.06, 6)
    c = Y.OFF
    hs = [(place((c, z)), .201, "tube screws") for z in (-.5, .5, 1.5)] + [(place((-.35, 1.35)), .201, "spacer screws"), (place((.55, 2.55)), .201, "spacer screws"), (place((1.15, 3.55)), .201, "spacer screws")]
    plate(name, "Hook plate, 1/8 in aluminum", ALU7, s, x0, x0 + .125, hs, why="AndyMark's hook sticks out further, and the robot would have to move 3 to 4 in aside to pass the next bar. This one needs 1.8 in")
    return [h[0] for h in hs[3:]]
def hook_set(A, name, place, x):
    """Two plates with spacers between them, on both sides of a 1 in tube at design X x."""
    sp = hook(name + "_outer", place, x + .5); hook(name + "_inner", place, x - .625)
    A.own(name + "_outer", name + "_inner", mirror=True)
    for k, q in enumerate(sp):
        for s, g in (("right", 1), ("left", -1)): A.put(f"{name}_spacer_{k}_{s}", "standoff.part", (g * x, *q), length=i(1.0))
to = Asm("telescope_outer", "TELESCOPES, fixed stage and winches", "AndyMark Climber in a Box kits, am-4668, with a Kraken X60 on each winch")
TOP2, GAP = 28.5, 2.4
MID0, IN0 = WINCH_Z + 1.85, WINCH_Z + 2.35          # bottoms of the inner tubes, just above the winch kit's bolt when they are down
for s, g in (("right", 1), ("left", -1)):
    to.put(f"tube_2in_{s}", "square_tube.part", (g * TELE_X, TX, 1.875), length=i(TOP2 - 1.875), size="2 inch", bolt=1)
    gx = g * (TELE_X - 1.125)
    to.put(f"gearbox_{s}", "gearbox.part", (gx - g * 2.04, TX + 2.44, WINCH_Z + 1.5), z=RIGHT if g > 0 else LEFT, x=FRONT, stages=1)
    to.put(f"winch_motor_{s}", "x60.part", (gx - g * 2.04, TX + 2.44, WINCH_Z + 1.5), z=RIGHT if g > 0 else LEFT, x=FRONT)
    shaft(to, f"winch_shaft_{s}", *sorted((g * 7.45, g * 10.2)), (TX + 2.44, WINCH_Z + 1.5))
    for nm, z in (("low", 12.5), ("high", 24.5)):
        to.put(f"stub_{nm}_{s}", "tube.part", (g * (SP + PLATE + 8) / 2, TX, z), frame="middle", length=i(8 - SP - PLATE))
        plug(to, f"stub_{nm}_plug_a_{s}", (g * 8, TX, z), LEFT if g > 0 else RIGHT); plug(to, f"stub_{nm}_plug_b_{s}", (g * (SP + PLATE), TX, z), RIGHT if g > 0 else LEFT)
def kit(A, k, file, z):
    A.put(k + "_right", file + ".part", (TELE_X, TX, z)); A.put(k + "_left", file + ".part", (-TELE_X, TX, z), x=LEFT, mirror="yz")
kit(to, "winch", "winch_kit", WINCH_Z); kit(to, "bearings", "bearing_kit_20", TOP2 - 1.5)
to.line(f"frame slide_up = place(origin: {pt((0, TX, 0))}, z: {UP}, x: {RIGHT})")
to.save()
tm = Asm("telescope_middle", "TELESCOPES, middle stage", "Moves half as far as the hooks")
for s, g in (("right", 1), ("left", -1)): tm.put(f"tube_15_{s}", "square_tube.part", (g * TELE_X, TX, MID0), length=i(TOP2 + GAP - MID0), size="1.5 inch")
kit(tm, "bearings", "bearing_kit_15", TOP2 + GAP - 1.5); kit(tm, "sliders", "slider_15", MID0)
tm.line(f"frame slide_up = place(origin: {pt((0, TX, 0))}, z: {UP}, x: {RIGHT})")
tm.save()
ti = Asm("telescope_hooks", "TELESCOPES, hook stage", "Springs push it up, and the winch rope pulls it down")
for s, g in (("right", 1), ("left", -1)): ti.put(f"tube_10_{s}", "square_tube.part", (g * TELE_X, TX, IN0), length=i(35.5 - IN0), size="1 inch")
kit(ti, "sliders", "slider_10", IN0)
hook_set(ti, "telescope_hook", lambda q: (Y.BAR_X + q[0], Y.HOOK_LOW + q[1]), TELE_X)
ti.line(f"frame slide_up = place(origin: {pt((0, TX, 0))}, z: {UP}, x: {RIGHT})")
ti.save()

# ---- Tipping arms, drawn at their forward stop
ar = Asm("tipping_arms", "TIPPING ARMS", "Swing freely on one axle. The bar and the robot's own weight move them, no motor")
up = Y.turn((0, 1), -Y.ARM_FWD); ax_ = f"[0, {up[0]:.6f}, {up[1]:.6f}]"; az_ = f"[0, {up[1]:.6f}, {-up[0]:.6f}]"
LO, HI = -.9, Y.ARM + 2
for s, g in (("right", 1), ("left", -1)):
    ar.put(f"arm_tube_{s}", "tube.part", (g * ARM_X, *Y.arm_pt(Y.OFF, (LO + HI) / 2)), z=az_, x=ax_, frame="middle", length=i(HI - LO), wall="0.125 inch")
hub = soften(unary_union([hull((PV, .95), (Y.arm_pt(Y.OFF, -.5), .45), (Y.arm_pt(Y.OFF, 3.2), .45))]), .2)
hh = [(PV, 1.126, "axle bearing")] + [(Y.arm_pt(Y.OFF, v), .201, "arm screws") for v in (-.5, 1.0, 2.0, 3.0)]
for nm, x0 in (("outer", ARM_X + .5), ("inner", ARM_X - .75)): plate(f"arm_hub_{nm}", "Arm hub plate, 1/4 in aluminum", ALU7, hub, x0, x0 + .25, hh)
ar.own("arm_hub_outer", "arm_hub_inner", mirror=True)
for s, g in (("right", 1), ("left", -1)):
    bearing(ar, f"hub_bearing_outer_{s}", g * (ARM_X + .5), PV, g); bearing(ar, f"hub_bearing_inner_{s}", g * (ARM_X - .5), PV, -g)
hook_set(ar, "arm_hook", lambda q: Y.arm_pt(q[0], Y.ARM + q[1]), ARM_X)
ar.line(f"frame arm_axis = place(origin: {pt((0, *PV))}, z: {RIGHT}, x: {FRONT})")
ar.save()

# ---- Intake, drawn stowed
S_ = lambda p: Y.stow(p)
it = Asm("intake", "INTAKE", "One powered floor roller, an upper roller and a crash bar, like the 2026 robot. The crash bar's end lands on the bar the robot just left")
ccB, _ = belt_center(35, 35, math.dist(Y.ROLL, Y.ROLL2)); ROLL2 = toward(Y.ROLL, Y.ROLL2, ccB)
ccA, _ = belt_center(15, 45, 3.0); MOT = toward(ROLL2, (-22.3, 15.9), ccA)
tilt_ = math.atan2(1, .25); cb = Y.CRASH; cu = (math.cos(tilt_), math.sin(tilt_)); ci = (cu[1], -cu[0])      # along the crash bar's 2 in side, and toward the robot
TIE = (cb[0] + ci[0], cb[1] + ci[1])
sd_ = math.radians(-Y.STOW); R_ = lambda v: (v[0] * math.cos(sd_) - v[1] * math.sin(sd_), v[0] * math.sin(sd_) + v[1] * math.cos(sd_))
vec = lambda v: f"[0, {v[0]:.6f}, {v[1]:.6f}]"
side = unary_union([hull((Y.ROLL, .9), (cb, 1.25)), hull((IN, 1.5), (Y.ROLL, .8)), hull((IN, 1.5), (cb, 1.1))])
side = Polygon([S_(q) for q in ring(soften(side, .25).exterior)])
RL, CB = S_(Y.ROLL), S_(cb)
open_ = R_((1, 0))
MID = [S_(q) for q in ((-18.6, 8.2), (-19.2, 10.9))]
sh = [(RL, 1.126, "roller bearing"), (IN, 1.5, "pivot shaft")] + [(S_((cb[0] + k * cu[0], cb[1] + k * cu[1])), .201, "crash bar screws") for k in (-.5, .5)] + collar_holes(IN, sd_) + [(S_(q), .201, "down stop screws") for q in ((-15.3, 6.75), (-14.6, 6.75))]
# A printed rib on the outside of each plate. why: the plate alone buckles when the old bar pushes on it in the climb. The plate stays solid polycarbonate
RIBL = 11.2; ru = (CB[0] - IN[0], CB[1] - IN[1]); ru = (ru[0] / math.hypot(*ru), ru[1] / math.hypot(*ru))
rp = lambda a, b: (IN[0] + a * ru[0] - b * ru[1], IN[1] + a * ru[1] + b * ru[0])
rib_screws = [(rp(a, b), .201, "rib screws") for a, b in ((3.2, -.5), (3.2, .5), (5.8, -.5), (5.8, .5), (8.4, -.5), (8.4, .5), (10.8, -.5), (10.8, .5))]
sh += rib_screws
side = side.union(Polygon([S_(q) for q in ((-15.9, 7.3), (-15.8, 6.35), (-14.1, 6.35), (-13.4, 6.9), (-13.4, 7.6), (-15.9, 7.9))])); side = soften(side, .1)
# Solid 1/4 in polycarbonate, never lightened: the intake's plates go outside the robot (Travis, 2027-01-01)
plate("intake_side", "Intake side plate, 1/4 in polycarbonate", FLAT_POLY, side, 13.07, 13.32, sh, slot=(IN, open_), why="solid, since it goes outside the robot and takes hits. It lands on the old bar in the climb. It bolts to REV shaft collars and is open at the back, so it comes off with the shaft in place")
it.own("intake_side", mirror=True)
col_ = [q for q, _, _ in collar_holes(IN, sd_)]
foot_ = unary_union([MultiPoint(col_).convex_hull.buffer(.33, 8), Polygon([rp(.3, -1.33), rp(3.2, -.8), rp(RIBL, -.8), rp(RIBL, .8), rp(3.2, .8), rp(.3, 1.33)])])
gap_ = unary_union([disc(IN, .78), Polygon([rp(0, -.78), rp(-3, -.78), rp(-3, .78), rp(0, .78)])])
foot_ = foot_.difference(gap_).simplify(.01); web_ = Polygon([rp(.8, -.15), rp(RIBL, -.15), rp(RIBL, .15), rp(.8, .15)]).difference(gap_)
part("plate_rib", "Rib for the intake side plate, printed", PRINT, f"""  // why: keeps the polycarbonate plate from buckling. It is screwed on with the collar screws and 8 more, flat side down on the printer
  sketch foot_plan on yz(13.32 inch) {{ foot = polygon([{', '.join(pt(q) for q in ring(foot_.exterior))}]) }}
  foot = extrude(foot_plan, 0.2 inch)
  sketch web_plan on yz(13.32 inch) {{ web = polygon([{', '.join(pt(q) for q in ring(web_.exterior))}]) }}
  web = extrude(web_plan, 0.6 inch)
  sketch screws_plan on yz {{ dots = repeat(circle(d: 0.201 inch), at: [{', '.join(pt(q) for q in col_ + [q for q, _, _ in rib_screws])}]) }}
  screws = cut(screws_plan)
""")
it.own("plate_rib", mirror=True)
pad = box(STOW_STOP[0] - .55, STOW_STOP[1] - .65, STOW_STOP[0] + .55, STOW_STOP[1] + .65).difference(side.buffer(.01)).exterior
part("stow_stop", "Intake stow stop", PADS, f"""  // Pad that the intake's side plate rests on when it is folded up
  sketch pad_plan on yz(12.5 inch) {{ pad = polygon([{', '.join(pt(q) for q in ring(pad))}]) }}
  pad = extrude(pad_plan, 0.8 inch)
  screws = hole(pad.left, at: [[{i(-STOW_STOP[0] + .25)}, {i(STOW_STOP[1])}], [{i(-STOW_STOP[0] - .25)}, {i(STOW_STOP[1])}]], d: 0.201 inch)
""")
part("down_stop", "Intake down stop, rests on the bumper", PADS, f"""  // Pad on each side plate. why: a hit on the lowered intake goes into the bumper, not into the gearbox
  sketch pad_plan on yz(12.55 inch) {{ pad = polygon([{', '.join(pt(S_(q)) for q in ((-15.8, 5.8), (-14.1, 5.8), (-14.1, 7.05), (-15.8, 7.05)))}]) }}
  pad = extrude(pad_plan, 0.5 inch)
  sketch screws_plan on yz {{ dots = repeat(circle(d: 0.201 inch), at: [{', '.join(pt(S_(q)) for q in ((-15.3, 6.75), (-14.6, 6.75)))}]) }}
  screws = cut(screws_plan)
""")
it.own("down_stop", mirror=True)
it.put("pivot_shaft", "maxspline.part", (0, *IN), z=vec(R_((0, 1))), length=i(26.5))
for s, g in (("right", 1), ("left", -1)): it.put(f"collar_{s}", "shaft_collar.part", (g * 12.82, *IN), z=vec(R_((0, 1))), x=vec(R_((-1, 0))))
it.put("crash_bar", "tube.part", (0, *CB), z=vec(R_(cu)), frame="middle", length=i(26.14), tall="2 inch")
part("roller_block", "Upper roller mount, printed", PRINT, """  // why: replaces a 14 in tube. Two screws go through it into nut strip in the crash bar, and two hold the roller plate
  sketch body_plan on yz { body = rect(1 inch, 1 inch, corner: 0.1 inch) }
  block = extrude(body_plan, 2.2 inch)
  sketch bar_plan on xz { dots = repeat(circle(d: 0.201 inch), at: [[0.6 inch, 0], [1.6 inch, 0]]) }
  bar_screws = cut(bar_plan)
  // For #10-32 heat-set inserts
  inserts = hole(block.left, at: [[0, 0.3 inch], [0, -0.3 inch]], d: 0.25 inch, depth: 0.45 inch)
""")
for s, g in (("right", 1), ("left", -1)): it.put(f"roller_block_{s}", "roller_block.part", (g * 7.1, *S_(TIE)), z=vec(R_(cu)), x=LEFT if g > 0 else RIGHT)
it.put("roller_tube", "wcp_1278.part", (0, *RL), frame="middle", length=i(25.4))
for s, g in (("right", 1), ("left", -1)):
    it.put(f"roller_plug_{s}", "roller_plug.part", (g * 11.65, *RL)); shaft(it, f"roller_stub_{s}", *sorted((g * 10.4, g * 13.3)), RL); bearing(it, f"roller_bearing_{s}", g * 13.32, RL, -g)
R2, MO, TI = S_(ROLL2), S_(MOT), S_(TIE)
inner = Polygon([S_(q) for q in ring(soften(unary_union([hull((TIE, .65), (ROLL2, .72)), hull((TIE, .65), (MOT, 1.0)), hull((ROLL2, .72), (MOT, 1.0))]), .2).exterior)])
bar_cut = Polygon([S_((cb[0] + a * cu[0] + b * ci[0], cb[1] + a * cu[1] + b * ci[1])) for a, b in ((-1.5, -1), (1.5, -1), (1.5, .53), (-1.5, .53))])
inner = inner.difference(bar_cut)
ih = [(R2, 1.126, "roller bearing")] + [(S_((TIE[0] + a * cu[0], TIE[1] + a * cu[1])), .201, "mount screws") for a in (-.3, .3)]
for nm, x0, more in (("intake_inner_left", -7.35, x44_holes(MO)), ("intake_inner_right", 7.1, [])): plate(nm, "Upper roller plate, 1/4 in polycarbonate", FLAT_POLY, inner, x0, x0 + .25, ih + more)
it.own("intake_inner_left", "intake_inner_right")
shaft(it, "upper_shaft", -7.98, 7.45, R2)
for w in range(6): it.put(f"upper_wheel_{w}", "wheel_3in.part", (-5.15 + 2.1 * w, *R2), z=FRONT, x=UP)
bearing(it, "upper_bearing_left", -7.1, R2, -1); bearing(it, "upper_bearing_right", 7.1, R2, 1)
it.put("roller_motor", "kraken_x44.part", (-7.35, *MO), z=RIGHT, x=FRONT)
it.put("motor_pulley", "pulley.part", (-6.7, *MO), teeth=15, bore=i(.4)); it.put("upper_pulley", "pulley.part", (-6.7, *R2), teeth=45); run(it, "motor_belt", MO, R2, -6.7, 15, 45)
it.put("upper_pulley_out", "pulley.part", (-7.7, *R2), teeth=35); it.put("roller_pulley", "pulley.part", (-7.7, *RL), teeth=35, bore=i(2.0)); run(it, "roller_belt", R2, RL, -7.7, 35, 35)
G60 = 2.0; PIN = (IN[0] + .6, IN[1] - math.sqrt(G60 ** 2 - .36))
it.put("pivot_gear", "rev_21_3024.asm", (6.98, *IN), z=RIGHT, x=vec(R_((math.cos(math.pi / 6), math.sin(math.pi / 6)))), frame="middle")
it.line(f"frame intake_axis = place(origin: {pt((0, *IN))}, z: {RIGHT}, x: {FRONT})")
it.save()

# ---- Cargo path: hopper, floor rollers, feed wheel and shooter
ca = Asm("cargo", "CARGO PATH, hopper, feed and shooter", "Floor rollers bring the cargo to the feed wheels, which lift it into the flywheel")
ccC, _ = belt_center(20, 20, 11.48); R1 = (FEED[0] - math.sqrt(ccC ** 2 - (FEED[1] - 7.5) ** 2), 7.5)
ccD, _ = belt_center(20, 20, 6.2); R0 = (R1[0] - ccD, 7.5)
ccE, _ = belt_center(15, 60, 6.85); FM = toward(FEED, (.1, 12.0), ccE)
ccF, _ = belt_center(30, 30, 5.77); SM = toward(FLY, (11.1, 17.7), ccF)            # motors sit between the plates, pulleys outside
r_out = Y.TURN + .125 + .225
pol = lambda c, r, a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))
RAMP_S = [pol(FEED, r_out, a) for a in (-82, -48, -14)]
HOOD_S = [(FLY[0] - r_out, FLY[1] - 1.6), pol(FLY, r_out, 176)]
TOP_S = pol(FLY, r_out, 90 + Y.EXIT + 1)
FRONT_S = [(12.6, 15.2), (9.95, 20.3)]
bolts_r = [(POST_R[0], z) for z in (8.5, 12.5, 16.5, 22.5)]; bolts_f = [(POST_F[0], z) for z in (TIES[0], 16.5, TIES[1])]      # on the posts' 1/2 in hole grid
STUBS = [(TX, 12.5), (TX, 24.5)]
CROSSB = (-.15, 24.6)
sp = unary_union([hull((R1, .85), (RAMP_S[0], .5)), hull((R1, .85), (FEED, .85)), hull((RAMP_S[0], .5), (RAMP_S[1], .5)), hull((RAMP_S[1], .5), (bolts_f[0], .45)), hull((FEED, .85), (CROSSB, .6)), hull((CROSSB, .6), (TOP_S, .7)), hull((FEED, .85), (RAMP_S[0], .5), (RAMP_S[1], .5), (bolts_f[0], .45), (bolts_f[2], .45), (FLY, .95), (TOP_S, .7), (CROSSB, .6))])
sp = soften(Polygon(sp.exterior), .3)
base_h = [(R1, 1.126, "shaft bearings"), (FEED, 1.126, "shaft bearings"), (FLY, 1.126, "shaft bearings")] + [(q, .201, "standoff screws") for q in RAMP_S + HOOD_S + FRONT_S] + [(q, .201, "post screws") for q in bolts_r + bolts_f] + [(q, .201, "telescope stub screws") for q in STUBS] + [(CROSSB, .201, "cross tube screws")]
MP = [(FM[0] + 1.1, FM[1] + 1.75), (FM[0] - .72, FM[1] - .95), (FM[0] + .78, FM[1] - .95)]                                      # standoffs of the feed motor's plate
nodes = {"r1": (R1, .8), "feed": (FEED, .8), "fly": (FLY, .8), "s0": (RAMP_S[0], .3), "s1": (RAMP_S[1], .3), "s2": (RAMP_S[2], .3), "h0": (HOOD_S[0], .3), "h1": (HOOD_S[1], .3), "top": (TOP_S, .3), "x": (CROSSB, .5), "st0": (STUBS[0], .45), "st1": (STUBS[1], .45), "f0": (bolts_f[0], .3), "f1": (bolts_f[1], .3), "f2": (bolts_f[2], .3), "p0": (bolts_r[0], .3), "p1": (bolts_r[1], .3), "p2": (bolts_r[2], .3), "p3": (bolts_r[3], .3), "t0": (FRONT_S[0], .3), "t1": (FRONT_S[1], .3)}
slot_pts = [pol(FLY, r_out, a) for a in range(155, 172, 3)]
post_strip = [box(POST_R[0] - .1, 7, POST_R[0] + .1, 24)]
ribs = [("r1", "feed"), ("s0", "feed"), ("r1", "s0"), ("p0", "s1"), ("feed", "p2"), ("p1", "s1"), ("st0", "s1"), ("p1", "st0"), ("feed", "x"), ("x", "p3"), ("p3", "h0"), ("h0", "s2"), ("p2", "s2"), ("s2", "s1"), ("s2", "t1"), ("t1", "fly"), ("fly", "h0"), ("fly", "h1"), ("h1", "top"), ("st1", "fly"), ("fly", "f2"), ("t0", "s2"), ("t0", "f0"), ("t0", "f1"), ("s1", "f0"), ("t0", "s1"), ("st1", "h0"), ("p2", "s1")]
hs = base_h + [(q, .201, "motor plate screws") for q in MP] + [(FM, .7, "room for the motor shaft")] + x60_holes(SM)
nd = {**nodes, **{f"m{k}": (q, .3) for k, q in enumerate(MP)}, "fm": (FM, .5), "sm": (SM, 1.3)}
ribs += [("m0", "feed"), ("m2", "p1"), ("m1", "s0"), ("fm", "m0"), ("fm", "m1"), ("fm", "m2"), ("sm", "fly"), ("sm", "t0"), ("sm", "t1")]
plate("shooter_plate", "Shooter side plate, 1/8 in aluminum, two the same", ALU, sp, SP, SP + PLATE, hs, pockets(sp, hs, nd, ribs, edge=.28, least=.5, extra=post_strip + [LineString(slot_pts).buffer(.35)]), slots=[(slot_pts, 0, .201)], why="one part for both sides, flipped over (Travis, 2027-01-02). The slot near the top sets the hood's exit angle, 66 to 80 degrees")
ca.own("shooter_plate", mirror=True)
for k, q in enumerate(RAMP_S + HOOD_S + FRONT_S + [TOP_S]): ca.put(f"standoff_{k}", "standoff.part", (0, *q), length=i(2 * SP))
ca.put("shooter_cross_tube", "tube.part", (0, *CROSSB), frame="middle", length=i(2 * SP)); plug(ca, "cross_plug_right", (SP, *CROSSB), LEFT); plug(ca, "cross_plug_left", (-SP, *CROSSB), RIGHT)
def sheet(name, title, a, b_, how=POLY, extra="", w=2 * SP - .06):
    part(name, title, how, f"""  param width = {i(w)} in 4..14 inch "Width"
  // One bent sheet, drawn by its inside face
  sketch side on yz {{ sheet = path({a}) }}
  body = extrude(side, width, both: true)
{extra}""")
def arc_sheet(c, r0, r1, a0, a1, tail0=None, tail1=None):
    """Curved sheet between two radii, with straight tails that touch it."""
    m = (a0 + a1) / 2; P = lambda r, a: pt(pol(c, r, a))
    return f"{P(r0, a0)}, arc({P(r0, a1)}, through: {P(r0, m)}), line({P(r1, a1)}), arc({P(r1, a0)}, through: {P(r1, m)})"
T0, T1 = Y.TURN, Y.TURN + .125
sheet("ramp", "Ball ramp, 1/8 in polycarbonate", arc_sheet(FEED, T0, T1, -89, 0), "")
ca.own("ramp")
prism("front_wall", "Front wall, 1/8 in polycarbonate", POLY, [(FEED[0] + T0, FEED[1] + .03), (FEED[0] + T1, FEED[1] + .03), (FEED[0] + T1, FLY[1] - 2.2), (FEED[0] + T0, FLY[1] - 2.2)], -SP + .03, SP - .03)
a, b_ = math.radians(180), 0
hx0, hx1 = FLY[0] - T0, FLY[0] - T1
sheet("hood", "Hood, 1/8 in polycarbonate", f"{pt((hx0, FLY[1] - 2.4))}, line({pt((hx0, FLY[1]))}), arc({pt(pol(FLY, T0, 90 + Y.EXIT))}, through: {pt(pol(FLY, T0, 171))}), line({pt(pol(FLY, T1, 90 + Y.EXIT))}), arc({pt((hx1, FLY[1]))}, through: {pt(pol(FLY, T1, 171))}), line({pt((hx1, FLY[1] - 2.4))})", "")
ca.own("front_wall", "hood")
# Flywheel
shaft(ca, "fly_shaft", -6.2, 6.2, FLY); shaft(ca, "feed_shaft", -6.55, 5.6, FEED)
for k, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
    ca.put(f"fly_wheel_{k}", "wheel_4in.part", (x, *FLY), z=FRONT, x=UP)
for k, x in enumerate((-3, -1, 1, 3)): ca.put(f"feed_wheel_{k}", "wheel_4in.part", (x, *FEED), z=FRONT, x=UP)
for nm, q in (("fly", FLY), ("feed", FEED), ("roller_1", R1)): bearing(ca, f"{nm}_bearing_right", SP, q, 1, PLATE); bearing(ca, f"{nm}_bearing_left", -SP, q, -1, PLATE)
for s, g in (("right", 1), ("left", -1)):
    ca.put(f"fly_motor_{s}", "x60.part", (g * SP, *SM), z=RIGHT if g > 0 else LEFT, x=FRONT)
    ca.put(f"fly_motor_pulley_{s}", "pulley.part", (g * 5.82, *SM), teeth=30, bore=i(.4)); ca.put(f"fly_pulley_{s}", "pulley.part", (g * 5.82, *FLY), teeth=30); run(ca, f"fly_belt_{s}", SM, FLY, g * 5.82, 30, 30)
# Feed motor on its own plate, so its pulley sits outside the ball's way
MPX = -6.75
mp = soften(hull(*[(q, .35) for q in MP], (FM, 1.05)), .1)
plate("feed_motor_plate", "Feed motor plate, 1/8 in aluminum", ALU, mp, MPX, MPX + .125, x44_holes(FM) + [(q, .201, "standoff screws") for q in MP])
ca.own("feed_motor_plate")
for k, q in enumerate(MP): ca.put(f"motor_standoff_{k}", "standoff.part", ((-SP - PLATE + MPX + .125) / 2, *q), length=i(-SP - PLATE - MPX - .125))
ca.put("feed_motor", "kraken_x44.part", (MPX, *FM), z=RIGHT, x=FRONT)
A_, B_, C_ = -5.82, -6.3, -6.77
ca.put("feed_motor_pulley", "pulley.part", (A_, *FM), teeth=15, bore=i(.4)); ca.put("feed_pulley", "pulley.part", (A_, *FEED), teeth=60); run(ca, "feed_belt", FM, FEED, A_, 15, 60)
ca.put("feed_pulley_out", "pulley.part", (B_, *FEED), teeth=20); ca.put("floor_pulley_in", "pulley.part", (B_, *R1), teeth=20); run(ca, "floor_belt_1", FEED, R1, B_, 20, 20)
ca.put("floor_pulley_out", "pulley.part", (C_, *R1), teeth=20); ca.put("floor_pulley_0", "pulley.part", (C_, *R0), teeth=20); run(ca, "floor_belt_2", R1, R0, C_, 20, 20)
shaft(ca, "floor_shaft_1", -7.0, 5.6, R1); shaft(ca, "floor_shaft_0", -9.6, 9.6, R0)
for k, x in enumerate((-4, -2, 0, 2, 4)): ca.put(f"floor_wheel_1_{k}", "wcp_1296.asm", (x, *R1), z=RIGHT, x=FRONT, frame="middle")
for k, x in enumerate((-8.3, -5.2, -3.1, -1, 1.1, 3.2, 5.3, 8.3)): ca.put(f"floor_wheel_0_{k}", "wcp_1296.asm", (x, *R0), z=RIGHT, x=FRONT, frame="middle")
bearing(ca, "roller_0_bearing_right", HP, R0, 1, PLATE); bearing(ca, "roller_0_bearing_left", -HP, R0, -1, PLATE)
# Hopper plates, and the two guides that steer the cargo to the middle
ARM_B = [(CROSS_ARM, 7.25), (CROSS_ARM, 8.25)]
GU = [(-10.9, 9.5), (-10.9, 12.3)]
hop = soften(unary_union([hull((IN, 1.17), (R0, .9)), hull((R0, .9), (ARM_B[0], .45), (ARM_B[1], .45)), hull((IN, 1.17), (GU[0], .45), (GU[1], .45)), hull((GU[1], .45), (R0, .9)), hull((GU[1], .45), (ARM_B[1], .45)), hull((STOPS[0], .62), (STOPS[1], .62)), hull((STOPS[0], .62), (R0, .9)), hull((STOPS[0], .62), (IN, 1.17))]).difference(mod), .2)
hop = Polygon(max(getattr(hop, "geoms", [hop]), key=lambda g: g.area).exterior)
hop_h = [(IN, 1.854, "MAXSpline bearing"), (R0, 1.126, "roller bearing")] + [(q, .201, "post screws") for q in ARM_B] + [(q, .201, "guide screws") for q in GU] + [(q, .201, "stop tube screws") for q in STOPS]
plate("hopper_plate", "Hopper side plate, 1/8 in aluminum", ALU, hop, HP, HP + PLATE, hop_h, pockets(hop, hop_h, {"in": (IN, 1.1), "r": (R0, .8), "a": (ARM_B[1], .4), "g": (GU[1], .35), "g0": (GU[0], .35), "st": (STOP, .9)}, [("st", "r"), ("st", "in"), ("in", "g0"), ("g0", "g"), ("in", "r"), ("g", "r"), ("g", "a")]))
ca.own("hopper_plate", mirror=True)
bear(ca, "hopper_bearing", HP + PLATE - .0787, IN)
GX0, GX1 = HP - .0625, SP - .0
gb = f"""  // why: cargo comes in up to 9 in off the middle, and the feed is one ball wide
  // One sheet: a flare at the front, a tab on the hopper plate, and a tab inside the shooter plate
  sketch plan on xy(8.7 inch) {{ sheet = stroke([{pt((11.9, -13.75))}, {pt((GX0, -12.65))}, {pt((GX0, -10.4))}, {pt((GX1 - .0625, -4.0))}, {pt((GX1 - .0625, -2.7))}], width: 0.125 inch) }}
  guide = extrude(plan, 4.2 inch)
"""
part("guide", "Cargo guide, 1/8 in polycarbonate", POLY, gb)
ca.own("guide", mirror=True)
ca.save()

# ---- Intake pivot drive, under the hopper
pd_ = Asm("intake_drive", "INTAKE PIVOT DRIVE", "Kraken X60, MAXPlanetary 5:1 and 3:1, then a 20T to 60T gear pair: 45:1 in all")
LX = 5.85
pd_.put("longeron", "tube.part", (LX, -9.0, 3.25), z=UP, x=FRONT, frame="middle", length=i(8))
plug(pd_, "longeron_plug_a", (LX, -13.0, 3.25), FRONT); plug(pd_, "longeron_plug_b", (LX, -5.0, 3.25), "[0, -1, 0]")
LB = [(x, 3.25) for x in (-12.5, -10.5, -8.5)]
gp_ = soften(unary_union([hull((IN, 1.17), (PIN, 1.35)), hull((PIN, 1.35), (LB[0], .4), (LB[2], .4)), hull((IN, 1.17), (LB[2], .4))]), .2)
gh = gear_holes(PIN) + [(IN, 1.854, "MAXSpline bearing")] + [(q, .201, "tube screws") for q in LB]
plate("gear_plate", "Intake gear plate, 1/4 in aluminum", ALU7, gp_, 6.35, 6.6, gh, why="holds both gears, so one plate sets the distance between them")
pd_.own("gear_plate")
pd_.put("gear_plate_bearing", "rev_29_3295.asm", (6.521, *IN), z=RIGHT, x=FRONT, frame="middle")
pd_.put("gearbox", "gearbox.part", (6.35 - 2.54, *PIN), z=RIGHT, x=vec((math.cos(0), 0)), stages=2)
pd_.put("motor", "x60.part", (6.35 - 2.54, *PIN), z=RIGHT, x=FRONT)
pd_.line(f"frame pinion_axis = place(origin: {pt((0, *PIN))}, z: {RIGHT}, x: {FRONT})")
pd_.save()
pn = Asm("intake_pinion", "INTAKE PINION", "20T gear on the gearbox's 1/2 in hex output")
shaft(pn, "pinion_shaft", 5.9, 7.28, PIN)
pa = math.degrees(math.atan2(PIN[1] - IN[1], PIN[0] - IN[0])); turn_ = math.radians(180 - 180 / 20 + pa * (1 + 60 / 20))
pn.put("pinion", "wcp_0701.asm", (6.98, *PIN), z=RIGHT, x=vec((math.cos(turn_), math.sin(turn_))), frame="middle")
pn.line(f"frame pinion_axis = place(origin: {pt((0, *PIN))}, z: {RIGHT}, x: {FRONT})")
pn.save()

# ---- Electronics
el = Asm("electronics", "ELECTRONICS", "On the belly pan, where the mechanisms leave room")
T = 1.75
# why: the hub needs room for wires on both long sides, and only the rear bay has it
el.put("power_hub", "pdh.part", (.6, -9.0, T), x="[0, -1, 0]")
el.put("systemcore", "systemcore.asm", (2.37, -1.25, T), x=RIGHT, frame="base", same=False)
el.put("gyro", "ctre_pigeon_2_0.asm", (6.25, -1.25, T), frame="base", same=False)
el.put("radio", "wcp_1538.asm", (-3.1, -1.25, T), x=LEFT, frame="base", same=False)
el.put("main_breaker", "am_0282.asm", (-5.4, 8.7, T), x=FRONT, frame="base", same=False)
el.put("signal_light", "am_3583.asm", (6.6, TX, 25.0), frame="base", same=False)
write("battery.part", """partdown 3
part "Robot battery, 12 V" {
  // The team's own part from the owned parts library
  bought
  color "#26282c"
  mass 13 lb
  body = import("battery.step")
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
el.put("battery", "battery.part", (0, 12.85, T + .125 + 3.285), x=RIGHT)
part("battery_tray", "Battery tray", PRINT, f"""  // Tray that stops the battery from sliding
  sketch base_plan on xy({i(T)}) {{ outline = rect(7.6 inch, 3.3 inch, center: [0, 11.35 inch], corner: 0.2 inch) }}
  base = extrude(base_plan, 1.2 inch)
  // Pocket for the battery, with a little room
  sketch pocket_plan on xy({i(T + 1.2)}) {{ pocket = rect(7.16 inch, 3.1 inch, center: [0, 11.35 inch]) }}
  pocket = cut(pocket_plan, depth: 1.075 inch)
  // #10 holes to the belly pan
  screws = hole(pocket.floor, at: grid(center: [0, 11.35 inch], count: [2, 2], step: [5 inch, 2 inch]), d: 0.201 inch)
""")
el.own("battery_tray")
el.save()

# ---- This robot's own holes in the team's belly pan. The pan sits turned half round, so X and Y change sign
pan_file = os.path.join(OUT, "belly_pan.part.txt"); pan = open(pan_file).read().split("  // Screws of this robot")[0].split("  // The top of the pan")[0]
MM = 1 / 25.4
pan_holes = [(.6 + a * 4.25, -9 + b * 2) for a in (-1, 1) for b in (-1, 1)] + [(2.37 + a * 64 * MM, -1.25 + b * 32 * MM) for a in (-1, 1) for b in (-1, 1)] + [(a * 2.5, 11.35 + b) for a in (-1, 1) for b in (-1, 1)] + [(-5.4 + a * 13.97 * MM, 8.7 + b * 28.575 * MM) for a, b in ((-1, -1), (1, 1))]
open(pan_file, "w").write(pan + f"""  // Screws of this robot's electronics: hub, controller, battery tray and breaker
  sketch electronics_plan on xy(1.75 inch) {{ dots = repeat(circle(d: 0.201 inch), at: [{', '.join(pt((-a, -b)) for a, b in pan_holes)}]) }}
  electronics_holes = cut(electronics_plan, depth: 0.2 inch)
  // The top of the pan, which sits under the rails
  frame seat = place(origin: [0, 0, 1.75 inch], z: [0, 0, 1], x: [1, 0, 0])
}}
""")
for a, b in pan_holes: pass

# ---- The whole robot
J = Y.STOW; deg = lambda v: n(v) + " deg"
t_ = lambda h: h - Y.HOOK_LOW
POSES = {"start": (0, 0, 0), "pick_up": (0, 0, J), "carry": (0, 0, 12), "shoot": (0, 0, 12), "reach_mid_bar": (Y.TRAVEL, 0, Y.CUSHION), "pulled_up": (0, 0, Y.CUSHION), "tip_back": (8, Y.SWING, Y.CUSHION), "hook_next_bar": (Y.TRAVEL, Y.SWING, Y.CUSHION), "swing_across": (t_(Y.REACH[1]), 0, Y.CUSHION), "stop_on_old_bar": (t_(Y.LEAN_S), 0, Y.CUSHION)}
poses = "\n".join(f"  pose {k} = [telescope: {i(a)}, arm_swing: {deg(-b)}, intake: {deg(c)}]" for k, (a, b, c) in POSES.items())
write("main.asm", f"""partdown 3
// 2022 robot, Rapid React. +Y is the front, and Z 0 is the carpet. At the Onshape handoff, robot X is design Y and robot Y is minus design X.
// Every position comes from "Rapid React/layout.py" in the team's repository.
assembly "Rapid React robot" {{
  param show_wires: count = 0 in 0..1 "Wires: 0 is hidden, 1 is shown"
  use wires = assembly("wires.asm", show_wires: show_wires)
  joint wires_seat = fixed(world, wires.world, same_way: true)
  // The team's configurable drivetrain. why: bumper gaps and ground clearance are the team's own defaults
  use drivetrain = assembly("drivetrain.asm", width: 27 inch, length: 28 inch, bumper_front: 0.25 inch, bumper_sides: 0.25 inch, bumper_ground: 1 inch)
  joint drivetrain_seat = fixed(world, drivetrain.front_plus_y, same_way: true)
  use frame_parts = assembly("frame.asm")
  joint frame_seat = fixed(world, frame_parts.world, same_way: true)
  use electronics = assembly("electronics.asm")
  joint electronics_seat = fixed(world, electronics.world, same_way: true)
  use cargo = assembly("cargo.asm")
  joint cargo_seat = fixed(world, cargo.world, same_way: true)
  use intake_drive = assembly("intake_drive.asm")
  joint intake_drive_seat = fixed(world, intake_drive.world, same_way: true)
  // Climber: springs push the telescopes up, winches pull them down. The middle stage moves half as far
  use telescope_outer = assembly("telescope_outer.asm")
  joint telescope_seat = fixed(world, telescope_outer.world, same_way: true)
  use telescope_hooks = assembly("telescope_hooks.asm")
  joint telescope = prismatic(telescope_outer.slide_up, telescope_hooks.slide_up, same_way: true, limit: 0..{n(Y.TRAVEL)} inch, at: 0 inch)
  use telescope_middle = assembly("telescope_middle.asm")
  joint telescope_mid = prismatic(telescope_outer.slide_up, telescope_middle.slide_up, same_way: true, follows: telescope, ratio: 0.5)
  // why: no motor. The bar and the robot's own weight swing the arms. 0 is forward, {n(-Y.SWING)} is on the back stop
  use tipping_arms = assembly("tipping_arms.asm")
  joint arm_swing = revolute(frame_parts.arm_axis, tipping_arms.arm_axis, same_way: true, limit: -6..{n(Y.SWING)} deg, at: 0 deg)
  // The intake: 0 is stowed, {n(Y.CUSHION)} is the cushion for the climb and {n(J)} is on the bumper
  use intake_arm = assembly("intake.asm")
  joint intake = revolute(frame_parts.intake_axis, intake_arm.intake_axis, same_way: true, limit: 0..{n(J)} deg, at: 0 deg)
  // why: the 20T gear turns three times as far as the 60T gear, the other way
  use intake_pinion = assembly("intake_pinion.asm")
  joint pinion_spin = revolute(intake_drive.pinion_axis, intake_pinion.pinion_axis, same_way: true, follows: intake, ratio: -3)
  // Positions from the approved sketch
{poses.replace("arm_swing: -", "arm_swing: ")}
}}""")
print("belts:", *[f"{k}: {v}" for k, v in NOTE.items()], sep="\n  ")
print("rollers", R0, R1, "feed motor", FM, "flywheel motor", SM, "upper roller", ROLL2, "roller motor", MOT, "pinion", PIN)
