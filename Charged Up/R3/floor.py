"""Writes charged-up-r3-floor.json: the floor pickup version, a pivoting telescoping arm with the same intake as sketch.py.

Inches and degrees, +X forward, Z up. Joint zero is the arm level, pulled in, wrist level.
Run:  python floor.py
"""
import json, math, os
import sketch as A
SHOULDER = (-6.0, 36.0)
IN, OUT = 30.0, 23.0                  # shoulder to wrist pulled in, and the travel of the slide
RAILS = 31.0                          # both pairs of rails, 8 in overlap at full reach
SWING = (-58.0, 26.0)                 # arm hard stops
ZERO = (SHOULDER[0] + IN, SHOULDER[1])
dx, dz = ZERO[0] - A.PIVOT[0], ZERO[1] - A.PIVOT[1]
cos, sin = (lambda d: math.cos(math.radians(d))), (lambda d: math.sin(math.radians(d)))

def shift(p):
    p = json.loads(json.dumps(p))
    for k in ("u", "u2"):
        if k in p: p[k] = round(p[k] + dx, 4)
    for k in ("v", "v2"):
        if k in p: p[k] = round(p[k] + dz, 4)
    if "pts" in p: p["pts"] = [[round(a + dx, 4), round(b + dz, 4)] for a, b in p["pts"]]
    return p
def wrist_to(x, z):
    """Arm angle and slide that put the wrist pivot at a point."""
    a, b = x - SHOULDER[0], z - SHOULDER[1]
    return math.degrees(math.atan2(b, a)), math.hypot(a, b) - IN
def at_wrist(wrist, u, w):
    a, b = u - A.TO_PIVOT[0], w - A.TO_PIVOT[1]
    return a * cos(wrist) - b * sin(wrist), a * sin(wrist) + b * cos(wrist)

