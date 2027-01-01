"""Motor, belt and tipping estimates for the R3 sketch. Weights are guesses until the 3D model is weighed."""
import math
from sketch import *  # also rewrites the sketch
# X44 and X60 stall torque N m and free speed rpm: WCP datasheet values
X44, X60 = (4.05, 7530), (7.09, 6000)
LB, IN = 4.448, 0.0254
head, cone, carriage, stage, mast = 9.0, 1.44, 8.0, 3.5, 14.0        # lb, guesses
free = X44[1] * 16 / 40 * math.pi * ROLL_D / 12 / 60
print(f"roller surface speed, free: {free:.1f} ft/s")
m = (head * 8 + cone * 15) * LB * IN
print(f"wrist: {m:.1f} N m level, {100*m/(X60[0]*60*.8):.0f}% of stall at 60:1")
pull = (2 * (head + cone + carriage) + stage) * s * 1.3 * LB
tq = pull * 1.757 / 2 * IN
print(f"lift: {pull:.0f} N on the chain, {100*tq/(X60[0]*12*.85):.0f}% of stall at 12:1, carriage {2*.8*X60[1]/12*math.pi*1.757/60:.0f} in/s")
parts = [(62, 0, 5), (13.35, -10, 5.1), (16, 0, 4), (8, -2, 3), (mast, -1, 15), (3.3, 8.5, 10.0)]   # last one: cube pivot motor and plates. Chassis, battery, bumpers, electronics, mast: lb, x, z
CUBER = sum(P[k]["lb"] * (2 if P[k].get("mir") else 1) for k in ("cube_up", "bash", "cube_arm", "scoop", "cube_back", "cube_motor")) + .5                                                                       # moving weight, guess, .5 for belt and screws
def tip(stroke, wrist, cuber=REST):
    P2 = (PIVOT[0] + stroke * c, PIVOT[1] + stroke * s)
    a = place(stroke, wrist, -7, 1); b = place(stroke, wrist, 0, -4)
    L2 = parts + [(carriage, P2[0] - 7, P2[1] - 6), (stage, stroke / 2 * c, 20 + stroke / 2 * s), (head, *a), (cone, *b), (CUBER, *back(cturn((CL[0] + 2, CL[1] + 5), cuber)))]
    w = sum(i[0] for i in L2); x = sum(i[0] * i[1] for i in L2) / w; z = sum(i[0] * i[2] for i in L2) / w
    edge = L / 2 - 2.6                       # wheel contact
    return w, x, z, (edge - x) / z
for n, a in (("carry", (0, 90)), ("cone mid", (MID, 0)), ("cone high", (HIGH, 0))):
    w, x, z, g = tip(*a); print(f"{n}: {w:.0f} lb with battery and bumpers, balance point {x:.1f} in forward, {z:.1f} up, tips at {g:.2f} g of braking")
w, x, z, g = tip(0, 90, 0); print(f"cube intake down: balance point {x:.1f} in forward, {z:.1f} up, tips at {(L/2-2.6-x)/z:.2f} g")
q = cturn((CL[0] + 2, CL[1] + 5), 0); m = CUBER * (q[0] - CP[0]) * LB * IN
print(f"cube intake pivot: {m:.1f} N m level, {100*m/(X60[0]*60*.8):.0f}% of stall at 60:1, free swing {.8*X60[1]/60*6:.0f} deg/s")
print(f"ground intake: {CUBER:.1f} lb moving, roller surface {X44[1]*16/30*math.pi*CROLL/12/60:.0f} ft/s free")
