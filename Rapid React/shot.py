"""Shot check: which exit speeds drop a 9.5 in, 9.5 oz ball into the upper hub (104 in up, 48 in wide).
Gravity and air drag (0.5), no spin. Distances are bumper face to hub center."""
from math import cos, hypot, pi, radians, sin

EXIT_Z, AHEAD = 28.0, 17.75 - 5.7      # exit height; bumper face ahead of the exit point


def step(v, el):
    """Path of the ball, x from the exit and z from the carpet, every .002 s."""
    k = .5 * .002377 * .5 * pi * (4.75 / 12) ** 2 / (.594 / 32.17)
    vx, vz, x, z = v * cos(radians(el)), v * sin(radians(el)), 0, EXIT_Z
    while z > 60 or vz > 0:
        s = hypot(vx, vz); vx -= k * s * vx * .002; vz -= (32.17 + k * s * vz) * .002
        x += vx * .024; z += vz * .024; yield x, z


def ok(v, el, d):
    edge = down = None; x0, z0 = 0, EXIT_Z
    for x, z in step(v, el):
        if x0 < d - 24 <= x: edge = z
        if z0 >= 104 > z: down = x
        x0, z0 = x, z
    return bool(edge and down and edge > 104 + 4.75 + 1 and abs(down - d) < 24 - 4.75 - 3)


def flight(v, el, d):
    """Points for the sketch, until the ball drops into the hub."""
    assert ok(v, el, d)
    p = []
    for x, z in step(v, el):
        p.append((x, z))
        if x > d - 24 and z < 104: break
    return p[::35] + [p[-1]]


if __name__ == "__main__":
    for el in (66, 70, 72, 74, 78, 80):
        r = {g: [v / 2 for v in range(40, 90) if ok(v / 2, el, g + AHEAD)] for g in (34, 38, 46, 50, 54, 58, 66, 82, 106, 130)}
        print(f"{el} deg: " + ", ".join(f"{g} in {v[0]}-{v[-1]}" for g, v in r.items() if v), "ft/s")
