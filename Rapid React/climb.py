"""Steps the climb from the floor to the traversal bar, checks clearances, and writes climb.html from climb.template.html.
Run: python climb.py      Needs shapely. Rigid robot, side view, weight and CG are guesses from layout.py."""
import json
from math import copysign, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
import layout as Y

G, K2 = 386.1, 100.0        # in/s^2, and radius of gyration squared (10 in, GUESS)
BARS = [(0.0, Y.MID), (Y.RUN, Y.MID + Y.RISE), (2 * Y.RUN, Y.MID + 2 * Y.RISE)]
WALL = 2 * Y.RUN + 39
FPS = 20


PARTS = json.loads((Path(__file__).parent / "rapid-react.json").read_text())["parts"]


def outline(n):
    """Side outline of a sketch part, as drawn in the start position."""
    p = PARTS[n]
    if p["s"] == "circle":
        return Point(p["u"], p["v"]).buffer(p["d"] / 2)
    if p["s"] == "box":
        return box(p["u"] - p["a"] / 2, p["v"] - p["b"] / 2, p["u"] + p["a"] / 2, p["v"] + p["b"] / 2)
    if p["s"] == "bar":
        return LineString([(p["u"], p["v"]), (p["u2"], p["v2"])]).buffer(p["t"] / 2, cap_style=2)
    if p["s"] == "plate":
        return MultiPoint([(0, 0)]).buffer(0).union(unary_union([outline(q).buffer(p["m"]) for q in p["of"]]).convex_hull)
    return Polygon(p["pts"])


FIXED = {"bumpers": box(-17.75, 1, 17.75, 6), "frame and modules": box(-14, 1.75, 14, 6.2), "arm towers": unary_union([outline(n) for n in ("tower", "tower2", "stop")]),
         "telescope": outline("t_out"), "battery": outline("battery"),
         "intake, stowed": unary_union([outline(n) for n in ("i_roll", "i_roll2", "i_bar", "i_side", "i_arm2", "i_rmotor")]),
         "shooter and feed": unary_union([outline(n) for n in ("feed", "fly", "ramp", "front", "hood", "splate", "smotor", "fmotor", "floor0", "floor1")])}


INTAKE = FIXED.pop("intake, stowed")
DOWN = {}


def intake(a):
    """Intake outline, a degrees down from stowed."""
    a = round(a, 1)
    if a not in DOWN: DOWN[a] = affinity.rotate(INTAKE, a, origin=Y.IN_PIVOT)
    return DOWN[a]


def shapes(s, arm, down=0):
    """Side outlines in the robot frame that a bar must not run into."""
    out = dict(FIXED); out["intake"] = intake(down); out["telescope hook"] = Polygon([(Y.BAR_X + x, s + z) for x, z in Y.HOOK])
    a = affinity.rotate(Polygon([(Y.PIVOT[0] + x, Y.PIVOT[1] + Y.ARM + z) for x, z in Y.HOOK]), arm - Y.ARM_FWD, origin=Y.PIVOT)
    post = affinity.rotate(box(Y.PIVOT[0] + .86, Y.PIVOT[1], Y.PIVOT[0] + 1.86, Y.PIVOT[1] + Y.ARM), arm - Y.ARM_FWD, origin=Y.PIVOT)
    out["arm hook"], out["arm"] = a, post
    return out


def to_robot(p, grip, bar, th):
    """World point p in the robot frame, when robot point `grip` sits on `bar` and the robot is tilted th (nose up is +)."""
    dx, dz = p[0] - bar[0], p[1] - bar[1]
    return grip[0] + dx * cos(th) + dz * sin(th), grip[1] - dx * sin(th) + dz * cos(th)


frames, near, wall = [], {}, 99


