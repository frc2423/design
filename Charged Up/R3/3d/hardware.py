"""Screws, nut strip, plugs, cameras and wires for build_3d.py, which runs this file inside itself.

Every screw is placed by the face its head sits on and the way it points. Real lengths come from the team's owned parts library.
Parts that have no CAD file yet are drawn to size and named STAND-IN.
"""
X1, Y1, Z1 = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ALv, Nv = (0, c, s), (0, -s, c)
neg = lambda v: tuple(-q for q in v)
add = lambda a, *bs: tuple(sum(q) for q in zip(a, *bs))
mul = lambda v, k: tuple(q * k for q in v)
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
unit = lambda v: mul(v, 1 / math.sqrt(dot(v, v)))
V = lambda v: "[" + ", ".join(f"{q + 0:.6f}".rstrip("0").rstrip(".") if abs(q) > 1e-9 else "0" for q in v) + "]"
perp = lambda v: unit(cross(v, X1)) if abs(v[0]) < .9 else Y1
onrail = lambda x, a, p: (x, *lift(a, p))
YZ = "[0, 0, 1]"

# ---- Fasteners
def bought(name, title, mass, body, col="#9aa5af"):
    write(name + ".part", f"""partdown 3
part "{title}" {{
  bought
  color "{col}"
  material "1018 steel"
{body}
}}""")
for nm, L, src, ax in (("button_375", "3/8", "button_375", "z"), ("button_500", "1/2", "button_500", "y"), ("socket_500", "1/2", "socket_500", "z"), ("socket_750", "3/4", "socket_750", "z"), ("socket_1000", "1", "socket_1000", "y"), ("socket_1500", "1-1/2", "socket_1500", "z"), ("socket_2500", "2-1/2", "screw_10_32", "z")):
    o = {"z": "z: [0, 0, -1], x: [1, 0, 0]", "y": "z: [0, -1, 0], x: [1, 0, 0]"}[ax]
    bought(nm, f"{'Button' if nm[0] == 'b' else 'Socket'} head screw, #10-32 x {L} in", "", f"  // From the team's owned parts library. The seat is under the head, and Z points to the tip\n  body = import(\"{src}.step\")\n  frame seat = place(origin: [0, 0, {'-0.101 inch' if nm == 'button_375' else '0'}], {o})")
def standin(name, title, head, L, shank=.19):
    bought(name, "STAND-IN - " + title, "", f"  // rough: drawn to the standard's sizes, with no drive or thread\n  sketch shank_plan on xy {{ rod = circle(d: {i(shank)}) }}\n  shank = extrude(shank_plan, {i(L)})\n{head}  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])")
disc = lambda d, a, b_: f"  sketch head_plan on xy({i(a)}) {{ round = circle(d: {i(d)}) }}\n  head = extrude(head_plan, {i(b_ - a)})\n"
cone = lambda d, d2, t: f"  sketch head_plan on yz {{ half = polygon([[0, 0], [{i(d / 2)}, 0], [{i(d2 / 2)}, {i(t)}], [0, {i(t)}]]) }}\n  head = revolve(head_plan, axis: y)\n"
standin("button_1500", "button head screw, #10-32 x 1-1/2 in", disc(.361, -.101, 0), 1.5)
bought("shoulder_875", "STAND-IN - shoulder bolt, 1/4 x 7/8 in, #10-32 thread (WCP-0474)", "", f"  // rough: drawn to the standard's sizes, with no drive or thread\n  sketch shank_plan on xy {{ rod = circle(d: 0.248 inch) }}\n  shank = extrude(shank_plan, 0.875 inch)\n  sketch tip_plan on xy(0.875 inch) {{ tip = circle(d: 0.19 inch) }}\n  tip = extrude(tip_plan, 0.25 inch)\n{disc(.375, -.188, 0)}  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])")
standin("button_1125", "button head screw, #10-32 x 1-1/8 in", disc(.361, -.101, 0), 1.125)
standin("flat_1500", "flat head screw, #10-32 x 1-1/2 in", cone(.37, .19, .1), 1.5)
standin("button_2250", "button head screw, #10-32 x 2-1/4 in", disc(.361, -.101, 0), 2.25)
standin("flat_750", "flat head screw, #10-32 x 3/4 in", cone(.37, .19, .1), .75)
standin("flat_1750", "flat head screw, #10-32 x 1-3/4 in", cone(.37, .19, .1), 1.75)
standin("flat_500", "flat head screw, #10-32 x 1/2 in", cone(.37, .19, .1), .5)
standin("socket_440", "socket head screw, #4-40 x 5/8 in", disc(.183, -.112, 0), .625, .112)
standin("socket_832", "socket head screw, #8-32 x 1-1/4 in", disc(.27, -.164, 0), 1.25, .164)
def ring(name, title, od, hole, t, hexed=False, col="#9aa5af"):
    bought(name, title, "", f"  // rough: drawn to the listed outside size\n  sketch ring_plan on xy {{ ring = {'ngon(6, across: ' + i(od) + ')' if hexed else 'circle(d: ' + i(od) + ')'} - circle(d: {i(hole)}) }}\n  body = extrude(ring_plan, {i(t)})\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])", col)
