"""Writes the stress tests of the parts that take the climb. Run: python stress.py FOLDER"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import layout as Y
P = lambda x, q: [f"{x} in", f"{q[0]:.4f} in", f"{q[1]:.4f} in"]
F = lambda y, z: [0, f"{y:.1f} lbf", f"{z:.1f} lbf"]
S = Y.stow; IN = Y.IN_PIVOT; PV = Y.PIVOT; sd = math.radians(-Y.STOW)
def write(n, **o): json.dump({"format": "5.0", "inputs": [], "down": [0, 0, -1], **o}, open(f"{sys.argv[1]}/{n}.test.txt", "w"), indent=1)
turn = lambda y, z: (IN[0] + y * math.cos(sd) - z * math.sin(sd), IN[1] + y * math.sin(sd) + z * math.cos(sd))
t = math.atan2(1, .25); cb = Y.CRASH
bar = [S((cb[0] + k * math.cos(t), cb[1] + k * math.sin(t))) for k in (-.5, .5)]
c = S(cb); L = math.dist(c, IN); u = ((IN[0] - c[0]) / L, (IN[1] - c[1]) / L)
HIT = 275   # lbf on one side: three quarters of the 365 lb landing, since the robot may land crooked
write("intake_landing", title="Intake lands on bar", target=1.5, body="intake_arm.intake_side", clamps=[{"name": f"Collar screw {k + 1}", "faces": [P(13.2575, turn(y, z))]} for k, (y, z) in enumerate((y, z) for z in (-1, 1) for y in (-.5, 0, .5))],
      forces=[{"name": "Old bar", "faces": [P(13.2575, q) for q in bar], "force": F(HIT * u[0] - 31 * u[1], HIT * u[1] + 31 * u[0])}])
rail = [{"name": f"Rail screw {k + 1}", "faces": [P(12.375, (x, z))]} for k, (x, z) in enumerate((x, z) for z in (2.25, 3.25) for x in (-6, -4, -2))]
write("tower_landing", title="Tower, intake lands", target=1.5, body="frame_parts.arm_tower", clamps=rail, forces=[{"name": "Intake pivot", "faces": [P(12.375, (IN[0], IN[1] - .927))], "force": F(HIT * u[0], HIT * u[1])}])
stop = Y.arm_pt(Y.OFF - 1.0, 9, Y.ARM_BACK); a = math.radians(Y.ARM_BACK)
write("tower_hanging", title="Tower, robot hangs", target=2, body="frame_parts.arm_tower", clamps=rail, forces=[{"name": "Arm axle", "faces": [P(12.375, (PV[0], PV[1] + .563))], "force": F(0, 145)}, {"name": "Back stop", "faces": [P(12.375, (stop[0], stop[1] + .133))], "force": F(-110 * math.cos(a), -110 * math.sin(a))}])
write("hook_hanging", title="Hook holds robot", target=2, body="telescope_hooks.telescope_hook_outer", clamps=[{"name": f"Tube screw {k + 1}", "faces": [P(9.5625, (Y.BAR_X + Y.OFF, Y.HOOK_LOW + z))]} for k, z in enumerate((-.5, .5, 1.5))],
      forces=[{"name": "Bar", "faces": [P(9.5625, (Y.BAR_X + .038, Y.HOOK_LOW + .869)), P(9.5625, (Y.BAR_X - .225, Y.HOOK_LOW + .84)), P(9.5625, (Y.BAR_X + .297, Y.HOOK_LOW + .817))], "force": F(0, 130)}])