def log(t, grip, bar, th, s, arm, say, skip=(), down=0):
    global wall
    if len(frames) <= t * FPS:
        frames.append([round(grip[0], 2), round(grip[1], 2), round(bar[0], 2), round(bar[1], 2), round(degrees(th), 2), round(s, 2), round(arm, 1), say, round(down)])
        sh = shapes(s, arm, down)
        for x, z in ((17.75, 1), (17.75, 6)):
            wall = min(wall, WALL - bar[0] - (x - grip[0]) * cos(th) + (z - grip[1]) * sin(th))
        for i, b in enumerate(BARS):
            p = Point(to_robot(b, grip, bar, th))
            for n, q in sh.items():
                if (i, n) in skip or ("*", n) in skip or (i, "*") in skip:
                    continue
                c = q.distance(p) - Y.PIPE / 2
                k = f"{n}"
                if c < near.get(k, (99,))[0]:
                    near[k] = (round(c, 2), ["mid", "high", "traversal"][i], say, round(t, 1), round(degrees(th)))


BUMPERS = FIXED["bumpers"]
EDGE = INTAKE.simplify(.03)
IN_I = 14 / G * 130 + 1.0     # intake inertia about its pivot with the motor, lb in s^2, GUESS


def press(p0, pv, solid, k, c, mu):
    """Push of the old bar on the robot: force x, z in lb and where it acts. p0 bar center and pv its speed, robot frame."""
    q = Point(p0); n = nearest_points(solid.boundary, q)[0]; d = hypot(n.x - p0[0], n.y - p0[1]) or 1e-9
    if solid.contains(q): d = -d                # pressed in past the middle of the bar
    if d >= Y.PIPE / 2: return None
    nx, nz = (n.x - p0[0]) / d, (n.y - p0[1]) / d
    into = pv[0] * nx + pv[1] * nz; f = max(0, k * (Y.PIPE / 2 - d) + c * into)
    tx, tz = pv[0] - into * nx, pv[1] - into * nz; w = hypot(tx, tz) + 1
    return f * nx + mu * f * tx / w, f * nz + mu * f * tz / w, n.x, n.y, f, Y.PIPE / 2 - d


