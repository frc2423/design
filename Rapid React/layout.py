"""Rapid React climber layout. Every shared dimension, inches and degrees, robot frame:
X forward (toward the alliance wall), Z up from the carpet, frame center at zero.
Run: python layout.py <robot-sketch skill folder>   writes rapid-react.json"""
import json, subprocess, sys
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
from pathlib import Path

# Field, 2022 manual section 5. Rung tops 60.25, 75.625 and 91 in, 1.66 in pipe, 24 in apart.
PIPE, RUN, RISE = 1.66, 24.0, 15.375
MID = 60.25 - PIPE / 2
# Robot
L, W = 28.0, 27.0
# Weight, pounds and where: X, Z. GUESSES, telescopes down and intake stowed
MASS = {"frame, modules and bumpers": (62, 0, 3.6), "electronics and wire": (13, -2, 3.2), "battery": (13, 11.4, 5.3),
        "telescopes and winches": (19, 3.2, 15), "tipping arms and towers": (9, -2.5, 16), "intake": (14, -11.2, 14.5),
        "ball channel and feed": (7, -2, 11), "shooter": (15, 7.5, 21)}
WEIGHT = sum(m[0] for m in MASS.values())       # with bumpers and battery
CG = tuple(round(sum(m[0] * m[i] for m in MASS.values()) / WEIGHT, 2) for i in (1, 2))
# Tipping arm
PIVOT = (-4.5, 9.5)
REST = (-12.0, 34.0)        # bar after the robot has tipped back onto the stop
BIAS = 0.34                 # the robot hangs this far into the next bar, so the hook stays on it. Puts the telescope tube on the 1/2 in grid, X 3.5


def tilt(p, cg=CG):
    return atan2(cg[0] - p[0], p[1] - cg[1])


def next_bar(p, cg=CG):
    b = tilt(p, cg)
    return p[0] + RUN * cos(b) - RISE * sin(b), p[1] + RUN * sin(b) + RISE * cos(b)


REACH = next_bar(REST)                          # next bar in the robot frame
BAR_X = round(REACH[0] - BIAS, 2)               # the line the telescope pulls a bar along
ARM = hypot(REST[0] - PIVOT[0], REST[1] - PIVOT[1])
CATCH = (BAR_X, PIVOT[1] + sqrt(ARM**2 - (BAR_X - PIVOT[0])**2))  # bar when the arm catches it
ARM_FWD = degrees(atan2(BAR_X - PIVOT[0], CATCH[1] - PIVOT[1]))
STOP_V = 7.0                                    # how far up the arm the stop tubes sit. Lower than the arc of the roller motor on the intake
ARM_BACK = degrees(atan2(PIVOT[0] - REST[0], REST[1] - PIVOT[1]))
SWING = ARM_FWD + ARM_BACK
# Telescope, AndyMark am-4668
HOOK_LOW, HOOK_HIGH = 33.5, 60.6                # bar center in the telescope hook
TRAVEL = HOOK_HIGH - HOOK_LOW
OFF = 1.36                                      # bar center to tube center, 1 in tube
TUBE_X = BAR_X + OFF


# Cargo path. Ball 9.5 in, floor pickup at the back, shot out the front above the battery
BALL, SQUEEZE = 9.5, 1.0
FLOOR = 8.25                                    # channel floor, over the intake pivot tube
IN_PIVOT, STOW = (-11.6, 7.38), 78.0            # 2026 robot: 2.4 inside the frame, 7.38 up
ROLL, ROLL2, CRASH = (-25.5, 9.9), (-19.3, 15.5), (-26.7, 12.9)   # down. 2 in tube, 3 in compliant wheels, 2x1
WHEEL = 2.0                                     # 4 in stealth wheel radius, feed and flywheel
TURN = WHEEL + BALL - SQUEEZE                   # wheel center to ramp or hood
FEED = (-1.0, FLOOR + TURN)
FLY = (FEED[0] + 2 * (WHEEL + (BALL - SQUEEZE) / 2), FEED[1] + 4.7)
CARRY = 12.0                                   # intake this far down while two cargo are held, so its upper roller clears the second one
CUSHION = 24.0                                 # intake held this far down from stowed when the old bar hits it
LEAN, LEAN_S = 10.0, 36.6                       # nose down, and height of the new bar in the robot, at that moment
EXIT = 72.0                                     # exit angle above level. Hood slots: 66 to 80


