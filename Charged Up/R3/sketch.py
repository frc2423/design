"""Writes charged-up-r3.json, the 2D sketch. Inches and degrees, +X forward, Z up from the carpet.

Every shared number is at the top. Field and rule sizes are from the 2023 manual, sections 5, 7 and 9.
Run:  python sketch.py
"""
import json, math, os
R = math.radians
# Lift
SLOPE, RAIL, TRAVEL = 41, 31, 21          # degrees, rail length, travel of each of the two stages
START = (-12.2, 9.0)                      # lower end of the rail centerlines
PIVOT = (10.0, 31.5)                      # wrist pivot, lift down
# Head, measured from the middle of the cone bay at roller height, wrist level
TO_PIVOT = (-15.0, 1.5)
ROLL_D, CONE_GAP = 2.0, 2.0
CONE_H, CONE_BASE, TIP = 12.8125, 8.375, 2.3125   # TIP: cone tip above the roller plane when seated
CUBE = 9.5
BELT, PITCH = 60, 5 / 25.4                # roller belts, 5 mm HTD, 20T to 20T
BELT_LONG = 160
JACK = 1.0                                # two 40T 20 DP gears in mesh, 2 in apart
BUMPER = 3.5                              # 3 1/4 in bumper and 1/4 in gap
L, W = 26.0, 28.0

c, s = math.cos(R(SLOPE)), math.sin(R(SLOPE))
O = (PIVOT[0] - TO_PIVOT[0], PIVOT[1] - TO_PIVOT[1])       # middle of the cone bay, wrist level, lift down
h = lambda u, w: [round(O[0] + u, 4), round(O[1] + w, 4)]
half = (CONE_GAP + ROLL_D) / 2
ctr = lambda teeth: (teeth - 20) * PITCH / 2               # center distance of equal 20T pulleys
jw = math.sqrt(ctr(BELT) ** 2 - (half - JACK) ** 2)
CUBE_ROLLER = JACK - math.sqrt(ctr(BELT_LONG) ** 2 - jw ** 2)
bay = -half + -CUBE_ROLLER - ROLL_D                         # open gap of the cube bay
cu = (CUBE_ROLLER - half) / 2                               # middle of the cube bay
CUBE_UP = 0.75                                              # cube middle above the roller plane when held

def place(stroke, wrist, u, w):
    """A head point, in the field, at a lift stroke (sum of both stages) and wrist angle."""
    a, b, t = u - TO_PIVOT[0], w - TO_PIVOT[1], R(wrist)
    return PIVOT[0] + stroke * c + a * math.cos(t) - b * math.sin(t), PIVOT[1] + stroke * s + a * math.sin(t) + b * math.cos(t)

FRONT = L / 2 + BUMPER
base = CONE_H - TIP                                         # cone base below the roller plane
stroke_for = lambda base_z: (base_z + base + TO_PIVOT[1] - PIVOT[1]) / s
HIGH, MID, SHELF = 2 * TRAVEL, stroke_for(35), stroke_for(37.375)
high_x, mid_x, shelf_x = (place(q, 0, 0, 0)[0] for q in (HIGH, MID, SHELF))
grid_high, grid_mid, sub_cone = high_x - 39.75, mid_x - 22.75, shelf_x - 6.5
# Cube on the shelf: wrist 45, rollers 3 in short of the cube's middle
CW, back = 45, 3.0
t = R(CW)
def cube_shelf():
    z = 37.375 + CUBE / 2
    # the cube middle sits `back` in front of the roller plane, along the mouth
    q = (z - place(0, CW, cu, -back)[1]) / s
    return q, place(q, CW, cu, -back)[0]
CS, cube_x = cube_shelf()
sub_cube = cube_x - 6.5
CUBE_HIGH = 20.0