def climb(mu, speed, out=Y.CUSHION, grip=1400, wait=33.6, give=3, accel=200, inner=.45, outer=.75, calm=20, rest=(.35, .6), k=300, c=8):
    """mu: friction of the hook lining. out: degrees the intake is held down from stowed when the old bar hits it.
    grip: torque at which its motor gives way, lb in. wait, give: pull to this height, then let out by up to this much
    at the bottom of each swing and pull near its ends, until the swing is small."""
    global frames, near, wall, hits, up
    up = 0
    frames, near, wall, hits = [], {}, 99, []; t = 0; dt = .002; worst = 0; down = 0
    touch = (("*", "telescope hook"), ("*", "arm hook"), ("*", "arm"))
    def ease(T, f, say, skip=touch):
        nonlocal t, down
        n = int(T / dt)
        for i in range(n):
            k = i / n; g, bar, th, s, arm = f(k * k * (3 - 2 * k)); log(t, g, bar, th, s, arm, say, skip, down); t += dt; down = max(0, down - 250 * dt)
    lo, hi = Y.HOOK_LOW, Y.HOOK_HIGH; eq = lambda p: -Y.tilt(p)
    ground = lambda x: ((Y.BAR_X, Y.MID), (x, Y.MID))
    ease(1.6, lambda k: (*ground(-75 + 85 * k), 0, lo, 0), 0)
    ease(1.0, lambda k: (*ground(10), 0, lo + (hi - lo) * k, 0), 0)
    ease(.6, lambda k: (*ground(10 - 10 * k), 0, hi, 0), 0)
    def defl(s):                                    # the bar pushes the arm aside on its way down
        d = s - Y.CATCH[1]; return -3.5 * max(0, 1 - abs(d - 2) / 2) if 0 < d < 4 else 0
    ease((hi - lo) / speed + .4, lambda k: ((Y.BAR_X, hi + (lo - hi) * k), BARS[0], eq((Y.BAR_X, hi + (lo - hi) * k)) * min(1, k * 3), hi + (lo - hi) * k, defl(hi + (lo - hi) * k)), 1)
    th = eq((Y.BAR_X, lo))
    for i in range(3):
        bar = BARS[i]; th0 = th
        def tip(k):
            a = Y.SWING * k; r = radians(a - Y.ARM_FWD)
            g = (Y.PIVOT[0] - Y.ARM * sin(r), Y.PIVOT[1] + Y.ARM * cos(r)); return g, bar, eq(g) + (th0 - eq(Y.CATCH)) * (1 - k), lo + .8 + 5 * k, a
        ease(1.2, tip, 2)
        if i == 2:
            ease(1, lambda k: (Y.REST, bar, eq(Y.REST), lo + 5.8, Y.SWING), 5); break
        side = radians(3.6)
        ease(1.1, lambda k: (Y.REST, bar, eq(Y.REST) - side * (max(0, 1 - abs(k - .88) / .12)), lo + 5.8 + (hi - lo - 5.8) * k, Y.SWING), 3)
        ease(.3, lambda k: (Y.REST, bar, eq(Y.REST), hi + (Y.REACH[1] - hi) * k, Y.SWING), 3)
        # free swing under the next bar. h is angular momentum about it
        bar = BARS[i + 1]; a = Y.CG[0] - Y.BAR_X; s = Y.REACH[1] - .5; th = eq(Y.REST); h = 0; w = 0; lift = low = met = False; old = BARS[i]; pp = None; t0 = t; v = 0; arm = Y.SWING; done = None
        while True:
            B = Y.CG[1] - s; I = K2 + a * a + B * B; om = (h - a * -v) / I
            L = sqrt(a * a + B * B); phi = th - eq((Y.BAR_X, s)); amp = hypot(phi, om / sqrt(G * L / I)); worst = max(worst, abs(phi)); up = max(up, degrees(th))
            low = low or s <= wait + .3; lift = lift or low and degrees(amp) < calm and abs(phi) > .6 * amp
            if lift: pull = s > lo
            elif low: pull = s > wait and abs(phi) > outer * amp
            else: pull = s > wait and t - t0 > .15 and not rest[0] < t - t0 < rest[1]
            brake = lambda d: min(speed, sqrt(2 * .8 * accel * max(d, 0)))       # slows in time to stop d further on
            goal = -brake(s - (lo if lift else wait)) if pull else brake(wait + give - s) if low and not lift and abs(phi) < inner * amp else 0
            v += max(-accel * dt, min(accel * dt, goal - v)); s += v * dt
            if s < lo: s = lo; v = max(v, 0)                # bottom of the telescope
            # the old bar against the intake, which its motor holds like a slipping brake, and against the bumpers
            p = to_robot(old, (Y.BAR_X, s), bar, th); tq = 0
            if t - t0 > .3 and not met: down = min(out, down + 250 * dt)
            if pp and t - t0 > .3:
                pv = ((p[0] - pp[0]) / dt, (p[1] - pp[1]) / dt); z = radians(down); X, Z = Y.IN_PIVOT
                F = []
                q = Y.stow(p, down); wv = (pv[0] + w * (p[1] - Z), pv[1] - w * (p[0] - X))          # bar seen from the intake
                f = press(q, (cos(z) * wv[0] + sin(z) * wv[1], -sin(z) * wv[0] + cos(z) * wv[1]), EDGE, k, c, .3)
                if f:
                    met = True; fx, fz = cos(z) * f[0] - sin(z) * f[1], sin(z) * f[0] + cos(z) * f[1]; P = Y.stow((f[2], f[3]), -down)
                    tq = (P[0] - X) * fz - (P[1] - Z) * fx; F.append((fx, fz, *P, f[4], "intake"))
                f = press(p, pv, BUMPERS, k, c, .3)
                if f: F.append((*f[:5], "bumper"))
                for f in F:
                    h += ((f[2] - Y.BAR_X) * f[1] - (f[3] - s) * f[0]) / (Y.WEIGHT / G) * dt
                    hits.append((round(t, 2), i, round(f[4]), round(f[2], 1), round(f[3], 1), round(s, 1), round(degrees(th)), round(down), f[5], round(-(f[0] * (f[2] - X) + f[1] * (f[3] - Z)) / hypot(f[2] - X, f[3] - Z)), round(hypot(f[2] - X, f[3] - Z), 1)))     # the last two: push toward the pivot, and distance from it
            if met:                                 # counterclockwise is down. The motor only resists, up to its grip
                w += tq / IN_I * dt; w -= copysign(min(abs(w), grip / IN_I * dt), w); down += degrees(w) * dt
                if down <= 0: down = 0; w = max(0, w)
                if down >= Y.STOW: down = Y.STOW; w = min(0, w)
            pp = p
            h += (-G * (a * cos(th) - B * sin(th)) - mu * Y.PIPE / 2 * G * copysign(1, om)) * dt if abs(om) > 1e-4 else -G * (a * cos(th) - B * sin(th)) * dt
            th += om * dt; arm = max(0, arm - 90 * dt) if t - t0 > .25 else arm
            log(t, (Y.BAR_X, s), bar, th, s, arm if arm > 0 else defl(s), 4, (("*", "telescope hook"), ("*", "arm hook"), ("*", "arm")) + ((i, "intake"),), down)
            t += dt
            if s <= lo + .15 and done is None: done = t
            if t - t0 > 20: t += 99; break
            if done and (degrees(amp) < calm and abs(degrees(om)) < 25 or t - done > 12): break
    return t, degrees(worst), min(n[0] for n in near.values())


