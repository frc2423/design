"""Writes wires.json for the robot-wiring tool: which cable goes where. Inches in, millimetres out. X is minus robot Y, Y is the front."""
import json, sys
mm = lambda *p: [round(v * 25.4, 2) for v in p]
PX, PY, T = .6, -9.0, 1.75
RZ = [47.1, 32.1, 17.1, 2.1, -12.9, -30.9, -45.9, -60.9, -75.9, -90.9]      # the hub's terminals along its length, from REV's own file
LZ = [46, 30.8, 15.8, .8, -14.2, -32.2, -47.2, -62.2, -77.2, -92.3]
hub = lambda side, k: {"at": [round(PX * 25.4 - (LZ if side == "front" else RZ)[k - 1], 2), round(PY * 25.4 + (56.4 if side == "front" else -56.4), 2), T * 25.4 + 9], "out": [0, 1 if side == "front" else -1, 0], "x": [-1 if side == "front" else 1, 0, 0]}
P = lambda x, y, z, *out: {"at": mm(x, y, z), "out": list(out)}
lanes, cables = {}, []
def lane(n, along, c, z, a, b, **o): lanes[n] = {"from": mm(a, c, z) if along == "x" else mm(c, a, z), "to": mm(b, c, z) if along == "x" else mm(c, b, z), **o}; return n
def cable(n, a, ls, b, awg=12, amp=40, kind="power"): cables.append({"name": n, "kind": kind, "awg": awg, **({"breaker": amp} if amp else {}), "from": a, "lanes": ls, "to": b})
TOP = 3.75
lane("rear", "x", -12.25, T, -9, 9)
lane("rear2", "x", -11.9, T, -9, 9)
lane("battery_plus", "y", -4.55, 4.7, -10, 9)
lane("battery_minus", "y", -4.2, 4.7, -10, 9)
lane("mid", "x", -5.6, T, -12, 12)
lane("front_l", "x", 5.3, T, -12, 0)
lane("front_r", "x", 5.3, T, 0, 12)
lane("west", "y", -5.9, TOP, -12, 3)
lane("inner", "y", -4.9, TOP, -12, 6)
lane("gap", "y", -4.05, TOP, 4.5, 11.5)               # between the breaker and the battery
def over(k): x = hub("front", k)["at"][0] / 25.4; return lane(f"over_{k}", "y", x, TOP, -6, 6)
# Motors: the plug is taken at the motor's rear edge
cable("Rear left drive", hub("front", 1), ["mid"], P(-11.3, -6.3, 2.4, 0, 1, 0))
cable("Front left steer", hub("front", 2), [over(2), "front_l"], P(-8.45, 8.4, 2.4, 1, 0, 0))
cable("Front left drive", hub("front", 3), [over(3), "front_l"], P(-11.3, 6.3, 2.4, 0, -1, 0))
cable("Winch left", hub("front", 5), [over(5)], P(-3.3, 5.94, 6.5, 0, 0, -1))
cable("Systemcore", hub("front", 4), [over(4)], {"at": [10.2, -3.45, 70.5], "out": [0, 0, 1]}, 18, 20)
cable("Flywheel right", hub("front", 6), [over(6), "front_r"], P(4.67, 11.12, 16.35, 0, 0, -1))
cable("Winch right", hub("front", 7), [over(7)], P(3.3, 5.94, 6.5, 0, 0, -1))
cable("Front right drive", hub("front", 8), [over(8), "front_r"], P(11.3, 6.3, 2.4, 0, -1, 0))
cable("Front right steer", hub("front", 9), [over(9), "front_r"], P(8.45, 8.4, 2.4, -1, 0, 0))
cable("Rear right drive", hub("front", 10), ["mid"], P(11.3, -6.3, 2.4, 0, 1, 0))
cable("Rear left steer", hub("rear", 2), ["rear"], P(-8.45, -8.4, 2.4, 1, 0, 0))
cable("Feed", hub("rear", 3), ["rear", "west"], P(-7.3, .12, 10.9, 0, 0, -1))
cable("Flywheel left", hub("rear", 4), ["inner", "front_l", "gap"], P(-4.67, 11.12, 16.35, 0, 0, -1))
cable("Radio", hub("rear", 1), ["rear2", "west"], {"at": [-136, -45.5, 53], "out": [-1, 0, 0]}, 18, 20)
cable("Intake pivot", hub("rear", 7), ["rear"], P(1.1, -12.1, 5.5, 0, -1, 0))
cable("Rear right steer", hub("rear", 10), ["rear"], P(8.45, -8.4, 2.4, -1, 0, 0))
# CAN: two daisy chains. Each hop goes from one motor to the next
SC = lambda k: {"at": [round(2.37 * 25.4 + (-4.9, 8.8)[k], 2), -3.25, 70.5], "out": [0, 0, 1]}
def near(name, dx=0, dy=0, dz=0):
    q = next(c for c in cables if c["name"] == name)["to"]; return {"at": [round(v + d * 25.4, 2) for v, d in zip(q["at"], (dx, dy, dz))], "out": q["out"]}
