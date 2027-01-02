"""Writes the stress tests of the parts that take the climb. Run: python stress.py FOLDER"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import layout as Y
P = lambda x, q: [f"{x} in", f"{q[0]:.4f} in", f"{q[1]:.4f} in"]
F = lambda y, z: [0, f"{y:.1f} lbf", f"{z:.1f} lbf"]
S = Y.stow; IN = Y.IN_PIVOT; PV = Y.PIVOT; sd = math.radians(-Y.STOW)
def write(n, **o): json.dump({"format": "5.0", "inputs": [], "down": [0, 0, -1], **o}, open(f"{sys.argv[1]}/{n}.test.txt", "w"), indent=1)
turn = lambda y, z: (IN[0] + y * math.cos(sd) - z * math.sin(sd), IN[1] + y * math.sin(sd) + z * math.cos(sd))
tc = math.atan2(1, .25); cb = Y.CRASH
bar = [S((cb[0] + k * math.cos(tc), cb[1] + k * math.sin(tc))) for k in (-.5, .5)]
c = S(cb); L = math.dist(c, IN); u = ((IN[0] - c[0]) / L, (IN[1] - c[1]) / L); w = (-u[1], u[0])
# The simulated landing, hardest case of the friction, stiffness and winch sweep: 172 lb in all, of which up to 75 lb toward the pivot.
# Three quarters of it goes on one side, since the robot may land crooked. SIDE turns the intake about its pivot, and the motor holds 1400 lb in
END, SIDE = 56, 116   # the intake's plates are tested as a pair in landing_check.py
rail = [{"name": f"Rail screw {k + 1}", "faces": [P(12.375, (x, z))]} for k, (x, z) in enumerate((x, z) for z in (2.25, 3.25) for x in (-6, -4, -2))]
write("tower_landing", title="Tower, intake lands", target=1.5, body="frame_parts.arm_tower", clamps=rail, forces=[{"name": "Intake pivot", "faces": [P(12.375, (IN[0], IN[1] - .927))], "force": F(END * u[0] + SIDE * w[0], END * u[1] + SIDE * w[1])}])
stop = [Y.arm_pt(Y.OFF - 1.25, Y.STOP_V + d, Y.ARM_BACK) for d in (-.5, .5)]; a = math.radians(Y.ARM_BACK)
# Each stop's tube is held at both ends, and the arm pushes near its middle, so the tower takes half. Twice the 141 lb of hanging still, for the swing
write("tower_hanging", title="Tower, robot hangs", target=2, body="frame_parts.arm_tower", clamps=rail, forces=[{"name": "Arm axle", "faces": [P(12.375, (PV[0], PV[1] + .563))], "force": F(0, 145)}, {"name": "Back stop", "faces": [P(12.375, (q[0], q[1] + .1005)) for q in stop], "force": F(-141 * math.cos(a), -141 * math.sin(a))}])
write("hook_hanging", title="Hook holds robot", target=2, body="telescope_hooks.telescope_hook_outer", clamps=[{"name": f"Tube screw {k + 1}", "faces": [P(9.5625, (Y.BAR_X + Y.OFF, Y.HOOK_LOW + z))]} for k, z in enumerate((-.5, .5, 1.5))],
      forces=[{"name": "Bar", "faces": [P(9.5625, (Y.BAR_X + .038, Y.HOOK_LOW + .869)), P(9.5625, (Y.BAR_X - .225, Y.HOOK_LOW + .84)), P(9.5625, (Y.BAR_X + .297, Y.HOOK_LOW + .817))], "force": F(0, 130)}])