ring("nylock", "STAND-IN - nylock nut, #10-32 (McMaster 90631A411)", .375, .18, .235, True)
ring("nylock_440", "STAND-IN - nylock nut, #4-40", .25, .105, .143, True)
ring("nylock_832", "STAND-IN - nylock nut, #8-32", .344, .156, .23, True)
ring("washer", "STAND-IN - washer, #10", .438, .203, .04)
ring("pulley_bearing", "STAND-IN - ball bearing, 1/4 x 1/2 x 3/16 in, in the rope pulley", .498, .252, .1875, False, "#b9bec4")
ring("pulley_washer", "STAND-IN - washer, 1/4 x 3/8 x 1/32 in", .375, .252, .03)
ring("rope_knot", "STAND-IN - stopper knot in the rope", .42, .23, .25, False, "#d8d2b8")
part("pulley_tube", "Spacer between the pulley's bearings, Onyx", SOLID, "  sketch plan on xy { ring = circle(d: 0.375 inch) - circle(d: 0.26 inch) }\n  ring = extrude(plan, 0.188 inch)\n")
part("rope_shim", "Slotted shim behind the rope's knot, 1/8 in aluminum", ALU, f"  // Slide in more of these to tighten the rope\n  sketch plan on xy {{ u = rect(0.5 inch, 0.7 inch) - slot(from: [0, 0], to: [0, 1 inch], width: 0.19 inch) }}\n  shim = extrude(plan, 0.125 inch)\n")
ring("insert", "STAND-IN - heat-set insert, #10-32", .25, .18, .375, False, "#b08d3c")
bought("end_screw", "Shaft end screw, #10-32 x 1/2 in (REV-21-2805)", "", "  // From the team's owned parts library. Its screw is .095 in off the file's origin\n  body = import(\"end_screw.step\")\n  frame seat = place(origin: [0.095 inch, 0, 0], z: [0, 0, -1], x: [1, 0, 0])", "#3a3d42")
write("tube_plug_1x1.part", """partdown 3
part "Tube plug, 1 x 1 x 1/16 in (WCP-2066)" {
  // rough: the outside and the tapped end hole only, from the maker's listed tube size
  bought
  material "6061-T6"
  color "#26282c"
  sketch plug_plan on xy { block = rect(0.865 inch, 0.865 inch) - circle(d: 0.159 inch) }
  plug = extrude(plug_plan, 0.75 inch)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
write("tube_block.part", """partdown 3
part "Block inside a tube, so that screws can't crush it" {
  // X runs along the tube and Y goes the way the screws go. Printed in Onyx, with clear holes
  material "PA6-CF nylon" (density: 1200 kg/m3)
  color "#24272c"
  made by print(walls: 4, infill: 50)
  param length = 1.4 inch in 0.5..3 inch "Along the tube"
  param thick = 0.865 inch in 0.7..0.9 inch "Between the walls"
  param tall = 1.84 inch in 0.4..1.9 inch "Across"
  param hole_d = 0.201 inch in 0.15..0.21 inch "Screw holes"
  param across: count = 0 in 0..1 "Holes in a row: 0 is along the tube, 1 is across it"
  param pitch = 0.5 inch in 0.25..1 inch "Between holes"
  param count: count = 3 in 1..3 "Holes"
  sketch block_plan on xz { block = rect(length, tall, corner: 0.03 inch) - repeat(circle(d: hole_d), at: row(from: [-pitch * (count - 1) / 2 * (1 - across), -pitch * (count - 1) / 2 * across], to: [pitch * (count - 1) / 2 * (1 - across) + 0.0001 mm, pitch * (count - 1) / 2 * across + 0.0001 mm], count: count)) }
  block = extrude(block_plan, thick, both: true)
  frame middle = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""".replace("row(from: [-pitch * (count - 1) / 2 * (1 - across), -pitch * (count - 1) / 2 * across], to: [pitch * (count - 1) / 2 * (1 - across) + 0.0001 mm, pitch * (count - 1) / 2 * across + 0.0001 mm], count: count)", "[[[0, 0]], [[-pitch / 2, 0], [pitch / 2, 0]], [[-pitch, 0], [0, 0], [pitch, 0]], [[0, 0]], [[0, -pitch / 2], [0, pitch / 2]], [[0, -pitch], [0, 0], [0, pitch]]][across * 3 + count - 1]"))
COUNT = {}
def screw(A, kind, at, d):
    """A screw whose head sits at a point and whose tip points along d."""
    k = COUNT[(A.name, kind)] = COUNT.get((A.name, kind), 0) + 1
    A.put(f"{kind}_{k}", kind + ".part", at, z=V(d), x=V(perp(d)))
def screws(A, kind, pts, d):
    for q in pts: screw(A, kind, q, d)
def strip(A, k, mid, along, face, L):
    """Nut strip. Its holes along `face` sit at its middle and every 1/2 in, and the holes across halfway between."""
    A.put(k, "nut_strip.part", mid, z=V(cross(along, face)), x=V(along), frame="middle", length=i(L))
def block_in(A, k, mid, along, face, **par): A.put(k, "tube_block.part", mid, z=V(cross(along, face)), x=V(along), frame="middle", **par)
SIDES = (("right", 1), ("left", -1))

# Rail and tie of the middle stage, with the holes that miss the grid
for side_, sg_ in SIDES: drilled(f"stage_rail_{side_}", "Middle stage rail, box tube with #10 hole grid", "xy", [(a - STAGE_END / 2, -sg_ * (XS - 11.6)) for a in LOW_SCREWS + (5.35, 6.6, 8.0, 8.5)] + [(a - STAGE_END / 2, -sg_ * (XH - 11.6)) for a in HIGH_SCREWS + (28.5,)])
drilled("stage_tie", "Middle stage tie, box tube with #10 hole grid", "xz", [(sg_ * XS, d_) for sg_ in (1, -1) for d_ in (-.65, .35)])
write("carriage_rail_left.part", TUBE.replace("Box tube with #10 hole grid, 1/16 in wall", "Carriage rail, left, box tube with #10 hole grid").replace("  frame middle", """  // Openings in the inner wall for the claw's wires: in beside the tie, and out at the wrist's axis. Line both with grommets
  sketch wire_plan on xz(0.6 inch) { 
    entry = slot(from: [%s, 0.1 inch], to: [%s, 0.45 inch], width: 0.5 inch)
    exit = circle(d: 0.8 inch, center: [%s, 0.37 inch])
  }
  wire_holes = cut(wire_plan, depth: 0.3 inch)
  frame middle""" % (i(12 - 16.25), i(12 - 16.25), i(29.2 - 16.25))))
write("wrist_shaft.part", open(os.path.join(OUT, "maxspline.part.txt")).read().rstrip()[:-1].replace("MAXSpline shaft (REV-21-2520)", "Wrist shaft, MAXSpline (REV-21-2520) with a wire opening") + """  // The claw's wires come in at the left end and out here, between the plates. File the edge smooth and line it
  sketch wire_plan on xy(1 inch) { opening = slot(from: [-4.65 inch, 0], to: [-4.05 inch, 0], width: 0.6 inch) }
  wire_opening = cut(wire_plan, depth: 1 inch)
}""")
# ---- Mast
def hw_mast(A):
    for side, sg in SIDES:
        sx = (sg, 0, 0); xin = (-sg, 0, 0); xo = sg * 13.85; xs = sg * 13.2875                # strip against the outer wall of a 1/16 in tube
        for nm, y0, top, bot in (("front", 3.5, 18.25, 4.25), ("rear", -3.5, 12.25, 4.25)):
            screws(A, "socket_750", [(xo, y0 + y, z) for y, z in POST_ROWS(top)], xin)
            screws(A, "flat_750", [(xo, y0 + y, bot) for y in (-.5, 0, .5)] + [(xo, y0 + y, z) for y in (-.5, .5) for z in (5.25, 6.25)], xin)
            screws(A, "flat_750", [(xo, y0 + y, z) for y in (-2.5, 0, 2.5) for z in (2.25, 3.25)], xin)
            for w, y in (("a", -.5), ("b", .5)):
                strip(A, f"strip_post_top_{nm}_{w}_{side}", (xs, y0 + y, top - 1.5), Z1, sx, 1.75)
                strip(A, f"strip_post_low_{nm}_{w}_{side}", (xs, y0 + y, 5.75), Z1, sx, 1.75)
            for w, z in (("a", 2.25), ("b", 3.25)): strip(A, f"strip_frame_{nm}_{w}_{side}", (sg * 13.225, y0, z), Y1, sx, 5.75)
        for nm, am in (("rear", 11.75), ("front", 21.75)):
            screws(A, "socket_750", [onrail(xo, am + d_, q_) for d_ in (-2.5, 0, 2.5) for q_ in (-.5, .5)], xin)
            for w, q_ in (("a", -.5), ("b", .5)): strip(A, f"strip_rail_{nm}_{w}_{side}", onrail(xs, am, q_), ALv, sx, 5.75)
        # Ties: through the post into the plug at the tie's end
        screws(A, "flat_1750", [(xo, 3.5, z) for z in (5.25, 5.75, 6.25)], xin)
        screws(A, "socket_1500", [(sg * 13.6, -3.5, z) for z in (8.75, 9.25, 9.75)], xin)
        for nm, y0, z in (("front", 3.5, 5.75), ("rear", -3.5, 9.25)):
            block_in(A, f"block_{nm}_tie_{side}", (sg * 13.1, y0, z), Z1, X1, tall=i(.48))
            screws(A, "button_500", [(sg * 12.0, y0 + .5, z + d_) for d_ in (-.5, .5)], neg(Y1))
        # Top chain axle and the bearing block under it share a tapped tube plug inside the rail
        A.put(f"block_top_{side}", "tube_plug.part", onrail(sg * 13.1, BLOCK_TOP - .125, 0), z=V(Nv), x=V(X1))
        screws(A, "socket_750", [onrail(xo, BLOCK_TOP, q_) for q_ in (-.5, 0, .5)] + [onrail(xo, a, 0) for a in (26.75, 27.75)], xin)
        screws(A, "socket_500", [onrail(sg * (12.6 - .188), BLOCK_TOP, q_) for q_ in (-.5, 0, .5)], sx)
        strip(A, f"strip_axle_{side}", onrail(xs, 27.25, 0), ALv, sx, 1.75)
        for a in (28.0, 30.0):
            screw(A, "socket_500", onrail(xo, a, -1.35), xin); A.put(f"insert_axle_{n(a)}_{side}", "insert.part", onrail(sg * 13.6, a, -1.35), z=V(xin), x=V(Y1))
        strip(A, f"strip_rope_{side}", onrail(sg * 13.1, 26.75, .6875), ALv, Nv, 3.5)
        screws(A, "button_2250", [onrail(sg * 13.1, a, ROPE_TOP) for a in ARM_SCREWS], neg(Nv))
        for k_, a, d_ in (("low", 26.95, -1), ("high", 28.05, 1)): A.put(f"rope_knot_{k_}_{side}", "rope_knot.part", onrail(sg * STRAND[1], a, ROPE_P), z=V(mul(ALv, d_)), x=V(X1))
        # Ground intake pivot plates. The head side is the outside on the right, and the inside on both
        screws(A, "socket_750", [(sg * 5.5, y, z) for y, z in PIVOT_SCREWS], sx)
        screws(A, "socket_1500", [(sg * 6.0, 3.0, z) for z in (5.25, 6.25)], Y1)
        block_in(A, f"block_brace_{side}", (sg * 6.0, 3.5, 5.75), X1, Y1, across="1", count="2", pitch=i(1), length=i(.75))
        screws(A, "button_1500", [(sg * 6.0, 13.0, z) for z in (2.25, 3.25)], neg(Y1))
        block_in(A, f"block_foot_{side}", (sg * 6.0, 12.5, 2.75), X1, Y1, across="1", count="2", pitch=i(1), length=i(.75), thick=i(.74), tall=i(1.72))
        screw(A, "end_screw", (sg * 13.91, *shaft), xin); screw(A, "end_screw", (sg * 13.9, *idle), xin)
    screws(A, "socket_500", [(5.75, m2[0] + math.cos(t), m2[1] + math.sin(t)) for t in [math.pi / 4 + k * math.pi / 2 for k in range(4)]], neg(X1))
    screws(A, "socket_750", [(4.5, -4.25, z) for z in (9.0, 9.5, 10.0)], X1)
    screws(A, "socket_1500", [(5.0, -3.0, z) for z in (8.75, 9.75)], neg(Y1))
    block_in(A, "block_lift_plate", (5.0, -3.5, 9.25), X1, Y1, across="1", count="2", pitch=i(1), length=i(.75))
    screws(A, "socket_500", [(4.5, motor[0] + math.cos(t), motor[1] + math.sin(t)) for t in [math.pi / 4 + k * math.pi / 2 for k in range(4)]], X1)
    # Camera mounts
    for side, sg in SIDES:
        A.put(f"camera_mount_{side}", "camera_mount_post.part", (0, 0, 0), **({} if sg > 0 else {"x": "[-1, 0, 0]", "mirror": "yz"}))
        strip(A, f"strip_camera_{side}", (sg * 13.1, 4.1875, 11.25), Z1, Y1, 3.75)
        screws(A, "socket_750", [(sg * 13.1, 4.75, z) for z in (10.25, 12.75)], neg(Y1))
        camera(A, side, CAMS[side])
    A.own("camera_mount_tie")
    strip(A, "strip_camera_rear", (-2.0, -3.6875, 9.25), X1, Y1, 3.75)
    screws(A, "socket_750", [(x, -4.25, 9.25) for x in (-3.0, -.5)], Y1)
    camera(A, "rear", CAMS["rear"])
    tray(A)

# ---- Middle stage
def hw_stage(A):
    for side, sg in SIDES:
        sx = (sg, 0, 0); xin = (-sg, 0, 0)
        screws(A, "socket_750", [onrail(sg * (12.1 + .188), BLOCK_LOW, q_) for q_ in (-.5, 0, .5)], xin)
        strip(A, f"strip_block_{side}", onrail(sg * 11.7875, BLOCK_LOW, 0), Nv, sx, 1.75)
        for a in (29.25, 29.75): screw(A, "button_375", onrail(sg * 11.6, a, -1), Nv)
        strip(A, f"strip_rope_low_a_{side}", onrail(sg * XS, 4.35, .6875), ALv, Nv, 2.5); strip(A, f"strip_rope_low_b_{side}", onrail(sg * XS, 6.6, .6875), ALv, Nv, 1.5)
        screws(A, "socket_2500", [onrail(sg * XS, a, 2.8) for a in LOW_SCREWS[:2]], neg(Nv))
        screw(A, "socket_1000", onrail(sg * XS, LOW_SCREWS[2], 1.5), neg(Nv))
        block_in(A, f"block_tie_{side}", onrail(sg * XS, TA - .15, 2.3), X1, Nv, tall=i(1.5), across="1", count="2", pitch=i(1), length=i(.6))
        strip(A, f"strip_rope_high_{side}", onrail(sg * XH, 27.5, .6875), ALv, Nv, 2.75)
        screws(A, "socket_1000", [onrail(sg * XH, a, 1.5) for a in HIGH_SCREWS], neg(Nv))
        strip(A, f"strip_chain_{side}", onrail(sg * XS, 8.0, -.6875), ALv, Nv, 1.25)
        screws(A, "socket_1000", [onrail(sg * XS, a, -1.5) for a in (8.0, 8.5)], Nv)
        for e, a, stack, pair, flats in (("low", ROPE_A, LOW_STACK, LOW_PAIR, LOW_FLATS), ("high", ROPE_B, HIGH_STACK, HIGH_PAIR, HIGH_FLATS)):
            A.put(f"pulley_bolt_{e}_{side}", "shoulder_875.part", onrail(sg * ROPE_X, a, PLATE_P[3]), z=V(neg(Nv)), x=V(X1))
            for w, p_ in (("a", PLATE_P[1] + .0305), ("b", PLATE_P[2] - .0305 - .1875)): A.put(f"pulley_bearing_{w}_{e}_{side}", "pulley_bearing.part", onrail(sg * ROPE_X, a, p_), z=V(Nv), x=V(X1))
            for w, p_ in (("a", PLATE_P[1]), ("b", PLATE_P[2] - .03)): A.put(f"pulley_washer_{w}_{e}_{side}", "pulley_washer.part", onrail(sg * ROPE_X, a, p_), z=V(Nv), x=V(X1))
            A.put(f"pulley_tube_{e}_{side}", "pulley_tube.part", onrail(sg * ROPE_X, a, PLATE_P[1] + .2185), z=V(Nv), x=V(X1))
            screw(A, "button_1125", onrail(sg * pair[0], pair[1], PLATE_P[3]), neg(Nv))
            screw(A, "socket_2500", onrail(sg * stack[0], stack[1], PLATE_P[3]), neg(Nv)); screws(A, "flat_1500", [onrail(sg * x, a_, PLATE_P[1]) for x, a_ in flats], neg(Nv))

# ---- Carriage
def hw_carriage(A):
    for side, sg in SIDES:
        sx = (sg, 0, 0); xin = (-sg, 0, 0)
        for a in (1.75, 2.25):
            for d_ in (1, -1): screw(A, "button_375", onrail(sg * CX, a, d_), mul(Nv, -d_))
        strip(A, f"strip_rope_{side}", onrail(sg * CX, 6.75, .6875), ALv, Nv, 3.5)
        screws(A, "button_2250", [onrail(sg * CX, a, ROPE_TOP) for a in LUG_SCREWS[2:]], neg(Nv)); screws(A, "socket_1000", [onrail(sg * CX, a, 1.5) for a in LUG_SCREWS[:2]], neg(Nv))
        A.put(f"rope_shim_{side}", "rope_shim.part", onrail(sg * STRAND[0], LUG[1], ROPE_P), z=V(ALv), x=V(X1))
        A.put(f"rope_knot_return_{side}", "rope_knot.part", onrail(sg * STRAND[0], LUG[1] + .125, ROPE_P), z=V(ALv), x=V(X1))
        A.put(f"rope_knot_lift_{side}", "rope_knot.part", onrail(sg * STRAND[0], LUG[2], ROPE_P), z=V(neg(ALv)), x=V(X1))
        screws(A, "button_1500", [onrail(sg * 10.85, TIE + d_, 0) for d_ in (-.5, 0, .5)], xin)
        block_in(A, f"block_tie_{side}", onrail(sg * CX, TIE, 0), ALv, X1)
        screws(A, "button_500", [onrail(sg * 9.25, TIE + d_, -.5) for d_ in (-.5, .5)], Nv)
        screws(A, "socket_750", [onrail(sg * 9.6, 20.75 + 2 * k, 0) for k in range(4)], sx)
        for w, a in (("a", 21.75), ("b", 25.75)): strip(A, f"strip_bracket_{w}_{side}", onrail(sg * (9.85 + .3125), a, 0), ALv, sx, 2.75)
    screws(A, "socket_750", [onrail(GX + .25, TIE + d_, .75) for d_ in (-.75, -.25, .25, .75)], neg(X1))
    screws(A, "socket_1500", [onrail(GX - .25, TIE + d_, -.5) for d_ in (-.5, .5)], Nv)
    block_in(A, "block_gearbox_plate", onrail(GX - .25, TIE, 0), X1, Nv, across="1", count="2", pitch=i(1), length=i(.75))
    screws(A, "socket_500", [(GX + .25, m3[0] + math.cos(t), m3[1] + math.sin(t)) for t in [math.pi / 4 + math.radians(SLOPE) + k * math.pi / 2 for k in range(4)]], neg(X1))
    # The arm that carries the moving end of the energy chain
    A.own("chain_arm"); A.put("chain_arm_strip", "nut_strip.part", onrail(-7.25, TIE, .75), z=RIGHT, x=AL, frame="middle", length=i(2.25))
    screws(A, "socket_750", [onrail(-7.75, TIE + d_, .75) for d_ in (-.75, -.25, .25, .75)], X1)
    screws(A, "socket_1500", [onrail(-7.25, TIE + d_, -.5) for d_ in (-.5, .5)], Nv)
    block_in(A, "block_chain_arm", onrail(-7.25, TIE, 0), X1, Nv, across="1", count="2", pitch=i(1), length=i(.75))
    A.put("chain_stub", "tube.part", onrail(-8.7, EC_M0 - .5, EC_TOP + .69), z=N, frame="middle", tall="1 inch", length=i(1.9), end_gap=i(.9))
    A.put("chain_stub_plug", "tube_plug_1x1.part", onrail(-7.75, EC_M0 - .5, EC_TOP + .69), z="[-1, 0, 0]", x=AL); screw(A, "socket_750", onrail(-7.5, EC_M0 - .5, EC_TOP + .69), neg(X1))

# ---- Claw
def hw_claw(A):
    for side, sg in SIDES:
        sx = (sg, 0, 0); xin = (-sg, 0, 0)
        for q, _, _ in hub:
            screw(A, "socket_1000", (sg * 6.125, *q), xin); k = COUNT[(A.name, "socket_1000")]; A.put(f"nylock_{k}", "nylock.part", (sg * 5.5, *q), z=V(xin), x=V(Y1))
        for k, q in ties.items():
            A.put(f"tie_plug_{k}_{side}", "tube_plug_1x1.part", (sg * 6.0, *q), z=V(xin), x=V(Y1)); screw(A, "socket_500", (sg * 6.125, *q), xin)
        y0 = h(-4.6, 0)[0]
        screws(A, "button_500", [(sg * 6.125, y0 + d_, h(0, 5.3375)[1]) for d_ in (-.5, .5)], xin)
        screws(A, "button_500", [(sg * 5.75, y0 + d_, h(0, 5.7125)[1]) for d_ in (-.25, .25)], neg(Z1))
        screw(A, "socket_1500", (sg * 2.25, *h(2.22, 5.22)), neg(Y1)); A.put(f"insert_socket_{side}", "insert.part", (sg * 2.25, *h(1.2, 5.22)), z=V(neg(Y1)), x=V(X1))
    screws(A, "socket_500", [(6.125, *x44[k][0]) for k in (0, 2, 4)], neg(X1))
    for k, q in enumerate(STANDOFFS):
        A.put(f"standoff_{k}", "standoff.part", (6.125, *h(*q)), z=V(X1), x=V(Y1), length=i(1.475))
        screw(A, "button_500", (6.0, *h(*q)), X1); screw(A, "button_500", (7.725, *h(*q)), neg(X1))
    for k, q in rolls.items():
        lo, hi = {"front": (-7.5, 7.85), "middle": (-6.4, 7.85), "cube": (-7.5, 6.4)}[k]
        screw(A, "end_screw", (lo, *q), X1); screw(A, "end_screw", (hi, *q), neg(X1))

# ---- Ground intake
def hw_intake(A):
    for side, sg in SIDES:
        sx = (sg, 0, 0); xin = (-sg, 0, 0)
        for q, _, _ in hub2:
            screw(A, "socket_1500", (sg * 8.0, *q), xin); k = COUNT[(A.name, "socket_1500")]; A.put(f"nylock_{k}", "nylock.part", (sg * 7.0, *q), z=V(xin), x=V(Y1))
        for k, (q, _, _) in enumerate(ARMH):
            screw(A, "button_1000", (sg * 8.0, *q), xin); A.put(f"nylock_arm_{k}_{side}", "nylock.part", (sg * 7.5, *q), z=V(xin), x=V(Y1))
        A.put(f"tie_plug_{side}", "tube_plug_1x1.part", (sg * 7.5, *gt), z=V(xin), x=f"[0, {math.cos(R8(CTILT)):.6f}, {math.sin(R8(CTILT)):.6f}]"); screw(A, "button_1000", (sg * 8.0, *gt), xin)
        u_ = (0, -math.sin(R8(12)), math.cos(R8(12)))
        A.put(f"bar_plug_{side}", "tube_plug.part", (sg * 7.025, *bb), z=V(u_), x=V(cross((sg, 0, 0), u_)))
        screws(A, "button_500", [(sg * 7.75, *q) for q, _, _ in bar], xin)
        screws(A, "button_500", [(sg * 7.75, SC[0] - d_ * tz, SC[1] + d_ * tx) for d_ in (-.5, .5)], xin)
        screws(A, "button_500", [(sg * 7.25, SQ[0] + .125 * tx - d_ * tz, SQ[1] + .125 * tz + d_ * tx) for d_ in (-.75, .75)], (0, -tx, -tz))
    screws(A, "button_500", [(7.79, *x44b[k][0]) for k in (0, 2, 4)], neg(X1))
    for k in (0, 2, 4): A.put(f"motor_washer_{k}", "washer.part", (7.75, *x44b[k][0]), z=V(X1), x=V(Y1))   # why: the motor's holes are 0.24 in deep
    screw(A, "end_screw", (-7.85, *CU), X1); screw(A, "end_screw", (8.45, *CU), neg(X1))

# ---- Electronics, onto the belly pan
PAN_LOW = 1.67
CORE_TOP = .906                                                                        # the Systemcore's own holes run through corner posts this tall, measured from its file
PAN_HOLES = [(x, -3.45 + y, .201) for x in (-4.25, 4.25) for y in (-2, 2)] + [(-2.5 + d_ * 1.115, -7.05 + d_ * .525, .201) for d_ in (-1, 1)] + [(x, -10 + y, .201) for x in (-2.5, 2.5) for y in (-1, 1)] + [(4 + d_ * .569, 1.9 + d_ * .569, .125) for d_ in (-1, 1)] + [(x, 2.6 + y, .177) for x in (-2.52, 2.52) for y in (-1.26, 1.26)]
def hw_electronics(A):
    for k, (x, y, d_) in enumerate(PAN_HOLES):
        if k < 4: screw(A, "socket_750", (x, y, 2.0), neg(Z1)); A.put(f"nylock_{k}", "nylock.part", (x, y, PAN_LOW), z=V(neg(Z1)), x=V(X1))
        elif k < 6: screw(A, "button_750", (x, y, PAN_LOW), Z1); A.put(f"nylock_{k}", "nylock.part", (x, y, 2.15), x=V(X1))      # from below, with a nylock on top
        elif k < 10: screw(A, "flat_500", (x, y, 1.95), neg(Z1)); A.put(f"nylock_{k}", "nylock.part", (x, y, PAN_LOW), z=V(neg(Z1)), x=V(X1))   # flush in the tray's floor, under the battery
        elif k < 12: screw(A, "socket_440", (x, y, 1.75 + .365), neg(Z1)); A.put(f"nylock_{k}", "nylock_440.part", (x, y, PAN_LOW), z=V(neg(Z1)), x=V(X1))
        else: screw(A, "socket_832", (x, y, 1.75 + CORE_TOP), neg(Z1)); A.put(f"nylock_{k}", "nylock_832.part", (x, y, PAN_LOW), z=V(neg(Z1)), x=V(X1))
standin("button_750", "button head screw, #10-32 x 3/4 in", disc(.361, -.101, 0), .75)
standin("button_1000", "button head screw, #10-32 x 1 in", disc(.361, -.101, 0), 1.0)
p_ = os.path.join(OUT, "belly_pan.part.txt"); t_ = open(p_).read(); mark = "  // Screw holes for this robot's electronics\n"
if mark in t_: t_ = t_[:t_.index(mark)] + t_[t_.index("  // The top of the pan, which"):]
kinds_ = {}
for x, y, d_ in PAN_HOLES: kinds_.setdefault(d_, []).append((-x, -y))                 # the drivetrain's own front is -Y
t_ = t_.replace("  // The top of the pan, which", mark + "".join(f"  sketch robot_holes_{k} on xy(1 inch) {{ dots = repeat(circle(d: {i(d_)}), at: [{', '.join(pt(q) for q in qs)}]) }}\n  robot_cut_{k} = cut(robot_holes_{k})\n" for k, (d_, qs) in enumerate(kinds_.items())) + "  // The top of the pan, which")
open(p_, "w").write(t_)
write("standoff.part", """partdown 3
part "Standoff, 3/8 in hex, tapped #10-32" {
  bought
  material "6061-T6"
  color "#1d1f22"
  param length = 1.475 inch in 0.25..4 inch "Length"
  sketch hex_plan on xy { hex = ngon(6, across: 0.375 inch) - circle(d: 0.159 inch) }
  hex = extrude(hex_plan, length)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
STANDOFFS = [(0, 2.05), (2.75, 2.0), (-2.75, 2.0)]                                     # in the claw's own axes: forward and above its rollers

# ---- Cameras
for k_, nm_, col_ in ((2, "lens and board", "#17181a"), (3, "front", "#24272c"), (4, "back", "#24272c")):
    bought(f"thriftiest_cam_{k_}", f"Thriftiest Cam, {nm_} (TTB-0370)", "", f"  // The maker's own file, split by body so that it loads. Its two tiny inner screws are left out\n  body = import(\"thriftiest_cam_{k_}.step\")\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])", col_)
write("camera.asm", """partdown 3
assembly "ThriftyBot Thriftiest Cam (TTB-0370)" {
  // The lens looks along Z, and four #10 holes sit 1.75 x 1 in apart
  use back = part("thriftiest_cam_4.part")
  joint back_seat = fixed(world, back.seat, same_way: true)
  use front = part("thriftiest_cam_3.part")
  joint front_seat = fixed(world, front.seat, same_way: true)
  use lens = part("thriftiest_cam_2.part")
  joint lens_seat = fixed(world, lens.seat, same_way: true)
  frame base = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}""")
def cam(at, yaw, pitch):
    """A camera's back at a point, turned right by yaw and up by pitch, in degrees. Yaw 0 looks forward."""
    a, b_ = math.radians(yaw), math.radians(pitch)
    d = (math.sin(a) * math.cos(b_), math.cos(a) * math.cos(b_), math.sin(b_)); x = unit(cross(d, Z1)); return at, d, x
CAMS = {"right": cam((12.15, 5.75, 11.5), 20, 12), "rear": cam((-1.75, -5.0, 10.3), 180, 8)}
at_, d_, x_ = CAMS["right"]; CAMS["left"] = cam((-at_[0], at_[1], at_[2]), -20, 12)
def camera(A, side, pose):
    at, d, x = pose; y = cross(d, x)
    A.put(f"camera_{side}", "camera.asm", at, z=V(d), x=V(x), frame="base")
    for sx_ in (-.875, .875):
        for sy in (-.5, .5):
            q = add(at, mul(x, sx_), mul(y, sy)); screw(A, "socket_750", add(q, mul(d, .39)), neg(d))
            A.put(f"camera_insert_{side}_{n(sx_)}_{n(sy)}".replace("-", "m").replace(".", "_"), "insert.part", q, z=V(neg(d)), x=V(x))
def mount(name, title, pose, foot, neck, screw_pts, why):
    """A printed bracket: a foot on a tube, a tilted plate for the camera, and a solid neck between them."""
    at, d, x = pose
    fr = lambda q, z_, x__: f"place(origin: {pt(q)}, z: {V(z_)}, x: {V(x__)})"
    fo, fz, fx, fw, fh = foot
    no, nw, nh = neck
    b = f"""  // {why}
  frame foot_at = {fr(fo, fz, fx)}
  sketch foot_plan on foot_at {{ outline = rect({i(fw)}, {i(fh)}, corner: 0.1 inch) }}
  foot = extrude(foot_plan, 0.25 inch)
  // A solid neck, cut off square to the way the camera looks
  frame neck_at = {fr(no, fz, fx)}
  sketch neck_plan on neck_at {{ outline = rect({i(nw)}, {i(nh)}, corner: 0.1 inch) }}
  neck = extrude(neck_plan, 2.5 inch)
  frame face_at = {fr(at, neg(d), x)}
  sketch plate_plan on face_at {{ outline = rect(2.2 inch, 1.7 inch, corner: 0.15 inch) }}
  plate = extrude(plate_plan, 0.5 inch)
  sketch face_plan on face_at {{ outline = rect(8 inch, 8 inch) }}
  face = cut(face_plan, depth: 4 inch)
  // Heat-set inserts for the camera's four screws
  frame insert_at = {fr(at, d, x)}
  inserts = hole(insert_at, at: [[-0.875 inch, -0.5 inch], [-0.875 inch, 0.5 inch], [0.875 inch, -0.5 inch], [0.875 inch, 0.5 inch]], d: 0.25 inch, depth: 0.5 inch)
"""
    for k, (q, dd) in enumerate(screw_pts):
        b += f"  frame tube_screw_{k}_at = {fr(q, dd, fx)}\n  tube_screw_{k} = hole(tube_screw_{k}_at, at: [0, 0], d: 0.201 inch)\n"
    part(name, title, PRINT, b)

mount("camera_mount_post", "Camera mount, front post", CAMS["right"], ((13.1, 4.5, 11.5), Y1, X1, 1.0, 3.1), ((12.7, 4.5, 11.5), 1.7, 1.75), [((13.1, 4.75, z), Y1) for z in (10.25, 12.75)], "Turns the camera out and up, toward the tags at the grids and the substation")
mount("camera_mount_tie", "Camera mount, rear tie", CAMS["rear"], ((-1.75, -4.0, 9.25), neg(Y1), X1, 3.1, 1.0), ((-1.75, -4.0, 9.95), 1.75, 2.3), [((x, -4.25, 9.25), neg(Y1)) for x in (-3.0, -.5)], "Looks back and up, over the battery")

# ---- Cable path for the lift: a tray on the mast, an energy chain, and an arm on the carriage
EC_B, EC_S, EC_R = 7.8, 4.1, 1.87                                                      # bend's middle with the lift down, length of a drawn piece, and bend radius. why: the radius is the one of the chain on the 2025 robot
TRAY_P = 4.35                                                                          # tray's middle above the rail. why: the stage's tie, the ropes and their clamps pass under it
EC_FIX, EC_TOP = TRAY_P + .5 + .19, TRAY_P + .5 + .19 + 2 * EC_R
EC_M0, EC_F = EC_B + EC_S, EC_B + EC_S + TRAVEL                                         # the chain's moving end and its fixed end
def tray(A):
    A.put("cable_tray", "tube.part", onrail(-8.9, 18.25, TRAY_P), z=N, x=AL, frame="middle", tall="1 inch", length=i(27.5))
    for nm, a in (("low", 5.75), ("high", 25.75)):
        A.own(f"tray_plate_{nm}")
        A.put(f"tray_cross_{nm}", "tube.part", onrail(-11.5, a, TRAY_P), z=N, frame="middle", tall="1 inch", length=i(4.2), end_gap=i(.9))
        A.put(f"tray_plug_out_{nm}", "tube_plug_1x1.part", onrail(-13.6, a, TRAY_P), z=V(X1), x=AL); screw(A, "socket_500", onrail(-13.85, a, TRAY_P), X1)
        A.put(f"tray_plug_in_{nm}", "tube_plug_1x1.part", onrail(-9.4, a, TRAY_P), z=V(neg(X1)), x=AL); screw(A, "button_1500", onrail(-8.4, a, TRAY_P), neg(X1))
        off = [0, -.5] if nm == "low" else [0, -.5]
        for w, q_ in (("a", -.5), ("b", .5)): strip(A, f"strip_tray_{nm}_{w}", onrail(-13.2875, a, q_), ALv, X1, 1.75)
        screws(A, "socket_750", [onrail(-13.85, a + o_, q_) for o_ in off for q_ in (-.5, .5)], X1)
        plate(f"tray_plate_{nm}", "Cable tray plate, 1/4 in aluminum", ALU, [lift(a - .8, -.9), lift(a + .45, -.9), lift(a + .5, TRAY_P + .5), lift(a - .8, TRAY_P + .5)], -13.85, -13.6, holes=[(lift(a, TRAY_P), .201, "tray screw")] + [(lift(a + o_, q_), .201, "rail screws") for o_ in off for q_ in (-.5, .5)], corner=.15, why="Holds the cable tray over the moving stages")
plate("chain_arm", "Arm for the energy chain, 1/4 in aluminum", ALU, [lift(8.2, .5), lift(10.3, .5), lift(10.45, .95), lift(12.0, .95), lift(13.4, EC_TOP - .8), lift(13.4, EC_TOP + 1.3), lift(EC_M0 - 1.1, EC_TOP + 1.3), lift(EC_M0 - 1.1, EC_TOP - .5)], -7.75, -7.5,
      holes=[(lift(TIE_A + d_, .75), .201, "nut strip screws") for d_ in (-.75, -.25, .25, .75)] + [(lift(EC_M0 - .5, EC_TOP + .69), .201, "stub screw")], corner=.25, why="Stands on the carriage tie and pulls the moving end of the energy chain along")
def chain_part(name, title, sketch_, seat):
    write(name + ".part", f"""partdown 3
part "{title}" {{
  // rough: the size of the 1 in wide chain on the 2025 robot, drawn smooth. In the model its pieces slide over each other as the lift moves. The real links roll round the bend
  bought
  color "#1f2124"
  mass 32 g   // rough: about 0.9 lb for the whole chain, a guess
{sketch_}  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
chain_part("energy_leg", "STAND-IN - energy chain, straight piece", f"  sketch box_plan on xy {{ box = rect(1 inch, 0.38 inch) - rect(0.88 inch, 0.25 inch) }}\n  box = extrude(box_plan, {i(EC_S)}, both: true)\n", "")
chain_part("energy_bend", "STAND-IN - energy chain, bend", f"  sketch half_plan on yz {{\n    keep = rect(4.5 inch, 2.25 inch, center: [0, -1.125 inch])\n    wall = (circle(r: {i(EC_R + .19)}) - circle(r: {i(EC_R + .125)})) + (circle(r: {i(EC_R - .125)}) - circle(r: {i(EC_R - .19)}))\n    half = wall & keep\n  }}\n  walls = extrude(half_plan, 1 inch, both: true)\n  sketch side_plan on yz(0.44 inch) {{\n    keep = rect(4.5 inch, 2.25 inch, center: [0, -1.125 inch])\n    side = (circle(r: {i(EC_R + .19)}) - circle(r: {i(EC_R - .19)})) & keep\n  }}\n  side_a = extrude(side_plan, 0.06 inch)\n  sketch side_plan_b on yz(-0.5 inch) {{\n    keep = rect(4.5 inch, 2.25 inch, center: [0, -1.125 inch])\n    side = (circle(r: {i(EC_R + .19)}) - circle(r: {i(EC_R - .19)})) & keep\n  }}\n  side_b = extrude(side_plan_b, 0.06 inch)\n", "")
def energy_chain():
    """Lines for main.asm. The bend moves with the middle stage, and each straight piece at a share of the way between the bend and its end."""
    rows, lines = [], []
    def piece(k, file, a, p, ratio):
        q = lift(a, p); z_ = AL
        # slide frame at the piece's own place, so that the joint moves it along the rail
        lines.append(f"  use {k} = part(\"{file}.part\")\n  frame {k}_at = place(origin: {pt((-8.9, *q))}, z: {AL}, x: {RIGHT})\n  joint {k}_slide = " + (f"prismatic({k}_at, {k}.seat, same_way: true, follows: lift, ratio: {n(ratio)})" if ratio else f"fixed({k}_at, {k}.seat, same_way: true)"))
    piece("chain_bend", "energy_bend", EC_B, (EC_FIX + EC_TOP) / 2, 1)
    for j in range(6):
        piece(f"chain_moving_{j}", "energy_leg", EC_B + EC_S / 2, EC_TOP, 1 + j / 5)
        piece(f"chain_fixed_{j}", "energy_leg", EC_B + EC_S / 2 + j / 5 * TRAVEL, EC_FIX, 1 - j / 5)
    return "\n".join(lines)

# ---- Wires of the lift: power and CAN for the lift, wrist and claw motors
AWG12, CANW, GAP12, GAPC = .15, .065, .155, .066                                         # insulated diameters, and the distance between a pair's middles
WIRE_LENGTH = {}
def solve3(M, v):
    d_ = lambda m: m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    D_ = d_(M); return tuple(d_([[v[r_] if k == j else M[r_][k] for k in range(3)] for r_ in range(3)]) / D_ for j in range(3))
def ribbon(pts, u, s_):
    """The path of one wire in a flat ribbon, s_ to the side of the ribbon's middle. u is that side on the first stretch, and it turns with the path."""
    t = [unit(add(b, neg(a))) for a, b in zip(pts, pts[1:])]
    us = [unit(add(u, mul(t[0], -dot(u, t[0]))))]
    for a, b in zip(t, t[1:]):
        v, k, w = cross(a, b), dot(a, b), us[-1]                                        # the least turn that takes one direction to the next
        us.append(unit(add(mul(w, k), cross(v, w), mul(v, dot(v, w) / (1 + k)))))
    out = [add(pts[0], mul(us[0], s_))]
    for k in range(len(t) - 1):
        M, r_ = [[0] * 3 for _ in range(3)], [0, 0, 0]
        for tt, uu in ((t[k], us[k]), (t[k + 1], us[k + 1])):
            for a in range(3):
                r_[a] += s_ * uu[a]
                for b in range(3): M[a][b] += (a == b) - tt[a] * tt[b]
        out.append(add(pts[k + 1], solve3(M, r_)))
    return out + [add(pts[-1], mul(us[-1], s_))]
def wire(A, name, colour, path):
    """One conductor. The path's corners get the bend that the wire's size needs."""
    d_, bend, least = (AWG12, .38, .308) if colour in ("red", "black") else (CANW, .38, .12)   # why: 12 AWG may bend to 7.8 mm, and a CAN pair to 3 mm
    t = [unit(add(b, neg(a))) for a, b in zip(path, path[1:])]
    take = [0] + [math.tan(math.acos(max(-1, min(1, dot(a, b)))) / 2) for a, b in zip(t, t[1:])] + [0]     # how much of a stretch a corner uses, for a bend of 1
    room = min(math.dist(a, b) / max(take[k] + take[k + 1], 1e-6) for k, (a, b) in enumerate(zip(path, path[1:])))
    bend = min(bend, room * .995)
    if bend < least: print("FIX", name, colour, "bend", round(bend, 3), "is under", least)
    WIRE_LENGTH[name] = WIRE_LENGTH.get(name, 0) + sum(math.dist(a, b) for a, b in zip(path, path[1:])) / 2
    title = {"red": "plus", "black": "minus", "yellow": "CAN high", "green": "CAN low"}[colour]
    write(f"wire_{name}_{colour}.part", f"""partdown 3
part "Wire, {name.replace('_', ' ')}, {title}, {'12 AWG' if d_ == AWG12 else '22 AWG'}" {{
  // rough: drawn at its insulated size, in the place where it is tied down
  bought
  material "Copper wire with insulation" (density: {3800 if d_ == AWG12 else 2600} kg/m3)
  color "{dict(red='#c62828', black='#1a1a1a', yellow='#e0b400', green='#2e7d32')[colour]}"
  wire = tube(along: [{', '.join(pt(q) for q in path)}], d: {i(d_)}, bend: {i(bend)})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
    A.own(f"wire_{name}_{colour}")
def pair(A, name, pts, u, kind="power", s_=0, head=None, tail=None):
    """Two conductors side by side, s_ from the ribbon's middle. head and tail may add points, each a function of the conductor's own first or last point."""
    for colour, k in ((("red", .5), ("black", -.5)) if kind == "power" else (("yellow", .5), ("green", -.5))):
        q = ribbon(pts, u, s_ + k * (GAP12 if kind == "power" else GAPC)); wire(A, name, colour, (head(q[0], k) if head else []) + q + (tail(q[-1], k) if tail else []))
for nm_, ttl_, sz_, col_ in (("plug_power", "Powerpole plug pair on a motor's power board", (.36, .66, .5), "#8c1d1d"), ("plug_can", "CAN plug", (.3, .2, .35), "#e0b400")):
    write(nm_ + ".part", f"""partdown 3
part "STAND-IN - {ttl_}" {{
  // rough: outside size only. The maker's board file is too heavy for this model
  bought
  color "{col_}"
  mass 8 g
  sketch plug_plan on xy {{ body = rect({i(sz_[0])}, {i(sz_[1])}, corner: 0.03 inch) }}
  plug = extrude(plug_plan, {i(sz_[2])})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}""")
S_WRIST, S_CLAW, S_CAN, LIFT_CAN = -.155, .155, 0, .105                                                # each cable's place in the flat bundle
def wires_fixed():
    wiring = Asm("wiring", "WIRES, fixed", "Power and CAN for the lift, wrist and claw motors, as far as the energy chain. Red is plus, and yellow is CAN high")
    core = (-.193, 3.722, 2.774)                                                           # the Systemcore's first CAN port
    pdh_x = lambda k: {1: 1.854, 8: -2.397, 9: -2.988, 10: -3.579}[k]                                 # the power hub's front terminals
    LM = (4.75 + 2.68 + 1.966, motor[0], motor[1] - 1.30)                                  # lift motor's power plug, pointing down
    # Lift motor: along the pan, up behind the rear tie, and up into the plug
    wiring.put("lift_power_plug", "plug_power.part", LM, z="[0, 0, -1]", x="[1, 0, 0]")
    z_ = LM[2] - .45
    pair(wiring, "lift_power", [(pdh_x(1), -1.3, 2.0), (pdh_x(1), -.6, 2.0), (6.2, -.6, 2.0), (6.2, -4.45, 2.0), (6.2, -4.45, 6.75), (LM[0], -4.45, 6.75), (LM[0], LM[1], 6.75), (LM[0], LM[1], z_)], X1)
    for k_, (nm_, x_end, z_run, up_) in enumerate((("can_core_to_lift", 10.25, 6.3, 6.65), ("can_lift_to_wrist", 10.02, 6.48, 6.42))): wiring.put(f"lift_can_plug_{k_}", "plug_can.part", (x_end, LM[1] + .1, 7.5), z="[0, 0, -1]", x="[0, 1, 0]")
    pair(wiring, "can_core_to_lift", [(core[0], core[1], core[2] - .1), (core[0], core[1], 3.35), (core[0], .5, 3.35), (core[0], .5, 1.9), (6.68, .5, 1.9), (6.68, -4.45, 1.9), (6.68, -4.45, 6.3), (10.25, -4.45, 6.3), (10.25, LM[1] + .1, 6.3), (10.25, LM[1] + .1, 7.2)], X1, "can")
    # The bundle for the wrist and claw: pan, left front post, underside of the rail, through the gap beside the stage, and under the tray
    LANE = [(-5.2, -.45, 2.0), (-12.05, -.45, 2.0), (-12.05, 2.42, 2.0), (-12.05, 2.42, 4.3), (-13.27, 2.42, 4.3), (-13.27, *lift(18.38, -1.145)), onrail(-13.27, 25.72, -1.145), onrail(-12.325, 25.72, -1.145), onrail(-12.325, 25.72, 3.68), onrail(-8.9, 25.72, 3.68), onrail(-8.9, 32.7, 3.68), onrail(-8.9, 32.7, EC_FIX + .05), onrail(-8.9, EC_F - .3, EC_FIX + .05)]
    def lane(name, s_, kind, prefix):
        for colour, k in ((("red", .5), ("black", -.5)) if kind == "power" else (("yellow", .5), ("green", -.5))):
            q = ribbon(LANE if kind == "power" else ribbon(LANE, Z1, LIFT_CAN), Y1, s_ + k * (GAP12 if kind == "power" else GAPC)); wire(wiring, name, colour, prefix(q[0], k) + q[1:])
    lane("wrist_power", S_WRIST, "power", lambda q, k: [(pdh_x(10) + k * GAP12, -1.3, 2.0), (pdh_x(10) + k * GAP12, q[1], 2.0)])
    lane("claw_power", S_CLAW, "power", lambda q, k: [(pdh_x(9) + k * GAP12, -1.3, 2.0), (pdh_x(9) + k * GAP12, q[1], 2.0)])
    lane("can_lift_to_wrist", S_CAN, "can", lambda q, k: [(10.02 + k * GAPC, LM[1] + .1, 7.2), (10.02 + k * GAPC, LM[1] + .1, 6.48 - k * GAPC), (10.02 + k * GAPC, -4.45, 6.48 - k * GAPC), (6.46 + k * GAPC, -4.45, 6.48 - k * GAPC), (6.46 + k * GAPC, -4.45, 2.25), (6.46 + k * GAPC, q[1], 2.25), (-4.4, q[1], 2.25), q])
    wiring.save()
# On the carriage: off the chain, down the arm, along the tie
def wires_carriage(A):
    ma_, mp_ = (m3[0] - START[0]) * c + (m3[1] - START[1]) * s, -(m3[0] - START[0]) * s + (m3[1] - START[1]) * c
    px = GX - 2.68 - 1.966
    A.put("wrist_power_plug", "plug_power.part", onrail(px, ma_ - 1.30, mp_), z=V(neg(ALv)), x=V(X1))
    for k_, x_ in enumerate((2.62, 2.15)): A.put(f"wrist_can_plug_{k_}", "plug_can.part", onrail(x_, ma_ - 1.15, mp_), z=V(neg(ALv)), x=V(Nv))
    DOWN = [onrail(-8.9, EC_M0 + .3, EC_TOP - .05), onrail(-8.9, 12.85, EC_TOP - .05), onrail(-7.92, 12.85, EC_TOP - .05), onrail(-7.92, 12.85, 7.6), onrail(-7.92, 11.25, 0), onrail(-7.92, 10.34, 0)]
    def go(name, s_, kind, rest): pair(A, name, DOWN + rest if kind == "power" else ribbon(DOWN + rest, Nv, LIFT_CAN), X1, kind, s_)
    go("wrist_power_moving", S_WRIST, "power", [onrail(px, 10.34, 0)] + [onrail(px, 10.34, mp_), onrail(px, ma_ - 1.75, mp_)])
    go("can_wrist_moving", S_CAN, "can", [onrail(2.62, 10.34, 0), onrail(2.62, 10.34, mp_), onrail(2.62, ma_ - 1.45, mp_)])
    go("claw_power_moving", S_CLAW, "power", [onrail(-9.2, 10.34, 0), onrail(-9.2, 12.0, 0), onrail(-10.6, 12.0, 0), onrail(-10.6, 29.2, 0), onrail(-9.87, 29.2, 0)])
    pair(A, "can_claw_moving", [onrail(2.15, ma_ - 1.45, mp_), onrail(2.15, 10.6, mp_), onrail(2.15, 10.6, .52), onrail(-9.1, 10.6, .52), onrail(-9.1, 12.0, .52), onrail(-10.6, 12.0, .52), onrail(-10.6, 29.2, .52), onrail(-9.87, 29.2, .52)], Nv, "can")
def wires_claw(A):
    y, z = PIVOT; mx = 5.8 - 1.996; top = h(0, 7.1)[1]
    A.put("claw_power_plug", "plug_power.part", (mx, mo[0], mo[1] + .96), x=V(Y1))
    A.put("claw_can_plug", "plug_can.part", (5.8 - 2.533, mo[0] - .55, mo[1] + .8), x=V(X1))
    pair(A, "claw_power_end", [(-9.8, y + .1, z - .12), (-4.5, y + .1, z - .12), (-4.5, y + .1, top), (-4.5, mo[0], top), (mx, mo[0], top), (mx, mo[0], mo[1] + 1.4)], Y1)
    pair(A, "can_claw_end", [(-9.8, y, z + .12), (-4.2, y, z + .12), (-4.2, y, top), (-4.2, mo[0] - .55, top), (5.8 - 2.533, mo[0] - .55, top), (5.8 - 2.533, mo[0] - .55, mo[1] + 1.1)], Y1, "can")
