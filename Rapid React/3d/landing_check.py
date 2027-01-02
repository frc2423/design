"""Writes a model and stress test of the climb landing into FOLDER/even and FOLDER/crooked. Run: python landing_check.py PROJECT FOLDER

The two intake plates are joined by the crash bar, which is what keeps one plate from swaying, so they are tested as one body: both plates, both
printed ribs and the bar. The bar is a solid polycarbonate block about as stiff as the real 2x1 aluminum tube. The ribs count as glued on."""
import json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import layout as Y
src, out = sys.argv[1:3]; IN = Y.IN_PIVOT; sd = math.radians(-Y.STOW)
turn = lambda y, z: (IN[0] + y * math.cos(sd) - z * math.sin(sd), IN[1] + y * math.sin(sd) + z * math.cos(sd))
t = open(f"{src}/intake_side.part.txt").read(); t = t[:t.rindex("}")]
rib = open(f"{src}/plate_rib.part.txt").read(); rib = rib[rib.index("  sketch foot_plan"):rib.index("  // Drawn in place")]
rib = rib.replace("screws_plan", "rib_cut_plan").replace("  screws =", "  rib_cut =")
t += rib + "".join(f"  m_{n} = mirror({n}, across: yz)\n" for n in re.findall(r"^  (\w+) = (?:extrude|cut)\(", t + rib, re.M))
cb, tc = Y.stow(Y.CRASH), math.atan2(1, .25); e = Y.stow((Y.CRASH[0] + math.cos(tc), Y.CRASH[1] + math.sin(tc))); d = (e[0] - cb[0], e[1] - cb[1])
bar = ", ".join(f"[{cb[0] + i * d[0] - j * d[1]:.4f} inch, {cb[1] + i * d[1] + j * d[0]:.4f} inch]" for i, j in ((-1, -1.1), (1, -1.1), (1, 1.1), (-1, 1.1)))
t += f"  sketch bar_plan on yz(-13.07 inch) {{ bar = polygon([{bar}]) }}\n  cross = extrude(bar_plan, 26.14 inch)\n}}\n"
# 172 lb in all at most in the climb simulation, with up to 75 lb of it toward the pivot, 12.8 in from the pivot
for name, a in (("even", .5), ("crooked", .75)):
    os.makedirs(f"{out}/{name}", exist_ok=True); open(f"{out}/{name}/main.part.txt", "w").write(t)
    clamps = [{"name": f"Collar screw {k + 1}", "faces": [[f"{x} in", f"{q[0]:.4f} in", f"{q[1] + .1005:.4f} in"] for x in (13.195, -13.195)]} for k, q in enumerate(turn(y, z) for z in (-1, 1) for y in (-.5, 0, .5))]
    forces = [{"name": n, "spot": [f"{x} in", "-12.853 in", "20.05 in"], "force": [0, f"{155 * s:.1f} lbf", f"{-75 * s:.1f} lbf"]} for n, x, s in (("Old bar right", 13.195, a), ("Old bar left", -13.195, 1 - a))]
    json.dump({"title": f"Landing, {name}", "format": "5.0", "target": 1.5, "down": [0, 0, -1], "inputs": [], "clamps": clamps, "forces": forces}, open(f"{out}/{name}/land.test.txt", "w"), indent=1)
