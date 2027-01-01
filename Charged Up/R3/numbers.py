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
parts = [(62, 0, 5), (13.35, -10, 5.1), (16, 0, 4), (8, -2, 3), (mast, -1, 15)]   # chassis, battery, bumpers, electronics, mast: lb, x, z
def tip(stroke, wrist):
    P2 = (PIVOT[0] + stroke * c, PIVOT[1] + stroke * s)
    a = place(stroke, wrist, -7, 1); b = place(stroke, wrist, 0, -4)
    L2 = parts + [(carriage, P2[0] - 7, P2[1] - 6), (stage, stroke / 2 * c, 20 + stroke / 2 * s), (head, *a), (cone, *b)]
    w = sum(i[0] for i in L2); x = sum(i[0] * i[1] for i in L2) / w; z = sum(i[0] * i[2] for i in L2) / w
    edge = L / 2 - 2.6
    return w, x, z, (edge - x) / z
for n, a in (("carry", (0, 90)), ("cone mid", (MID, 0)), ("cone high", (HIGH, 0))):
    w, x, z, g = tip(*a); print(f"{n}: {w:.0f} lb with battery and bumpers, balance point {x:.1f} in forward, {z:.1f} up, tips at {g:.2f} g of braking")

import floor as Fl
def arm_numbers():
    print("Floor pickup version")
    sh = Fl.SHOULDER
    def masses(a, e, wrist):
        pt = lambda d: (sh[0] + d * Fl.cos(a), sh[1] + d * Fl.sin(a))
        w = pt(Fl.IN + e); h1 = Fl.at_wrist(wrist, -7, 1); h2 = Fl.at_wrist(wrist, 0, -4)
        return [(7.5, *pt(13)), (9.5, *pt(Fl.IN + e - 22)), (head, w[0] + h1[0], w[1] + h1[1]), (cone, w[0] + h2[0], w[1] + h2[1])]
    for k in ("carry", "floor_cone", "mid", "high"):
        v = Fl.pos[k]["v"]; x0, z0, wr = Fl.real[k]; ms = masses(v["arm"], v["slide"], wr)
        tq = sum(i[0] * (i[1] - sh[0]) for i in ms) * LB * IN
        al = parts[:-1] + [(18, -4, 22)] + ms; w = sum(i[0] for i in al); x = sum(i[0] * i[1] for i in al) / w; z = sum(i[0] * i[2] for i in al) / w
        print(f"{k}: shoulder {tq:.0f} N m, {100*tq/(2*X60[0]*150*.75):.0f}% of stall with two X60 at 150:1; {w:.0f} lb, balance {x:.1f} forward, {z:.1f} up, tips at {(L/2-2.6-x)/z:.2f} g")
    print(f"shoulder speed {.8*X60[1]/150*6:.0f} deg/s")
arm_numbers()