rail = lambda: {"u": START[0], "v": START[1], "u2": round(START[0] + RAIL * c, 4), "v2": round(START[1] + RAIL * s, 4), "t": 2, "s": "bar", "k": "frame", "pl": "side", "mir": True}
on = lambda x: START[1] + (x - START[0]) * s / c            # height of the rail centerline
P = {}
# Lift
P["fixed_rail"] = {"n": "Fixed rails, 2 x 1", "g": "mast", "w0": 12.6, "w1": 13.6, "lb": 2.3, **rail()}
P["post_front"] = {"n": "Front posts, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": 3.5, "a": 2, "v": round((3.75 + on(2.5) - 1.33) / 2, 3), "b": round(on(2.5) - 1.33 - 3.75, 3), "w0": 12.6, "w1": 13.6, "mir": True, "lb": 1.3}
P["post_rear"] = {"n": "Rear posts, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": -3.5, "a": 2, "v": round((3.75 + on(-4.5) - 1.33) / 2, 3), "b": round(on(-4.5) - 1.33 - 3.75, 3), "w0": 12.6, "w1": 13.6, "mir": True, "lb": 0.8}
P["stage_rail"] = {"n": "Middle stage rails, 2 x 1", "g": "stage", "w0": 11.1, "w1": 12.1, "lb": 2.3, **rail()}
P["car_rail"] = {"n": "Carriage rails, 2 x 1", "g": "carriage", "w0": 9.6, "w1": 10.6, "lb": 2.3, **rail()}
P["bracket"] = {"n": "Wrist brackets, 1/4 in aluminum", "k": "plate", "s": "poly", "pl": "side", "g": "carriage", "w0": 9.35, "w1": 9.6, "mir": True, "rd": 0.6, "lb": 1.6,
                "pts": [[11.3, 32.3], [10.2, 33.1], [8.7, 32.3], [1.6, on(1.6) + 0.9], [3.0, on(3.0) - 1.1], [10.9, on(10.9) - 1.0]]}