P = {k: shift(p) for k, p in A.P.items() if p.get("g") == "head"}
rail = lambda n, u, w0, w1, g: {"n": n, "k": "frame", "s": "bar", "pl": "side", "g": g, "u": u, "v": SHOULDER[1], "u2": u + RAILS, "v2": SHOULDER[1], "t": 2, "w0": w0, "w1": w1, "mir": True, "lb": 2.3}
P["arm_rail"] = rail("Arm rails, 2 x 1", SHOULDER[0] - 1.5, 9.7, 10.7, "arm")
P["slide_rail"] = rail("Sliding rails, 2 x 1", ZERO[0] - RAILS + 0.6, 8.2, 9.2, "slide")
P["tower_rear"] = {"n": "Tower, rear legs", "k": "frame", "s": "bar", "pl": "side", "g": "tower", "u": -4.0, "v": 3.75, "u2": SHOULDER[0], "v2": SHOULDER[1], "t": 2, "w0": 12.6, "w1": 13.6, "mir": True, "lb": 2.2}
P["tower_front"] = {"n": "Tower, front legs", "k": "frame", "s": "bar", "pl": "side", "g": "tower", "u": 4.0, "v": 3.75, "u2": SHOULDER[0], "v2": SHOULDER[1], "t": 1, "w0": 12.6, "w1": 13.6, "mir": True, "lb": 1.6}
P["shoulder"] = {"n": "Shoulder tube, 2 in", "k": "shaft", "s": "circle", "pl": "side", "g": "tower", "u": SHOULDER[0], "v": SHOULDER[1], "d": 2, "w0": -13.6, "w1": 13.6, "lb": 2.5}
P["wrist_shaft"] = {"n": "Wrist shaft, MAXSpline", "k": "shaft", "s": "circle", "g": "slide", "pl": "side", "u": ZERO[0], "v": ZERO[1], "d": 1.1, "w0": -9.2, "w1": 9.2, "fine": True, "lb": 1.2}
P["slide_tie"] = {"n": "Slide tie, 1 x 1", "k": "frame", "s": "box", "g": "slide", "pl": "side", "u": SHOULDER[0] + 2.6, "v": SHOULDER[1], "a": 1, "b": 1, "w0": -8.2, "w1": 8.2, "fine": True, "lb": 0.6}
P["wrist_motor"] = {"n": "Wrist motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "slide", "pl": "side", "u": SHOULDER[0] + 5.4, "v": SHOULDER[1], "d": 2.4, "w0": 1.0, "w1": 8.2, "fine": True, "lb": 2.9}
P["slide_motor"] = {"n": "Slide motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "arm", "pl": "side", "u": SHOULDER[0] + 6, "v": SHOULDER[1] + 2.4, "d": 2.4, "w0": 9.8, "w1": 11.9, "fine": True, "lb": 2.9}
P["arm_motors"] = {"n": "Shoulder motors and gearbox, two Kraken X60", "k": "motor", "s": "circle", "g": "tower", "pl": "side", "u": -6.0, "v": 15.0, "d": 2.4, "w0": 5.2, "w1": 11.5, "mir": True, "fine": True, "lb": 3.2}
P["tower_tie"] = {"n": "Tower tie, 2 x 1", "k": "frame", "s": "box", "g": "tower", "pl": "side", "u": -4.7, "v": 12.0, "a": 1, "b": 2, "w0": -12.6, "w1": 12.6, "fine": True, "lb": 0.9}
for k in ("battery", "pdh", "core", "breaker", "radio"): P[k] = dict(A.P[k])
P["cone"]["in"] = ["carry", "floor_cone", "low", "mid", "high", "shelf_cone"]; P["cube"]["in"] = ["floor_cube", "mid_cube", "high_cube"]
P["cube_on"] = dict(A.P["cube_on"])
for k in ("grid_cone", "grid_cube", "sub"): P[k] = dict(A.P[k])

pos, real = {}, {}
def put(k, n, o, x, z, wrist, say, head=None, **extra):
    a, e = wrist_to(x, z); real[k] = (x, z, wrist)
    assert SWING[0] - .01 <= a <= SWING[1] + .01 and -.01 <= e <= OUT + .01, (k, a, e)
    pos[k] = {"n": n, "o": o, "v": {"arm": round(a, 3), "slide": round(max(0, e), 3), "head": round(wrist - a, 3), **{q: round(v, 3) for q, v in extra.items()}}, "say": say, **({"set": head} if head else {})}
up = lambda base_z: base_z + A.base + A.TO_PIVOT[1]          # wrist height that holds the cone base at a height
sx, sz = SHOULDER[0] + IN * cos(-57.5), SHOULDER[1] + IN * sin(-57.5)
put("start", "Start", 1, sx, sz, 90, "Arm down and in, intake folded up. Everything is inside the frame."); pos["start"]["start"] = True
put("floor_cone", "Cone from the floor", 2, 18.7, up(0), 0, "The intake comes straight down over an upright cone in front of the bumper. Tipped cones don't fit this intake.", "Pick up")
put("floor_cube", "Cube from the floor", 3, 18.7, A.CUBE / 2 - A.CUBE_UP + A.TO_PIVOT[1], 0, "The intake comes down over the cube and the motor runs backward.")
SX = 31.8; put("shelf_cone", "Cone from the shelf", 4, SX, up(37.375), 0, "Same move as on the floor, over an upright cone on the shelf.", sub=SX + 15 - 6.5)
ox, oz = at_wrist(45, A.cu, -A.back); SX2 = 24.4; put("shelf_cube", "Cube from the shelf", 5, SX2, 37.375 + A.CUBE / 2 - oz, 45, "The wrist tilts 45 degrees to keep the front roller off the substation wall.", sub=SX2 + ox - 6.5)
put("carry", "Carry", 6, sx, sz, 90, "Folded and low for driving. The cone lies level above the front bumper.")
lx, lz = at_wrist(0, 0, 0); put("low", "Cone low", 7, 19.6, 20, 0, "The cone hangs over the hybrid node, and the rollers push it out.", "Cone", grid=max(A.FRONT, 19.6 + lx - 8))
MX = A.FRONT + 2 + 22.75 - 15; put("mid", "Cone mid", 8, MX, up(35), 0, "The cone hangs upright, 1 in over the post.", grid=A.FRONT + 2)
HX, HZ = SHOULDER[0] + (IN + OUT) * cos(25.72), SHOULDER[1] + (IN + OUT) * sin(25.72)
put("high", "Cone high", 9, HX, HZ, 0, "Full reach. The cone hangs about 1 in over the post.", grid=HX + 15 - 39.75)
G = A.TOUCH
def toss(x, z, goal, rest):
    a, b = at_wrist(90, A.cu, A.CUBE_UP); x += a; z += b; T = math.sqrt(2 * (z - rest) / 386.1); v = (goal - x) / T
    return v, [[round(x + v * T * f, 2), round(z - 386.1 * (T * f) ** 2 / 2, 2)] for f in (0, .25, .5, .75, 1)]
for k, n, o, x, z, node, rest, wall, top, say in (("mid_cube", "Cube mid", 10, 23.3, 29.0, 22.75, 25.25, 14.25, 23.5, "The rollers toss the cube forward."), ("high_cube", "Cube high", 11, 23.0, 44.6, 40.125, 37.25, 31.625, 35.5, "The arm comes up level and the rollers toss the cube.")):
    put(k, n, o, x, z, 90, say, "Cube" if o == 10 else None, grid=G)
    v, path = toss(x, z, G + node, rest); x0, z0 = path[0]; clear = z0 - 386.1 * ((G + wall - x0) / v) ** 2 / 2 - A.CUBE / 2 - top
    print(f"{k}: leaves at {v/12:.1f} ft/s, bottom clears the wall by {clear:.1f} in")
    P["way_" + k] = {**A.P["way_" + k], "pts": path, "speed": round(v)}
pv = lambda n, o, up, g, lo, hi: {"n": n, "o": o, "up": up, "j": {"t": "pivot", "pl": "side", "u": g[0], "v": g[1], "min": lo, "max": hi}}
groups = {"tower": {"n": "Tower", "o": 1, "up": ""}, "arm": pv("Arm", 2, "", SHOULDER, *SWING),
          "slide": {"n": "Slide", "o": 3, "up": "arm", "j": {"t": "slide", "pl": "side", "u": 10, "v": SHOULDER[1], "a": 0, "min": 0, "max": OUT}},
          "head": pv("Wrist and intake", 4, "slide", ZERO, -45, 150), "elec": A.groups["elec"], "grid": A.groups["grid"], "sub": A.groups["sub"]}
pair = A.pair
ok = [pair(*x) for x in (("#rail", "tower_front"), ("#rail", "tower_rear"), ("@arm", "@slide"), ("@slide", "@head"), ("@arm", "@tower"), ("shoulder", "slide_rail"), ("cone", "roll_front"), ("cone", "roll_mid"), ("cone", "tip_stop"), ("cube", "roll_mid"), ("cube", "roll_cube"))]
sk = {**A.sketch, "name": "Charged Up R3, floor pickup", "groups": groups, "parts": P, "positions": pos, "ok": ok, "dims": {
    "shoulder_up": {"n": "Shoulder off the carpet", "a": ["#floor"], "b": ["@arm"], "ax": "v", "view": "side", "off": -24},
    "cone_gap": A.dims["cone_gap"], "cube_gap": A.dims["cube_gap"]}}
if __name__ == "__main__":
    json.dump(sk, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "charged-up-r3-floor.json"), "w"), indent=1)
    for k, p in pos.items(): print(k, p["v"])
    print("high: cone base", round(HZ - up(0), 2), "bumper to grid", round(HX + 15 - 39.75 - A.FRONT, 2))
    for a in range(-58, 27, 1):
        m = min(OUT, (61 - 18.1 - SHOULDER[0]) / cos(a) - IN)
        if m < OUT and a % 5 == 0: print("arm", a, "slide allowed", round(m, 1))