if __name__ == "__main__":
    print("seconds from the start of the drive, largest swing, closest a bar comes, bumper to alliance wall, hardest landing")
    for n, o in (("intake 24 degrees out, giving way", {}), ("stowed", {"out": 0, "wait": 37, "give": 6})):
        x = climb(.3, 40, **o); print(f"  {n:38} {x[0]:5.1f} s {x[1]:4.0f} deg {x[2]:5.2f} in {wall:5.2f} in {max([q[2] for q in hits], default=0):4} lb")
    climb(.3, 40)
    for k, v in sorted(near.items(), key=lambda kv: kv[1][0]): print("  ", k, v)
    for dx in (-1.5, -.5, .5, 1.5):
        q = Y.next_bar(Y.REST, (Y.CG[0] + dx, Y.CG[1])); print(f"  CG {dx:+} in: tilt {degrees(Y.tilt(Y.REST, (Y.CG[0] + dx, Y.CG[1]))):.1f}, next bar moves {q[0]-Y.REACH[0]:+.2f} in against the telescope line; arm margin {degrees(Y.tilt(Y.REST,(Y.CG[0]+dx,Y.CG[1])))-Y.ARM_BACK:.1f} back, {Y.ARM_FWD+degrees(Y.tilt(Y.CATCH,(Y.CG[0]+dx,Y.CG[1]))):.1f} front")
    reach = .99 + Y.PIPE / 2; ang = degrees(reach / hypot(Y.RUN, Y.RISE)); side = Y.WEIGHT * hypot(Y.REST[0] - Y.CG[0], Y.REST[1] - Y.CG[1]) * sin(radians(ang)) / hypot(Y.RUN, Y.RISE)
    sl = (1.0 + .99) / (4.1 - .83); up = side * (sl + .3) / (1 - .3 * sl)
    print(f"hook passes the bar: {reach:.2f} in aside, {ang:.1f} deg, {side:.1f} lb sideways, {up:.1f} lb up in total")
    here = Path(__file__).parent; r1 = lambda p: [round(x, 2) for x in p]
    data = {"fps": FPS, "bars": BARS, "wall": WALL, "frames": frames, "parts": {"low": Y.HOOK_LOW, "x": Y.TUBE_X, "bar": Y.BAR_X, "pivot": Y.PIVOT, "len": round(Y.ARM, 3), "fwd": round(Y.ARM_FWD, 2),
            "hook": [r1(p) for p in Y.HOOK], "shapes": {n: [r1(p) for p in outline(n).simplify(.03).exterior.coords] for n in ("tower", "stop", "battery", "splate", "ramp", "front", "hood", "feed", "fly", "floor0", "floor1", "i_side", "i_arm2", "i_bar", "i_roll", "i_roll2")},
            "pin": Y.IN_PIVOT, "stow": Y.STOW, "ball": r1((Y.FEED[0] + 6.25, Y.FEED[1] + 1.2))}}
    (here / "climb.html").write_text((here / "climb.template.html").read_text().replace("/*DATA*/", json.dumps(data, separators=(",", ":"))))