# Head: three identical rollers
for k, n, u in (("roll_front", "Front roller", half), ("roll_mid", "Middle roller", -half), ("roll_cube", "Cube roller", CUBE_ROLLER)):
    q = h(u, 0); P[k] = {"n": n + ", 2 in flex wheels", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": ROLL_D, "w0": -4.25, "w1": 4.25, "lb": 0.9, "trace": k == "roll_front"}
cheek = [(half + .85, -.45), (half + .85, .5), (1.95, 4.3), (.6, 6.0), (-1.3, 6.0), (-3.0, 5.9), (-11.6, 5.9), (-15.4, 2.7), (-16.1, 1.5), (-15.4, .3), (CUBE_ROLLER - .5, -.8), (CUBE_ROLLER + .6, -.8), (-10.4, .9), (-3.9, .9), (-half - .6, -.8), (half + .4, -.85)]
P["cheek"] = {"n": "Intake side plates", "k": "plate", "s": "poly", "pl": "side", "g": "head", "w0": 6.0, "w1": 6.25, "mir": True, "rd": 0.4, "lb": 3.0, "pts": [h(*q) for q in cheek]}
P["tip_stop"] = {"n": "Cone tip socket, printed", "k": "printed", "s": "box", "pl": "side", "g": "head", "u": h(0, 0)[0], "v": h(0, TIP + .35)[1], "a": 2.4, "b": 0.7, "w0": -6, "w1": 6, "lb": 0.3}
P["cube_stop"] = {"n": "Cube back stop, polycarbonate", "k": "poly", "s": "bar", "pl": "side", "g": "head", "u": h(-11, 0)[0], "v": h(0, 5.65)[1], "u2": h(-2.6, 0)[0], "v2": h(0, 5.65)[1], "t": 0.125, "w0": -6, "w1": 6, "lb": 0.5}
# Detail
q = h(-JACK, jw); P["gear_a"] = {"n": "40T gear, drives middle roller", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 2.0, "w0": 6.35, "w1": 6.85, "fine": True}
q = h(JACK, jw); P["gear_b"] = {"n": "40T gear, drives front and cube rollers", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 2.0, "w0": 6.35, "w1": 6.85, "fine": True}
ang = R(70); q = h(-JACK + 1.4 * math.cos(ang), jw + 1.4 * math.sin(ang))
P["intake_motor"] = {"n": "Intake motor, Kraken X44, 16T pinion", "k": "motor", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 1.9, "w0": 3.1, "w1": 6.0, "fine": True, "lb": 0.75}
pul = 20 * PITCH / math.pi
for k, n, a, b in (("pl_a", "gear_a", "gear_a", "roll_mid"), ("pl_b", "gear_b", "gear_b", "roll_front"), ("pl_c", "gear_b", "gear_b", "roll_cube")):
    pass
for k, n, who, t1 in (("belt_a", "Belt to middle roller, 60T", ("gear_a", "roll_mid"), 7.0), ("belt_b", "Belt to front roller, 60T", ("gear_b", "roll_front"), 7.0), ("belt_c", "Belt to cube roller, 160T", ("gear_b", "roll_cube"), 7.45)):
    P[k] = {"n": n, "k": "belt", "s": "belt", "g": "head", "pl": "side", "of": list(who), "t1": 20, "t2": 20, "w0": t1, "w1": t1 + .36, "fine": True}
P["wrist_shaft"] = {"n": "Wrist shaft, MAXSpline", "k": "shaft", "s": "circle", "g": "carriage", "pl": "side", "u": PIVOT[0], "v": PIVOT[1], "d": 1.1, "w0": -9.6, "w1": 9.6, "fine": True, "lb": 1.2}
P["wrist_motor"] = {"n": "Wrist motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "carriage", "pl": "side", "u": 1.6, "v": round(on(1.6) + .9, 2), "d": 2.4, "w0": 1.9, "w1": 9.35, "fine": True, "lb": 2.9}
P["stage_tie"] = {"n": "Middle stage tie, 1 x 1", "k": "frame", "s": "box", "g": "stage", "pl": "side", "u": -10.2, "v": round(on(-10.2) + 1.85, 2), "a": 1, "b": 1, "r": SLOPE, "w0": -12.1, "w1": 12.1, "fine": True, "lb": 0.6}
P["car_tie"] = {"n": "Carriage tie, 2 x 1", "k": "frame", "s": "bar", "g": "carriage", "pl": "side", "u": -6.5, "v": round(on(-6.5), 2), "u2": round(-6.5 + 2 * c, 2), "v2": round(on(-6.5) + 2 * s, 2), "t": 1, "w0": -9.6, "w1": 9.6, "fine": True, "lb": 0.8}
P["mast_tie"] = {"n": "Mast tie, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": -3.5, "v": 9.5, "a": 1, "b": 2, "w0": -12.6, "w1": 12.6, "fine": True, "lb": 0.9}
P["mast_tie2"] = {"n": "Front mast tie, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": 3.5, "v": 15, "a": 1, "b": 2, "w0": -12.6, "w1": 12.6, "fine": True, "lb": 0.9}
P["lift_motor"] = {"n": "Lift motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "mast", "pl": "side", "u": -6.2, "v": 9.6, "d": 2.4, "w0": 4.6, "w1": 11.0, "fine": True, "lb": 3.0}
for k, n, u, v, a, b, w0, w1, lb in (("battery", "Battery", -10.0, 5.1, 3, 6.6, -3.57, 3.57, 13.35), ("pdh", "Power hub, REV PDH", -3.4, 2.65, 4.4, 1.6, -4.45, 4.45, 1.2), ("core", "Systemcore", 2.5, 2.35, 2.8, 1.1, -2.7, 2.7, 0.6), ("breaker", "Main breaker", -7.0, 2.85, 1.7, 2, -3, 0, 0.5), ("radio", "Radio, VH-109", 6.0, 2.9, 1.2, 2.1, -2.3, 2.3, 0.4)):
    P[k] = {"n": n, "k": "elec", "s": "box", "g": "elec", "pl": "side", "u": u, "v": v, "a": a, "b": b, "w0": w0, "w1": w1, "lb": lb, "fine": True, **({"c": "black"} if k == "battery" else {"c": "dark"} if k != "pdh" else {})}
# Game pieces
cone = lambda o, b: [[round(o[0] + x, 3), round(o[1] + b + z, 3)] for x, z in ((-4.19, 0), (4.19, 0), (4.19, .9), (3.3, .9), (.88, CONE_H), (-.88, CONE_H), (-3.3, .9), (-4.19, .9))]
yes = {"cone": ["transit", "low", "mid", "high", "shelf_cone"], "cube": ["mid_cube", "high_cube"]}
P["cone"] = {"n": "Cone", "k": "piece", "c": "orange", "s": "poly", "pl": "side", "g": "head", "w0": -4.19, "w1": 4.19, "pts": cone(O, -base), "in": yes["cone"], "lb": 1.44}
q = h(cu, CUBE_UP); P["cube"] = {"n": "Cube", "k": "piece", "c": "blue", "ball": False, "s": "box", "pl": "side", "g": "head", "u": q[0], "v": q[1], "a": CUBE, "b": CUBE, "rd": 1.5, "w0": -4.75, "w1": 4.75, "in": yes["cube"], "lb": 0.16}
P["cube_on"] = {"n": "Cube on the shelf", "k": "piece", "c": "blue", "ball": False, "s": "box", "pl": "side", "g": "sub", "u": 6.5, "v": 37.375 + CUBE / 2, "a": CUBE, "b": CUBE, "rd": 1.5, "w0": -4.75, "w1": 4.75, "in": ["shelf_cube"]}
for k, n, e, g, i in (("grid_cone", "Grid, cone nodes", "grid_cone", "grid", ["low", "mid", "high"]), ("grid_cube", "Grid, cube nodes", "grid_cube", "grid", ["mid_cube", "high_cube"]), ("sub", "Double substation", "double_sub", "sub", ["shelf_cone", "shelf_cube"])):
    P[k] = {"n": n, "k": "field", "s": "element", "pl": "side", "g": g, "e": e, "u": 0, "v": 0, "w0": {"grid_cone": -11, "grid_cube": -9.125, "double_sub": -7}[e], "w1": {"grid_cone": 11, "grid_cube": 9.125, "double_sub": 7}[e], "in": i}
# The cube's toss, drag left out
def toss(stroke, dx, rest):
    x, z = place(stroke, 90, cu, CUBE_UP); tx = dx - x; fall = z - rest; T = math.sqrt(2 * fall / 386.1); v = tx / T
    return v, [[round(x - place(stroke, 90, cu, CUBE_UP)[0], 2), 0]] and [(x + v * T * f, z - 386.1 * (T * f) ** 2 / 2) for f in (0, .25, .5, .75, 1)]
TOUCH = FRONT + 0.45
for k, st, node, rest in (("mid_cube", 0, 22.75, 20.5 + 4.75), ("high_cube", CUBE_HIGH, 40.125, 32.5 + 4.75)):
    v, path = toss(st, TOUCH + node, rest)
    P["way_" + k] = {"n": "Way of the cube", "k": "guide", "s": "flow", "pl": "side", "g": "", "w0": -1, "w1": 1, "pts": [[round(a, 2), round(b, 2)] for a, b in path], "d": CUBE, "rd": 3, "speed": round(v), "count": 1, "every": 0.5, "c": "blue", "in": [k]}
    wall = TOUCH + {"mid_cube": 14.25, "high_cube": 31.625}[k]; top = {"mid_cube": 23.5, "high_cube": 35.5}[k]
    x0, z0 = path[0]; clear = z0 - 386.1 * ((wall - x0) / v) ** 2 / 2 - CUBE / 2 - top
    print(f"{k}: leaves at {v/12:.1f} ft/s, bottom clears the wall by {clear:.1f} in")
groups = {
    "mast": {"n": "Mast", "o": 1, "up": ""},
    "stage": {"n": "Lift, middle stage", "o": 2, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": round(on(0), 3), "a": SLOPE, "min": 0, "max": TRAVEL}},
    "carriage": {"n": "Lift, carriage", "o": 3, "up": "stage", "j": {"t": "slide", "pl": "side", "u": 5, "v": round(on(5), 3), "a": SLOPE, "min": 0, "max": TRAVEL, "with": "stage", "x": 1}},
    "head": {"n": "Wrist and intake", "o": 4, "up": "carriage", "j": {"t": "pivot", "pl": "side", "u": PIVOT[0], "v": PIVOT[1], "min": -35, "max": 90}},
    "elec": {"n": "Electronics", "o": 5, "up": ""},
    "grid": {"n": "Grid, distance", "o": 20, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": 5, "a": 0, "min": FRONT, "max": 60}},
    "sub": {"n": "Substation, distance", "o": 21, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": 37, "a": 0, "min": FRONT, "max": 60}}}
r2 = lambda x: round(x, 3)
low_x = place(0, -25, 0, 0)[0]
V = lambda stroke, wrist, **k: {"stage": r2(stroke / 2), "head": wrist, **{a: r2(b) for a, b in k.items()}}
positions = {
    "start": {"n": "Start", "o": 1, "start": True, "v": V(0, 90), "say": "Lift down and intake folded up. Everything is inside the frame."},
    "shelf_cone": {"n": "Cone from the shelf", "o": 2, "set": "Pick up", "v": V(SHELF, 0, sub=sub_cone), "say": "The intake comes straight down over an upright cone. The front and middle rollers pull it up by its tip into the socket."},
    "shelf_cube": {"n": "Cube from the shelf", "o": 3, "set": "Pick up", "v": V(CS, CW, sub=sub_cube), "say": "The same motor runs backward, and the middle and cube rollers pull the cube in. The wrist tilts 45 degrees to keep the front roller off the substation wall."},
    "transit": {"n": "Carry", "o": 4, "v": V(0, 90), "say": "Folded for driving. The cone lies level above the front bumper."},
    "low": {"n": "Cone low", "o": 5, "set": "Cone", "v": V(0, -25, grid=max(FRONT, low_x - 8)), "say": "The wrist tips down over the hybrid node and the rollers push the cone out."},
    "mid": {"n": "Cone mid", "o": 6, "set": "Cone", "v": V(MID, 0, grid=grid_mid), "say": "The cone hangs upright, 1 in over the post, then the lift lowers it on."},
    "high": {"n": "Cone high", "o": 7, "set": "Cone", "v": V(HIGH, 0, grid=grid_high), "say": "Full lift. The cone hangs 1 in over the post."},
    "mid_cube": {"n": "Cube mid", "o": 8, "set": "Cube", "v": V(0, 90, grid=TOUCH), "say": "The rollers toss the cube from the carry position. The lift stays down."},
    "high_cube": {"n": "Cube high", "o": 9, "set": "Cube", "v": V(CUBE_HIGH, 90, grid=TOUCH), "say": "The lift goes up about half way, and the rollers toss the cube."}}
dims = {
    "pivot_up": {"n": "Wrist pivot off the carpet", "a": ["#floor"], "b": ["@head"], "ax": "v", "view": "side", "off": -24, "in": ["start", "transit"]},
    "arm": {"n": "Wrist pivot to front roller", "a": ["@head"], "b": ["roll_front", "c"], "ax": "d", "view": "side", "off": 9, "in": ["mid", "high", "low"]},
    "cone_gap": {"n": "Cone bay, roller to roller", "a": ["roll_mid", "c"], "b": ["roll_front", "c"], "ax": "d", "view": "side", "off": -4, "in": ["shelf_cone", "mid", "high"]},
    "cube_gap": {"n": "Cube bay, roller to roller", "a": ["roll_cube", "c"], "b": ["roll_mid", "c"], "ax": "d", "view": "side", "off": 5, "in": ["start", "shelf_cube"]}}
pair = lambda a, b: "|".join(sorted((a, b)))
ok = [pair(*x) for x in (("@mast", "@stage"), ("@carriage", "@stage"), ("@carriage", "@head"), ("cone", "roll_front"), ("cone", "roll_mid"), ("cone", "tip_stop"), ("cube", "roll_mid"), ("cube", "roll_cube"))]
sketch = {"name": "Charged Up R3", "robot": {"l": L, "w": W, "bt": BUMPER, "bz": [1.0, 5.75], "bumper": True, "rz": 1.75, "swerve": "mk5n", "per": 120, "start": 54, "height": 78, "reach": 48, "weight": 125, "src": "2023 manual: R103 to R105, G106, G107"},
          "groups": groups, "parts": P, "positions": positions, "dims": dims, "notes": {}, "ok": ok}
json.dump(sketch, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "charged-up-r3.json"), "w"), indent=1)
print(f"strokes: high {HIGH}, mid {MID:.2f}, shelf cone {SHELF:.2f}, shelf cube {CS:.2f}")
print(f"cube roller {CUBE_ROLLER:.3f}, cube bay {bay:.2f} open, jack height {jw:.3f}")
print(f"bumper to grid: high {grid_high-FRONT:.2f}, mid {grid_mid-FRONT:.2f}; bumper to shelf: cone {sub_cone-FRONT:.2f}, cube {sub_cube-FRONT:.2f}")
print(f"reach past frame at high {place(HIGH,0,half+ROLL_D/2,0)[0]-L/2:.2f} of 48")
worst = max((place(q * HIGH / 100, a, half + 1 * math.cos(R(-a)) * 1, 0)[0] + 0 - L / 2, a) for q in (100,) for a in range(-35, 91))
print("furthest at full lift over the wrist swing:", [round(x, 2) for x in worst])
print("cube on shelf, front roller to substation wall:", round(sub_cube + 13 - place(CS, CW, half, 0)[0] - 1, 2), " cube roller above shelf:", round(place(CS, CW, CUBE_ROLLER, 0)[1] - 1 - 37.375, 2))