def stow(p, a=STOW):
    c, s = cos(radians(a)), sin(radians(a)); x, z = p[0] - IN_PIVOT[0], p[1] - IN_PIVOT[1]
    return IN_PIVOT[0] + c * x + s * z, IN_PIVOT[1] - s * x + c * z


def band(c, r0, r1, a0, a1, n=10):              # curved sheet, angles from +X toward +Z
    f = lambda r, a: (c[0] + r * cos(radians(a)), c[1] + r * sin(radians(a)))
    A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    return [f(r0, a) for a in A] + [f(r1, a) for a in reversed(A)]


RAMP = [(-8.0, FLOOR - .2), (-8.0, FLOOR)][:0] + band(FEED, TURN, TURN + .2, -90, 0)
HOOD = band(FLY, TURN, TURN + .2, 180, 90 + EXIT) + [(FLY[0] - TURN - .2, FLY[1] - 2.4), (FLY[0] - TURN, FLY[1] - 2.4)]


def arc(r, a0, a1, n=8):                        # angles measured back from straight up
    return [(-r * sin(radians(a0 + (a1 - a0) * i / n)), r * cos(radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# One hook plate, used on the telescopes and on the tipping arms. Bar center at 0, 0.
HOOK = [(1.86, -1.0), (1.86, 3.6), (1.4, 4.1), (1.0, 4.1), (-0.99, 0.83)] + arc(0.87, 50, -90) + [(0.87, -1.0)]


def turn(p, a, about=(0, 0)):
    c, s = cos(radians(a)), sin(radians(a)); x, z = p[0] - about[0], p[1] - about[1]
    return about[0] + c * x - s * z, about[1] + s * x + c * z


def r2(p):
    return [round(p[0], 3), round(p[1], 3)]


def arm_pt(u, v, a=-ARM_FWD):                   # u forward and v up along the arm, from the pivot
    return turn((PIVOT[0] + u, PIVOT[1] + v), a, PIVOT)


def build():
    st = []
    put = lambda at, to: st.append({"op": "set", "at": at, "to": to})
    for k, v in {"l": L, "w": W, "per": 120, "start": 52, "height": 66, "reach": 16, "weight": 125, "bz": [1, 6],
                 "src": "2022 manual: R103 to R105, G106 (66 in only in the hangar zone), G107"}.items():
        put("robot/" + k, v)
    put("groups/tele", {"n": "Telescope, hook stage", "o": 1, "j": {"t": "slide", "pl": "side", "u": TUBE_X, "v": 30, "a": 90, "min": 0, "max": TRAVEL}})
    put("groups/mid", {"n": "Telescope, middle stage", "o": 2, "j": {"t": "slide", "pl": "side", "u": TUBE_X, "v": 20, "a": 90, "min": 0, "max": TRAVEL / 2, "with": "tele", "x": 0.5}})
    put("groups/arm", {"n": "Tipping arm", "o": 3, "j": {"t": "pivot", "pl": "side", "u": PIVOT[0], "v": PIVOT[1], "min": -6, "max": round(SWING, 2)}})
    P = lambda k, /, **o: put("parts/" + k, o)
    ty, ay = 9.0, 11.25                           # telescope and tipping arm, out from the middle
    P("t_out", n="2 in tube, 25 long", k="frame", s="box", g="", pl="side", u=TUBE_X, v=16, a=2, b=25, w0=ty - 1, w1=ty + 1, mir=True)
    P("t_mid", n="1.5 in tube, 25 long", k="frame", s="box", g="mid", pl="side", u=TUBE_X, v=17.2, a=1.5, b=25, w0=ty - .75, w1=ty + .75, mir=True)
    P("t_in", n="1 in tube, 29 long", k="frame", s="box", g="tele", pl="side", u=TUBE_X, v=21, a=1, b=29, w0=ty - .5, w1=ty + .5, mir=True)
    P("t_hook", n="Telescope hook", k="plate", s="poly", g="tele", pl="side", pts=[r2((BAR_X + x, HOOK_LOW + z)) for x, z in HOOK], w0=ty - .62, w1=ty + .62, mir=True)
    P("a_post", n="Tipping arm, 1x1 tube", k="frame", s="bar", g="arm", pl="side", **dict(zip(("u", "v"), r2(arm_pt(OFF, 0)))), **dict(zip(("u2", "v2"), r2(arm_pt(OFF, ARM + 3)))), t=1, w0=ay - .5, w1=ay + .5, mir=True)
    P("a_hook", n="Tipping arm hook", k="plate", s="poly", g="arm", pl="side", pts=[r2(arm_pt(x, ARM + z)) for x, z in HOOK], w0=ay - .62, w1=ay + .62, mir=True)
    P("a_hub", n="Pivot hub", k="plate", s="circle", g="arm", pl="side", u=PIVOT[0], v=PIVOT[1], d=3.4, w0=ay - .75, w1=ay + .75, mir=True)
    P("a_axle", n="Pivot axle", k="shaft", s="circle", g="", pl="side", u=PIVOT[0], v=PIVOT[1], d=.5, w0=10.1, w1=12.5, mir=True)
    stop = arm_pt(OFF - 1.25, STOP_V, ARM_BACK); s0, s1 = (arm_pt(OFF - 1.25, STOP_V + d, ARM_BACK) for d in (-1, 1))
    P("stop", n="Stop tube, 2x1, held at both ends", k="frame", s="bar", g="", pl="side", u=round(s0[0], 2), v=round(s0[1], 2), u2=round(s1[0], 2), v2=round(s1[1], 2), t=1, w0=9.35, w1=12.25, mir=True)
    P("tower", n="Arm tower plate", k="plate", s="poly", g="", pl="side", pts=[[-6.1, 3.8], [-1.5, 3.8], [-3, 10.5], [-5.2, 13], [s1[0] + .6, s1[1] + .2], [s1[0], s1[1] + .6], [s1[0] - .6, s1[1] + .2], [-8.9, 17.2]], w0=12.25, w1=12.5, mir=True)
    P("tower2", n="Arm inner plate", k="plate", s="poly", g="", pl="side", pts=[[-6.1, 3.8], [-1.5, 3.8], [-3.3, 10.7], [-5.7, 10.7]], w0=10.1, w1=10.35, mir=True)
    P("winch", n="Winch, 9:1", k="motor", s="circle", g="", pl="side", u=TUBE_X, v=4.6, d=2.5, w0=ty - 8.5, w1=ty - 1.1, mir=True)
    P("battery", n="Battery", k="elec", s="box", g="", pl="side", u=11.4, v=5.3, a=3, b=6.6, w0=-3.55, w1=3.55)
    # Intake, drawn stowed in the file's zero position
    put("groups/intake", {"n": "Intake", "o": 4, "j": {"t": "pivot", "pl": "side", "u": IN_PIVOT[0], "v": IN_PIVOT[1], "min": 0, "max": STOW}})
    c = lambda p: dict(zip(("u", "v"), r2(stow(p))))
    P("i_roll", n="Intake roller, 2 in tube", k="roller", s="circle", g="intake", pl="side", **c(ROLL), d=2, w0=-12.2, w1=12.2, trace=True)
    P("i_roll2", n="Upper roller, 3 in wheels", k="roller", s="circle", g="intake", pl="side", **c(ROLL2), d=3, w0=-7, w1=7)
    P("i_bar", n="Crash bar, 2x1", k="frame", s="bar", g="intake", pl="side", **c((CRASH[0] + .25, CRASH[1] + 1)), **dict(zip(("u2", "v2"), r2(stow((CRASH[0] - .25, CRASH[1] - 1))))), t=1, w0=-12.9, w1=12.9)
    P("i_side", n="Intake side plate", k="poly", s="plate", g="intake", pl="side", of=["i_roll", "i_bar0", "i_pivot"], m=.45, w0=12.95, w1=13.2, mir=True)
    P("i_bar0", n="Crash bar screws", k="guide", s="circle", g="intake", pl="side", **c(CRASH), d=1.6, w0=12.95, w1=13.2, mir=True)
    P("i_up", n="Stow stop, backup for the hit", k="printed", s="poly", g="", pl="side", pts=[[-8.8, 17], [-7.72, 17], [-7.72, 18.8], [-8.66, 18.8]], w0=12.25, w1=13.3, mir=True)
    P("i_pad", n="Down stop, rests on the bumper", k="printed", s="poly", g="intake", pl="side", pts=[r2(stow(p)) for p in ((-15.8, 6.05), (-14.1, 6.05), (-14.1, 6.95), (-15.8, 7.1))], w0=12.6, w1=13.5, mir=True)
    P("i_arm2", n="Upper roller plate", k="poly", s="plate", g="intake", pl="side", of=["i_roll", "i_bar1", "i_roll2b"], m=.3, w0=7.1, w1=7.35, mir=True)
    P("i_bar1", n="Crash bar screws, inner", k="guide", s="circle", g="intake", pl="side", **c(CRASH), d=1.6, w0=7.1, w1=7.35, mir=True)
    P("i_roll2b", n="Upper roller bearing", k="guide", s="circle", g="intake", pl="side", **c(ROLL2), d=1.13, w0=7.1, w1=7.35, mir=True)
    P("i_pivot", n="Intake pivot, MAXSpline", k="shaft", s="circle", g="intake", pl="side", u=IN_PIVOT[0], v=IN_PIVOT[1], d=1.38, w0=-13.2, w1=13.2)
    P("i_motor", n="Intake pivot motor and MAXPlanetary", k="motor", s="circle", g="", pl="side", u=-9.0, v=3.3, d=2.5, w0=.2, w1=6.3)
    P("i_rmotor", n="Intake roller motor", k="motor", s="circle", g="intake", pl="side", **c((-22.25, 15.88)), d=2.2, w0=7.4, w1=10)
    # Ball channel, feed wheel and shooter
    for i, x in enumerate((-9.5, -4.9)):
        P(f"floor{i}", n="Floor roller, 2 in flex wheels", k="roller", s="circle", g="", pl="side", u=x, v=FLOOR - .75, d=2, w0=-9, w1=9)
    P("feed", n="Feed wheels, 4 in", k="roller", s="circle", g="", pl="side", u=FEED[0], v=FEED[1], d=4, w0=-4, w1=4)
    P("fly", n="Flywheel, 4 in", k="roller", s="circle", g="", pl="side", u=FLY[0], v=round(FLY[1], 2), d=4, w0=-4, w1=4)
    P("ramp", n="Ball ramp", k="printed", s="poly", g="", pl="side", pts=[r2(p) for p in RAMP], w0=-5.25, w1=5.25)
    P("front", n="Front wall", k="poly", s="box", g="", pl="side", u=FEED[0] + TURN + .1, v=FEED[1] + 1.1, a=.2, b=2.2, w0=-5.25, w1=5.25)
    P("hood", n="Hood", k="poly", s="poly", g="", pl="side", pts=[r2(p) for p in HOOD], w0=-5.25, w1=5.25)
    P("splate", n="Shooter side plate", k="plate", s="poly", g="", pl="side", pts=[[-2.4, FEED[1] + .8], [-2.4, FEED[1] - 2], [-1.5, FLOOR - .4], [2, 3.8], [10, 3.8], [13.3, 9.5], [13.3, FLY[1] + 1], [11.5, FLY[1] + 1.6], [2.5, FLY[1] + 4.6], [.3, FLY[1] + 4.6], [.3, FEED[1] + 1.2]], w0=5.25, w1=5.5, mir=True)
    P("smotor", n="Flywheel motors, one a side", k="motor", s="circle", g="", pl="side", u=11.12, v=17.69, d=2.36, w0=2.3, w1=5.25, mir=True)
    P("fmotor", n="Feed and floor motor", k="motor", s="circle", g="", pl="side", u=6.2, v=11.5, d=2.36, w0=-9.1, w1=-5.6)
    ball = lambda i, n, p, where: P(i, n=n, k="piece", s="circle", g="", pl="side", u=round(p[0], 2), v=round(p[1], 2), d=BALL, ball=True, w0=-BALL / 2, w1=BALL / 2, **{"in": where})
    STAGED, HELD = (FEED[0] + 6.25, FEED[1] + 1.2), (FEED[0] - .3, FLOOR + 4.3)
    out = lambda a, more=0: (FLY[0] + (TURN - BALL / 2 + .5) * cos(radians(a)) - more * sin(radians(a)), FLY[1] + (TURN - BALL / 2 + .5) * sin(radians(a)) + more * cos(radians(a)))
    for i, n, one, two in (("touch", "Touch the cargo", (-28.1, 4.75), None), ("over", "Over the bumper", (-20.6, 9.9), None), ("floor", "On the floor rollers", HELD, None),
                           ("down", "Pick up the second cargo", STAGED, (-28.1, 4.75)), ("ready", "Two held", STAGED, HELD), ("start", "", STAGED, None),
                           ("spin", "", STAGED, HELD), ("shoot", "", (out(90 + EXIT)[0] + 10 * cos(radians(EXIT)), out(90 + EXIT)[1] + 10 * sin(radians(EXIT))), HELD), ("second", "", None, STAGED)):
        if one: ball("c1_" + i, "First cargo", one, [i])
        if two: ball("c2_" + i, "Second cargo", two, [i])
    P("way_out", n="Way of the cargo", k="guide", s="flow", pl="side", g="", w0=-1, w1=1, pts=[HELD, (1.5, 13.2), (5.25, 15.5), r2(out(180)), r2(out(90 + EXIT))], d=BALL, rd=1, speed=40, count=2, every=.9, **{"in": ["shoot"]})
    from shot import EXIT_Z, flight
    P("way_shot", n="Shot from 82 in, 26.5 ft/s", k="guide", s="flow", pl="side", g="", w0=-1, w1=1, pts=[r2((x + 5.7, z)) for x, z in flight(26.5, EXIT, 82 + 17.75 - 5.7)], d=BALL, rd=1, speed=120, count=1, every=1, **{"in": ["hub"]})
    P("hub", n="Upper hub, 104 up, 48 wide", k="guide", s="poly", g="", pl="side", pts=[[75.75, 104], [123.75, 104], [110, 84], [89.5, 84]], w0=-24, w1=24, **{"in": ["hub"]})
    P("way_in", n="Way of the cargo", k="guide", s="flow", pl="side", g="", w0=-1, w1=1, pts=[[-34, 4.75], [-22.5, 4.75], [-20.6, 9.5], [-17, 11.2], [-11.6, 12.9], [-1, 12.9], [5.25, 13.2], [5.25, 20]], d=BALL, rd=3.5, speed=40, count=2, every=.9, **{"in": ["over", "floor", "down"]})
    bar = lambda i, n, p, where: P(i, n=n, k="field", s="circle", g="", pl="side", u=round(p[0], 2), v=round(p[1], 2), d=PIPE, w0=-42, w1=42, **{"in": where})
    bar("b_reach", "Mid bar", (BAR_X, MID), ["reach"])
    bar("b_catch", "Bar", CATCH, ["up", "again"])
    bar("b_rest", "Bar", REST, ["tip", "hook"])
    bar("b_next", "Next bar", REACH, ["tip", "hook"])
    th = radians(-LEAN); bar("b_lean", "New bar", (BAR_X, LEAN_S), ["lean"])
    bar("b_lean2", "Old bar, stops the swing", (BAR_X - RUN * cos(th) - RISE * sin(th), LEAN_S + RUN * sin(th) - RISE * cos(th)), ["lean"])
    bar("b_hang", "Next bar", (BAR_X, REACH[1]), ["swing"])
    a = tilt((BAR_X, REACH[1]))                 # hanging still from the top of the telescope
    bar("b_old", "Bar it left", (BAR_X - RUN * cos(a) + RISE * sin(a), REACH[1] - RUN * sin(a) - RISE * cos(a)), ["swing"])
    a = tilt(CATCH)
    bar("b_old2", "Bar it left", (CATCH[0] - RUN * cos(a) + RISE * sin(a), CATCH[1] - RUN * sin(a) - RISE * cos(a)), ["again"])
    t = lambda h: round(h - HOOK_LOW, 2)
    pos = [("start", "Start", 0, 0, "Everything is inside the frame. It fits under the low bar."),
           ("touch", "1. Touch the cargo", 0, 0, "The intake is down, resting on the bumper. The 2 in roller meets the cargo first."),
           ("over", "2. Over the bumper", 0, 0, "The lower roller lifts the cargo over the bumper, and the 3 in upper roller pushes it inside."),
           ("floor", "3. On the floor rollers", 0, 0, "The cargo passes between the orange arms. The floor rollers carry it to the feed wheel."),
           ("down", "4. Pick up the second cargo", 0, 0, "The feed wheel lifts the first cargo up under the flywheel and stops. The second one follows it in."),
           ("ready", "5. Two held, intake up", 0, 0, "One cargo waits under the flywheel and one on the floor rollers."),
           ("spin", "1. Spin up", 0, 0, "The flywheel gets to speed before the feed wheel turns, so the cargo is not touching it yet."),
           ("shoot", "2. First shot", 0, 0, "The feed wheel pushes the first cargo into the flywheel. It rolls along the hood and leaves over the battery side, 72 degrees above level."),
           ("second", "3. Second cargo follows", 0, 0, "The floor rollers and feed wheel bring the second cargo up under the flywheel, and it follows the same way."),
           ("hub", "4. Into the upper hub", 0, 0, "From 82 in, bumper to hub center, it takes about 26.5 ft/s. With the hood at 72 degrees the closest shot is 54 in."),
           ("reach", "Reach the mid bar", TRAVEL, 0, "Springs push the telescopes up. Drive forward past the bar, then back until the tubes touch it."),
           ("up", "Pull up", 0, 0, "The winches pull the robot up. The bar pushes the tipping arms forward, and they drop back over it."),
           ("tip", "Tip back", 8, SWING, "The winches pay out. The robot's own weight rolls the arms onto the stop and points the telescopes at the next bar."),
           ("hook", "Hook the next bar", TRAVEL, SWING, "The springs push the hooks up past the next bar. The slope on the hook moves the robot aside, and it settles back under the bar."),
           ("swing", "Swing across", t(REACH[1]), 0, "The winches pull. The old bar drops out of the tipping arms, and the robot swings under the new one."),
           ("lean", "Stop on the old bar", t(LEAN_S), 0, "The intake is held 24 degrees out. The robot swings back, and the bar it just left pushes the side plates around their pivot. The pivot motor gives way at a set torque, so it soaks up the swing."),
           ("again", "Pull up again", 0, 0, "Same as on the mid bar. Repeat once more for the traversal bar, and finish hanging on the tipping arms.")]
    for i, (k, n, v, w, say) in enumerate(pos):
        put("positions/" + k, {"n": n, "o": i + 1, "v": {"tele": round(v, 2), "arm": round(w, 2), "intake": STOW if k in ("touch", "over", "floor", "down") else CUSHION if k == "lean" else CARRY if k in ("ready", "spin", "shoot", "second") else 0}, "say": say, **({"start": True} if k == "start" else {"set": "Intake" if k in ("touch", "over", "floor", "down", "ready") else "Shooter" if k in ("spin", "shoot", "second", "hub") else "Climb"})})
    put("dims/travel", {"n": "Telescope hook above carpet", "a": ["#floor"], "b": ["t_hook", "t"], "ax": "v", "view": "side", "off": 8})
    put("dims/pivot_up", {"n": "Pivot off the carpet", "a": ["#floor"], "b": ["@arm"], "ax": "v", "view": "side", "off": 16, "in": ["start"]})
    for i in ("breaker", "radio", "pdh", "core"):
        st.append({"op": "delete", "at": "parts/" + i})
    P("pdh", n="PDH", k="elec", s="box", g="", pl="top", u=-3.2, v=0, a=9, b=4.7, w0=1.9, w1=3.6)
    P("core", n="Systemcore", k="elec", s="box", g="", pl="top", u=7.2, v=0, a=4, b=6, w0=1.9, w1=3.3)
    P("breaker", n="Main breaker", k="elec", s="box", g="", pl="top", u=-.5, v=-4.6, a=3, b=2, w0=1.9, w1=3.9, fine=True)
    P("radio", n="Radio", k="elec", s="box", g="", pl="top", u=-.5, v=4.6, a=4, b=2, w0=1.9, w1=3.1, fine=True)
    put("ok", ["t_mid|t_out", "t_in|t_out", "t_in|t_mid", "t_hook|t_in", "a_hook|a_post", "a_axle|a_hub", "a_hub|a_post", "a_axle|a_post", "a_axle|tower", "a_axle|tower2", "stop|tower", "i_pivot|i_side", "i_roll|i_side", "i_bar|i_side", "i_arm2|i_roll", "i_arm2|i_bar", "i_arm2|i_roll2", "i_arm2|i_rmotor", "front|ramp"])
    return st


if __name__ == "__main__":
    here = Path(__file__).resolve().parent; tool = str(Path(sys.argv[1]) / "tools/sketch.cjs")
    out = here / "rapid-react.json"; out.unlink(missing_ok=True)
    print(f"tilt on the stop {degrees(tilt(REST)):.1f}, next bar {REACH[0]:.2f}, {REACH[1]:.2f}, bar line {BAR_X}, catch {CATCH[1]:.2f}, arm {ARM:.2f}, swing {SWING:.1f} ({ARM_FWD:.1f} forward, {ARM_BACK:.1f} back)")
    subprocess.run(["node", tool, "new", str(out), "--name", "Rapid React robot", "--length", str(L), "--width", str(W)], check=True)
    steps = here / ".steps.json"; steps.write_text(json.dumps(build()))
    subprocess.run(["node", tool, "edit", str(out), str(steps)], check=True); steps.unlink()
    subprocess.run(["node", tool, "check", str(out)])
