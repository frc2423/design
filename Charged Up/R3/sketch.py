"""Writes charged-up-r3.json, the 2D sketch. Inches and degrees, +X forward, Z up from the carpet.

Every shared number is at the top. Field and rule sizes are from the 2023 manual, sections 5, 7 and 9.
Run:  python sketch.py
"""
import json, math, os
R = math.radians
# Lift
SLOPE, RAIL = 41, 31                      # degrees, rail length. TRAVEL of each stage comes from the high post, below
START = (-12.2, 9.0)                      # lower end of the rail centerlines
PIVOT_X = 9.6                             # wrist pivot with the lift down. Its height comes from the high post, below
LEAN = 8                                  # wrist angle when placing: the cone base swings forward over the post
# Head, measured from the middle of the cone bay at roller height, wrist level
TO_PIVOT = (-16.2, 1.5)
ROLL_D, CONE_GAP = 3.0, 2.0               # AndyMark am-3946 compliant wheels, 3 x 1 in
GRIP = 8.125                              # cone base below the roller plane, as in the practice intake
CONE_H, CONE_BASE, TIP = 12.8125, 8.375, 12.8125 - GRIP
CUBE = 9.5
BELT, PITCH = 60, 5 / 25.4                # roller belts, 5 mm HTD, 20T to 20T
BELT_LONG = 185                           # front roller to cube roller, on the left side
JACK = 1.0                                # two 40T 20 DP gears in mesh, 2 in apart
BUMPER = 3.5                              # 3 1/4 in bumper and 1/4 in gap
L, W = 26.0, 27.2

c, s = math.cos(R(SLOPE)), math.sin(R(SLOPE))
_hx, _hz = (math.cos(R(LEAN)), math.sin(R(LEAN)))
_bu, _bw = -TO_PIVOT[0], -TO_PIVOT[1] - GRIP                # middle of the cone base from the pivot, wrist level
FRONT = L / 2 + BUMPER
HIGH_GAP = 0.45                                             # bumper to grid when scoring high
BASE_OFF = (_bu * _hx - _bw * _hz, _bu * _hz + _bw * _hx)   # the same with the wrist leaning
HIGH = (FRONT + HIGH_GAP + 39.75 - BASE_OFF[0] - PIVOT_X) / c
TRAVEL = HIGH / 2
PIVOT = (PIVOT_X, 47.0 - BASE_OFF[1] - HIGH * s)            # cone base 1 in over the 46 in post
O = (PIVOT[0] - TO_PIVOT[0], PIVOT[1] - TO_PIVOT[1])       # middle of the cone bay, wrist level, lift down
h = lambda u, w: [round(O[0] + u, 4), round(O[1] + w, 4)]
half = (CONE_GAP + ROLL_D) / 2
ctr = lambda teeth: (teeth - 20) * PITCH / 2               # center distance of equal 20T pulleys
jw = math.sqrt(ctr(BELT) ** 2 - (half - JACK) ** 2)
CUBE_ROLLER = half - ctr(BELT_LONG)
bay = -half + -CUBE_ROLLER - ROLL_D                         # open gap of the cube bay
cu = (CUBE_ROLLER - half) / 2                               # middle of the cube bay
CUBE_UP = 0.75                                              # cube middle above the roller plane when held

def place(stroke, wrist, u, w):
    """A head point, in the field, at a lift stroke (sum of both stages) and wrist angle."""
    a, b, t = u - TO_PIVOT[0], w - TO_PIVOT[1], R(wrist)
    return PIVOT[0] + stroke * c + a * math.cos(t) - b * math.sin(t), PIVOT[1] + stroke * s + a * math.sin(t) + b * math.cos(t)

base = CONE_H - TIP                                         # cone base below the roller plane
stroke_for = lambda base_z: (base_z + base + TO_PIVOT[1] - PIVOT[1]) / s
MID, SHELF = (35 - BASE_OFF[1] - PIVOT[1]) / s, stroke_for(37.375)
shelf_x = place(SHELF, 0, 0, 0)[0]
grid_high, grid_mid, sub_cone = FRONT + HIGH_GAP, PIVOT[0] + MID * c + BASE_OFF[0] - 22.75, shelf_x - 6.5
# Cube on the shelf: wrist 55, rollers 3 in short of the cube's middle
CW, back = 55, 3.0
t = R(CW)
def cube_shelf():
    z = 37.375 + CUBE / 2
    # the cube middle sits `back` in front of the roller plane, along the mouth
    q = (z - place(0, CW, cu, -back)[1]) / s
    return q, place(q, CW, cu, -back)[0]