def can(n, a, ls, b): cable("CAN " + n, a, ls, b, 22, 0, "can")
lane("can_over_l", "y", 2.16, TOP, -6, 6)
lane("can_over_r", "y", 2.75, TOP, -6, 6)
S, D = .55, .6
can("1 Front left steer", SC(0), ["can_over_l", "front_l"], near("Front left steer", dy=S))
can("1 Front left drive", near("Front left steer", dy=-S), [], near("Front left drive", dx=D))
can("1 Rear left drive", near("Front left drive", dx=-D), ["side_l"], near("Rear left drive", dx=-D))
can("1 Rear left steer", near("Rear left drive", dx=D), [], near("Rear left steer", dy=S))
can("1 Intake pivot", near("Rear left steer", dy=-S), ["rear"], near("Intake pivot", dx=-.5))
can("1 Rear right steer", near("Intake pivot", dx=.62), ["rear"], near("Rear right steer", dy=-S))
can("1 Rear right drive", near("Rear right steer", dy=S), [], near("Rear right drive", dx=-D))
can("1 Front right drive", near("Rear right drive", dx=D), ["side_r"], near("Front right drive", dx=D))
can("1 Front right steer", near("Front right drive", dx=-D), [], near("Front right steer", dy=-S))
can("2 Winch right", SC(1), ["can_over_r", "front_r"], near("Winch right", dx=-.6, dy=.5))
lane("side_l", "y", -11.3, TOP, -6, 6); lane("side_r", "y", 11.3, TOP, -6, 6)
can("2 Flywheel right", near("Winch right", dx=.6), ["front_r"], near("Flywheel right", dy=-.5))
can("2 Flywheel left", near("Flywheel right", dy=.5), [], near("Flywheel left", dy=.5))
lane("front_all", "x", 8.0, T, -12, 12)
can("2 Winch left", near("Flywheel left", dy=-.5), ["gap"], near("Winch left", dx=.6, dy=.5))
can("2 Feed", near("Winch left", dx=-.6), ["front_l", "feed"], near("Feed", dy=-.5))
lane("feed", "y", -7.0, TOP, 0, 6)
# Battery leads, 6 AWG: battery plus to the breaker to the hub, battery minus straight to the hub
mmr = lambda *p: [round(v, 2) for v in p]
cable("Battery plus", P(-2.4, 11.9, 8.45, 0, 0, 1), [], {"at": mmr(-123.2, 251, 63.3), "out": [0, 1, 0]}, 6, 0, "plus")
cable("Breaker to hub", {"at": mmr(-151.2, 191.5, 63.3), "out": [0, -1, 0]}, ["battery_plus"], {"at": mmr(-99, -246.4, 61.5), "out": [-1, 0, 0]}, 6, 0, "plus")
cable("Battery minus", P(-2.4, 10.8, 8.45, 0, 0, 1), ["battery_minus"], {"at": mmr(-99, -261.4, 61.5), "out": [-1, 0, 0]}, 6, 0, "minus")
if __name__ == "__main__": json.dump({"lanes": lanes, "cables": cables}, open(sys.argv[1], "w"), indent=1)