CS, cube_x = cube_shelf()
sub_cube = cube_x - 6.5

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
                "pts": [[10.9, PIVOT[1] - .2], [10.4, PIVOT[1] + 1], [9.2, PIVOT[1] + 1.2], [1, on(1) + 1], [1.8, on(1.8) - 1], [9.9, PIVOT[1] - 1.2]]}
# Head: three identical rollers
for k, n, u in (("roll_front", "Front roller", half), ("roll_mid", "Middle roller", -half), ("roll_cube", "Cube roller", CUBE_ROLLER)):
    q = h(u, 0); P[k] = {"n": n + ", 3 in compliant wheels", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": ROLL_D, "w0": -4.25, "w1": 4.25, "lb": 0.9, "trace": k == "roll_front"}
cheek = [(half + .85, -.45), (half + .85, .6), (1.95, 4.3), (.9, 6.1), (-1.5, 6.1), (-3.0, 5.9), (-12, 5.9), (-16.6, 2.9), (-17.2, 1.5), (-16.6, .3), (CUBE_ROLLER - .6, -.85), (CUBE_ROLLER + .6, -.85), (CUBE_ROLLER + 2.2, .9), (-4.6, .9), (-half - .7, -.85), (half + .4, -.85)]
P["cheek"] = {"n": "Intake side plates", "k": "plate", "s": "poly", "pl": "side", "g": "head", "w0": 6.0, "w1": 6.25, "mir": True, "rd": 0.4, "lb": 3.0, "pts": [h(*q) for q in cheek]}
P["tip_stop"] = {"n": "Cone tip socket, printed", "k": "printed", "s": "box", "pl": "side", "g": "head", "u": h(0, 0)[0], "v": h(0, TIP + .35)[1], "a": 2.4, "b": 0.7, "w0": -2.9, "w1": 2.9, "lb": 0.3}
P["cube_stop"] = {"n": "Cube back stop, polycarbonate", "k": "poly", "s": "bar", "pl": "side", "g": "head", "u": h(-12, 0)[0], "v": h(0, 5.65)[1], "u2": h(-3.1, 0)[0], "v2": h(0, 5.65)[1], "t": 0.125, "w0": -6, "w1": 6, "lb": 0.5}
# Detail
q = h(-JACK, jw); P["gear_a"] = {"n": "40T gear, drives middle roller", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 2.0, "w0": 6.35, "w1": 6.85, "fine": True}
q = h(JACK, jw); P["gear_b"] = {"n": "40T gear, drives front roller", "k": "roller", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 2.0, "w0": 6.35, "w1": 6.85, "fine": True}
ang = R(70); q = h(-JACK + 1.4 * math.cos(ang), jw + 1.4 * math.sin(ang))
P["intake_motor"] = {"n": "Intake motor, Kraken X44, 16T pinion", "k": "motor", "s": "circle", "g": "head", "pl": "side", "u": q[0], "v": q[1], "d": 1.9, "w0": 3.1, "w1": 6.0, "fine": True, "lb": 0.75}
pul = 20 * PITCH / math.pi
for k, n, a, b in (("pl_a", "gear_a", "gear_a", "roll_mid"), ("pl_b", "gear_b", "gear_b", "roll_front"), ("pl_c", "roll_front", "roll_front", "roll_cube")):
    pass
for k, n, who, t1 in (("belt_a", "Belt to middle roller, 60T", ("gear_a", "roll_mid"), 7.0), ("belt_b", "Belt to front roller, 60T", ("gear_b", "roll_front"), 7.0), ("belt_c", "Belt from front to cube roller, 185T, left side", ("roll_front", "roll_cube"), -7.18)):
    P[k] = {"n": n, "k": "belt", "s": "belt", "g": "head", "pl": "side", "of": list(who), "t1": 20, "t2": 20, "w0": t1, "w1": t1 + .36, "fine": True}
P["wrist_shaft"] = {"n": "Wrist shaft, MAXSpline", "k": "shaft", "s": "circle", "g": "carriage", "pl": "side", "u": PIVOT[0], "v": PIVOT[1], "d": 1.1, "w0": -9.6, "w1": 9.6, "fine": True, "lb": 1.2}
P["wrist_motor"] = {"n": "Wrist motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "carriage", "pl": "side", "u": -3.6, "v": round(on(-3.6) + 2.6, 2), "d": 2.4, "w0": 1.9, "w1": 9.35, "fine": True, "lb": 2.9}
P["stage_tie"] = {"n": "Middle stage tie, 1 x 1", "k": "frame", "s": "box", "g": "stage", "pl": "side", "u": -8.0, "v": round(on(-8.0) + 1.85, 2), "a": 1, "b": 1, "r": SLOPE, "w0": -12.1, "w1": 12.1, "fine": True, "lb": 0.6}
P["car_tie"] = {"n": "Carriage tie, 2 x 1", "k": "frame", "s": "bar", "g": "carriage", "pl": "side", "u": -6.0, "v": round(on(-6.0), 2), "u2": round(-6.0 + 2 * c, 2), "v2": round(on(-6.0) + 2 * s, 2), "t": 1, "w0": -9.6, "w1": 9.6, "fine": True, "lb": 0.8}
P["mast_tie"] = {"n": "Mast tie, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": -3.5, "v": 9.5, "a": 1, "b": 2, "w0": -12.6, "w1": 12.6, "fine": True, "lb": 0.9}
P["mast_tie2"] = {"n": "Front mast tie, 2 x 1", "k": "frame", "s": "box", "g": "mast", "pl": "side", "u": 3.5, "v": 5.0, "a": 1, "b": 2, "w0": -12.6, "w1": 12.6, "fine": True, "lb": 0.9}
P["lift_motor"] = {"n": "Lift motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "mast", "pl": "side", "u": -6.2, "v": 9.6, "d": 2.4, "w0": 4.6, "w1": 11.0, "fine": True, "lb": 3.0}
for k, n, u, v, a, b, w0, w1, lb in (("battery", "Battery", -10.0, 5.1, 3, 6.6, -3.57, 3.57, 13.35), ("pdh", "Power hub, REV PDH", -3.4, 2.65, 4.4, 1.6, -4.45, 4.45, 1.2), ("core", "Systemcore", 2.5, 2.35, 2.8, 1.1, -2.7, 2.7, 0.6), ("breaker", "Main breaker", -7.0, 2.85, 1.7, 2, -3, 0, 0.5), ("radio", "Radio, VH-109", 6.0, 2.9, 1.2, 2.1, -2.3, 2.3, 0.4)):
    P[k] = {"n": n, "k": "elec", "s": "box", "g": "elec", "pl": "side", "u": u, "v": v, "a": a, "b": b, "w0": w0, "w1": w1, "lb": lb, "fine": True, **({"c": "black"} if k == "battery" else {"c": "dark"} if k != "pdh" else {})}
# Floor cube intake under the front of the lift. It hands the cube up to the claw. Drawn with its joint at 0 on the floor.
# One powered roller and a bash bar, like the 2026 robot: 2 in polycarbonate tube, and a 2 x 1 tube in front of and above it.
# A bent polycarbonate scoop is the other side of the pinch, so there is no second roller, shaft or belt.
CROLL = 2.0                                                 # roller tube
CL, CTILT = (17.4, 3.6), 30                                 # lines up with the claw's middle roller at the handoff; slope of the mouth
SCOOP, CGAP = 1.75, 11.0                                    # scoop face and roller center, measured along the mouth from CL
BASH = (0.9, 2.85)                                          # bash bar from the roller, intake on the floor, as on the 2026 robot
CU = (CL[0] + CGAP * math.cos(R(CTILT)), CL[1] + CGAP * math.sin(R(CTILT)))
_cd = (SCOOP + CGAP - CROLL / 2) / 2                         # middle of the cube along the mouth
CH = (CL[0] + _cd * math.cos(R(CTILT)) - CUBE_UP * math.sin(R(CTILT)), CL[1] + _cd * math.sin(R(CTILT)) + CUBE_UP * math.cos(R(CTILT)))
# Handoff: the two pairs of rollers face each other, 3.3 in between centers. The pivot is the one point that
# turns the held cube from the floor pose into that line.
HAND_W, HAND_LIFT, HAND_GAP = -60, 4.0, 2.8                 # claw angle, lift height, roller plane to roller plane
HAND = HAND_W + 90 - (CTILT - 90)                           # cube intake angle
_to, _d = place(HAND_LIFT, HAND_W, cu, CUBE_UP), HAND_GAP + 2 * CUBE_UP
_from = (_to[0] - _d * math.cos(R(HAND_W + 90)), _to[1] - _d * math.sin(R(HAND_W + 90)))
_k = .5 / math.tan(R(HAND / 2))
CP = ((CH[0] + _from[0]) / 2 - _k * (_from[1] - CH[1]), (CH[1] + _from[1]) / 2 + _k * (_from[0] - CH[0]))
CSTOW, REST = 112.0, 62.0                                   # start, and while the lift works
back = lambda p: [round(p[0], 3), round(p[1], 3)]
def cturn(p, a):
    x, z = p[0] - CP[0], p[1] - CP[1]
    return CP[0] + x * math.cos(R(a)) - z * math.sin(R(a)), CP[1] + x * math.sin(R(a)) + z * math.cos(R(a))
along = lambda d, n: (CL[0] + d * math.cos(R(CTILT)) - n * math.sin(R(CTILT)), CL[1] + d * math.sin(R(CTILT)) + n * math.cos(R(CTILT)))
P["cube_up"] = {"n": "Ground intake roller, 2 in polycarbonate tube", "k": "roller", "s": "circle", "g": "cuber", "pl": "side", "u": round(CU[0], 3), "v": round(CU[1], 3), "d": CROLL, "w0": -7.25, "w1": 7.25, "lb": .6, "trace": True}
_b = (CU[0] + BASH[0], CU[1] + BASH[1])
P["bash"] = {"n": "Bash bar, 2 x 1 tube", "k": "frame", "s": "box", "g": "cuber", "pl": "side", "u": round(_b[0], 3), "v": round(_b[1], 3), "a": 1, "b": 2, "r": 12, "w0": -7.5, "w1": 7.5, "lb": .6}
P["cube_arm"] = {"n": "Ground intake side plates, 1/4 in polycarbonate", "k": "plate", "s": "poly", "pl": "side", "g": "cuber", "w0": 7.5, "w1": 7.75, "mir": True, "rd": .6, "lb": 1.3,
                 "pts": [back(q) for q in ((CP[0] - .9, CP[1] - .4), (CP[0] + .5, CP[1] - .9), along(SCOOP - .5, 5.2), along(SCOOP - .5, 1.5), along(SCOOP + .9, 1.5), along(SCOOP + 2.2, 4.0), along(CGAP - 2.6, 2.2), along(CGAP - .9, -.5), along(CGAP + .5, -.9), (_b[0] + .75, _b[1] - .8), (_b[0] + .4, _b[1] + 1.2), (_b[0] - .9, _b[1] + 1.1), along(7.9, 7.1), along(7.0, 7.5), along(3.4, 6.9), (CP[0] - .2, CP[1] + .95))]}
a, b, e = back(along(SCOOP - .06, -1.2)), back(along(SCOOP - .06, 5.65)), back(along(SCOOP + 4.6, 5.65))
P["scoop"] = {"n": "Scoop, one bent 1/8 in polycarbonate sheet", "k": "poly", "s": "bar", "pl": "side", "g": "cuber", "u": a[0], "v": a[1], "u2": b[0], "v2": b[1], "t": .125, "w0": -7.5, "w1": 7.5, "lb": .5}
P["cube_back"] = {"n": "Scoop, back of the same sheet", "k": "poly", "s": "bar", "pl": "side", "g": "cuber", "u": b[0], "v": b[1], "u2": e[0], "v2": e[1], "t": .125, "w0": -7.5, "w1": 7.5, "lb": .3}
P["cube_hold"] = {"n": "Cube intake pivot plates, 1/4 in aluminum", "k": "plate", "s": "poly", "pl": "side", "g": "mast", "w0": 5.5, "w1": 5.75, "mir": True, "rd": .5, "lb": .9, "pts": [back(q) for q in ((CP[0] + 1, CP[1] - .2), (CP[0] + .6, CP[1] + .9), (CP[0] - .6, CP[1] + .9), (CP[0] - 3.9, CP[1] + .8), (CP[0] - 3.9, CP[1] - .2), (CP[0] - .9, CP[1] - 1.8), (11.2, 3.75), (12.9, 3.75), (12.9, 4.6))]}
P["cube_shaft"] = {"n": "Ground intake pivot, MAXSpline", "k": "shaft", "s": "circle", "pl": "side", "g": "mast", "u": round(CP[0], 3), "v": round(CP[1], 3), "d": 1.1, "w0": -7.9, "w1": 7.9, "lb": .9}
# Roller motor: 16T to 30T pulleys as in 2026, on a 100T belt outside the plate
_c = (lambda k: (k + math.sqrt(k * k - 8 * (14 * PITCH / math.pi) ** 2 / 4)) / 4)(100 * PITCH - 23 * PITCH)
_n = 6.42                                                     # clears the cube and the back of the scoop
a = back(along(CGAP - math.sqrt(_c ** 2 - _n ** 2), _n))
P["cube_motor"] = {"n": "Ground intake motor, Kraken X44", "k": "motor", "s": "circle", "g": "cuber", "pl": "side", "u": a[0], "v": a[1], "d": 1.9, "w0": 4.6, "w1": 7.5, "fine": True, "lb": .75}
P["cube_belt"] = {"n": "Belt to the roller, 100T, 16T to 30T", "k": "belt", "s": "belt", "g": "cuber", "pl": "side", "of": ["cube_motor", "cube_up"], "t1": 16, "t2": 30, "w0": 7.8, "w1": 8.16, "fine": True}
P["cube_swing"] = {"n": "Cube pivot motor and gearbox, Kraken X60", "k": "motor", "s": "circle", "g": "mast", "pl": "side", "u": round(CP[0] - 3.1, 3), "v": round(CP[1] + 1.5, 3), "d": 2.4, "w0": -5.4, "w1": 1.0, "fine": True, "lb": 2.9}
# Game pieces
cone = lambda o, b: [[round(o[0] + x, 3), round(o[1] + b + z, 3)] for x, z in ((-4.19, 0), (4.19, 0), (4.19, .9), (3.3, .9), (.88, CONE_H), (-.88, CONE_H), (-3.3, .9), (-4.19, .9))]
yes = {"cone": ["transit", "low", "mid", "high", "shelf_cone"], "cube": ["hand_over", "mid_cube", "high_cube"]}
P["cone"] = {"n": "Cone", "k": "piece", "c": "orange", "s": "poly", "pl": "side", "g": "head", "w0": -4.19, "w1": 4.19, "pts": cone(O, -base), "in": yes["cone"], "lb": 1.44}
q = h(cu, CUBE_UP); P["cube"] = {"n": "Cube", "k": "piece", "c": "blue", "ball": False, "s": "box", "pl": "side", "g": "head", "u": q[0], "v": q[1], "a": CUBE, "b": CUBE, "rd": 1.5, "w0": -4.75, "w1": 4.75, "in": yes["cube"], "lb": 0.16}
P["fcube"] = {"n": "Cube from the floor", "k": "piece", "c": "blue", "ball": False, "s": "box", "pl": "side", "g": "cuber", "u": round(CH[0], 3), "v": round(CH[1], 3), "a": CUBE, "b": CUBE, "r": CTILT, "rd": 1.5, "w0": -4.75, "w1": 4.75, "in": ["floor_cube", "carry_cube", "hand_off"], "lb": 0.16}
P["cube_on"] = {"n": "Cube on the shelf", "k": "piece", "c": "blue", "ball": False, "s": "box", "pl": "side", "g": "sub", "u": 6.5, "v": 37.375 + CUBE / 2, "a": CUBE, "b": CUBE, "rd": 1.5, "w0": -4.75, "w1": 4.75, "in": ["shelf_cube"]}
for k, n, e, g, i in (("grid_cone", "Grid, cone nodes", "grid_cone", "grid", ["low", "mid", "high"]), ("grid_cube", "Grid, cube nodes", "grid_cube", "grid", ["mid_cube", "high_cube"]), ("sub", "Double substation", "double_sub", "sub", ["shelf_cone", "shelf_cube"])):
    P[k] = {"n": n, "k": "field", "s": "element", "pl": "side", "g": g, "e": e, "u": 0, "v": 0, "w0": {"grid_cone": -11, "grid_cube": -9.125, "double_sub": -7}[e], "w1": {"grid_cone": 11, "grid_cube": 9.125, "double_sub": 7}[e], "in": i}
# Cube shots, with air drag. Drag coefficient 1.0 is a guess. The cube is a 9.5 in box of 2.5 oz
TOUCH = FRONT + HIGH_GAP
DRAG = .5 * 1.2 * 1.0 * (CUBE * .0254) ** 2 / .071 * .0254       # per inch
def fly(x, z, up, v):
    vx, vz, dt, path = v * math.cos(R(up)), v * math.sin(R(up)), .002, [(x, z)]
    while z > 0 and len(path) < 1500:
        q = math.hypot(vx, vz); vx -= DRAG * q * vx * dt; vz -= (386.1 + DRAG * q * vz) * dt
        x += vx * dt; z += vz * dt; path.append((x, z))
    return path
def shoot(k, x, z, up, wall, top, node, floor):
    """Slowest speed that lands the cube's middle on the node. Robot touching the grid."""
    lo, hi = 36, 480
    for _ in range(30):
        v = (lo + hi) / 2; p = fly(x, z, up, v)
        end = next((b[0] for a, b in zip(p, p[1:]) if b[1] < a[1] and b[1] <= floor + CUBE / 2), -99)
        lo, hi = (v, hi) if end < TOUCH + node else (lo, v)
    over = next(b[1] for b in p if b[0] >= TOUCH + wall) - CUBE / 2 - top
    last = next(i for i, b in enumerate(p) if b[0] >= TOUCH + node - .1)
    pts = [p[round(last * f / 10)] for f in range(11)]
    P["way_" + k] = {"n": "Way of the cube", "k": "guide", "s": "flow", "pl": "side", "g": "", "w0": -1, "w1": 1, "pts": [[round(a, 2), round(b, 2)] for a, b in pts], "d": CUBE, "rd": 3, "speed": round(v), "count": 1, "every": 0.5, "c": "blue", "in": [k]}
    print(f"{k}: leaves at {v/12:.1f} ft/s, {up:.0f} degrees up, clears the wall by {over:.1f} in")
NODE_MID, NODE_HIGH = (14.25, 23.5, 22.75, 20.5), (31.625, 35.5, 40.125, 32.5)
CLAW_HIGH = 20.0
shoot("mid_cube", *place(0, 90, cu, CUBE_UP), 0, *NODE_MID)
shoot("high_cube", *place(CLAW_HIGH, 90, cu, CUBE_UP), 0, *NODE_HIGH)
groups = {
    "mast": {"n": "Mast", "o": 1, "up": ""},
    "stage": {"n": "Lift, middle stage", "o": 2, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": round(on(0), 3), "a": SLOPE, "min": 0, "max": TRAVEL}},
    "carriage": {"n": "Lift, carriage", "o": 3, "up": "stage", "j": {"t": "slide", "pl": "side", "u": 5, "v": round(on(5), 3), "a": SLOPE, "min": 0, "max": TRAVEL, "with": "stage", "x": 1}},
    "head": {"n": "Wrist and intake", "o": 4, "up": "carriage", "j": {"t": "pivot", "pl": "side", "u": PIVOT[0], "v": PIVOT[1], "min": HAND_W, "max": 90}},
    "cuber": {"n": "Floor cube intake", "o": 6, "up": "", "j": {"t": "pivot", "pl": "side", "u": CP[0], "v": CP[1], "min": 0, "max": CSTOW}},
    "elec": {"n": "Electronics", "o": 5, "up": ""},
    "grid": {"n": "Grid, distance", "o": 20, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": 5, "a": 0, "min": FRONT, "max": 60}},
    "sub": {"n": "Substation, distance", "o": 21, "up": "", "j": {"t": "slide", "pl": "side", "u": 0, "v": 37, "a": 0, "min": FRONT, "max": 60}}}
r2 = lambda x: round(x, 3)
LOW, LOW_LIFT = -25, 5.0
low_x = place(LOW_LIFT, LOW, 0, 0)[0]
V = lambda stroke, wrist, cuber=REST, **k: {"stage": r2(stroke / 2), "head": wrist, "cuber": cuber, **{a: r2(b) for a, b in k.items()}}
positions = {
    "start": {"n": "Start", "o": 1, "start": True, "v": V(0, 90, CSTOW), "say": "Lift down, claw and cube intake folded up. Everything is inside the frame."},
    "floor_cube": {"n": "Cube from the floor", "o": 2, "set": "Floor cube", "v": V(0, 90, 0), "say": "The cube intake swings down over the front bumper . Its one roller grabs the cube and pulls it up into the scoop, and the bash bar in front takes the hits. The claw stays folded."},
    "carry_cube": {"n": "Intake up", "o": 3, "set": "Floor cube", "v": V(0, 90, REST), "say": "The intake lifts the cube under the lift. It also rests here, empty, whenever the lift is working."},
    "hand_off": {"n": "Handoff", "o": 4, "set": "Floor cube", "v": V(HAND_LIFT, HAND_W, HAND), "say": "The lift rises 4 in and the claw swings down until its cube rollers face the open side of the intake. The cube already reaches into the claw."},
    "hand_over": {"n": "Claw has the cube", "o": 5, "set": "Floor cube", "v": V(HAND_LIFT, HAND_W, HAND), "say": "The intake roller reverses and both claw rollers pull the cube out of the scoop, 4.3 in straight across."},
    "mid_cube": {"n": "Cube mid", "o": 6, "set": "Cube", "v": V(0, 90, grid=TOUCH), "say": "The claw tosses the cube from its folded position. The lift stays down."},
    "high_cube": {"n": "Cube high", "o": 7, "set": "Cube", "v": V(CLAW_HIGH, 90, grid=TOUCH), "say": "The lift goes up about half way, and the claw tosses the cube."},
    "shelf_cube": {"n": "Cube from the shelf", "o": 8, "set": "Cube", "v": V(CS, CW, sub=sub_cube), "say": "The claw can also take cubes straight from the shelf."},
    "shelf_cone": {"n": "Cone from the shelf", "o": 9, "set": "Cone", "v": V(SHELF, 0, sub=sub_cone), "say": "The claw comes straight down over an upright cone. The front and middle rollers pull it up by its tip into the socket."},
    "transit": {"n": "Carry cone", "o": 10, "set": "Cone", "v": V(0, 90), "say": "Folded for driving. The cone lies level above the front bumper."},
    "low": {"n": "Cone low", "o": 11, "set": "Cone", "v": V(LOW_LIFT, LOW, grid=max(FRONT, low_x - 8)), "say": "The lift rises 5 in to clear the cube intake, the wrist tips down over the hybrid node, and the rollers push the cone out."},
    "mid": {"n": "Cone mid", "o": 12, "set": "Cone", "v": V(MID, LEAN, grid=grid_mid), "say": "The wrist leans up 8 degrees, which swings the cone's base forward over the post. Then the lift lowers it on."},
    "high": {"n": "Cone high", "o": 13, "set": "Cone", "v": V(HIGH, LEAN, grid=grid_high), "say": "Full lift, with the same 8 degree lean. The base hangs 1 in over the post."}}
dims = {
    "pivot_up": {"n": "Wrist pivot off the carpet", "a": ["#floor"], "b": ["@head"], "ax": "v", "view": "side", "off": -24, "in": ["start", "transit"]},
    "arm": {"n": "Wrist pivot to front roller", "a": ["@head"], "b": ["roll_front", "c"], "ax": "d", "view": "side", "off": 9, "in": ["mid", "high", "low"]},
    "cone_gap": {"n": "Cone bay, roller to roller", "a": ["roll_mid", "c"], "b": ["roll_front", "c"], "ax": "d", "view": "side", "off": -4, "in": ["shelf_cone", "mid", "high"]},
    "cube_gap": {"n": "Cube bay, roller to roller", "a": ["roll_cube", "c"], "b": ["roll_mid", "c"], "ax": "d", "view": "side", "off": 5, "in": ["start", "shelf_cube"]}}
pair = lambda a, b: "|".join(sorted((a, b)))
ok = [pair(*x) for x in (("cube_arm", "cube_shaft"), ("fcube", "scoop"), ("fcube", "cube_back"), ("fcube", "cube_up"), ("fcube", "roll_mid"), ("fcube", "roll_cube"), ("cube", "scoop"), ("cube", "cube_back"), ("cube", "cube_up"), ("@mast", "@stage"), ("@carriage", "@stage"), ("@carriage", "@head"), ("cone", "roll_front"), ("cone", "roll_mid"), ("cone", "tip_stop"), ("cube", "roll_mid"), ("cube", "roll_cube"))]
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
print(f"cube intake pivot {CP[0]:.2f}, {CP[1]:.2f}, handoff at {HAND} degrees")
