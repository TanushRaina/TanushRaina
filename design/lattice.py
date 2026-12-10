"""A genuinely three-dimensional rotating neural lattice, drawn as plain SVG.

GitHub shows README images in a script-free sandbox, so the rotation is precomputed:
every node and edge is projected through a perspective camera for FRAMES angles and the
path data is cycled with SMIL <animate>. Reduced-motion viewers get one still frame
(the `.rm-s` twin group, see hud.REDUCED_MOTION).
"""
import math

from hud import PAL, n

GOLDEN = math.pi * (3 - math.sqrt(5))


def sphere_points(count):
    pts = []
    for i in range(count):
        y = 1 - 2 * (i + .5) / count
        r = math.sqrt(max(0, 1 - y * y))
        a = i * GOLDEN
        pts.append((r * math.cos(a), y, r * math.sin(a)))
    return pts


def sphere_edges(pts, k=3, limit=.62):
    """Connect every node to its k nearest neighbours (deduplicated)."""
    edges = set()
    for i, p in enumerate(pts):
        near = sorted((math.dist(p, q), j) for j, q in enumerate(pts) if j != i)[:k]
        for d, j in near:
            if d < limit:
                edges.add((min(i, j), max(i, j)))
    return sorted(edges)


def project(p, theta, tilt=.38, roll=-.2, cam=3.4):
    """Rotate about the vertical axis, tilt towards the viewer, then apply perspective."""
    x, y, z = p
    c, s = math.cos(theta), math.sin(theta)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(tilt), math.sin(tilt)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(roll), math.sin(roll)
    x, y = x * c - y * s, x * s + y * c
    k = cam / (cam - z)
    return x * k, y * k, z


def _rot_axis(v, axis, ang):
    """Rodrigues rotation of v about a unit axis."""
    ax, ay, az = axis
    c, s = math.cos(ang), math.sin(ang)
    dot = ax * v[0] + ay * v[1] + az * v[2]
    cx = (ay * v[2] - az * v[1], az * v[0] - ax * v[2], ax * v[1] - ay * v[0])
    return tuple(v[i] * c + cx[i] * s + (ax, ay, az)[i] * dot * (1 - c) for i in range(3))


def _unit(v):
    m = math.sqrt(sum(a * a for a in v))
    return tuple(a / m for a in v)


def lattice(cx, cy, R, frames=36, dur=36, nodes=48, uid='lt'):
    """Return (moving_svg, still_svg, defs). Centre (cx, cy), radius R in px."""
    pts = sphere_points(nodes)
    edges = sphere_edges(pts)
    thetas = [2 * math.pi * f / frames for f in range(frames)]

    def frame_paths(theta):
        proj = [project(p, theta) for p in pts]
        e = ''.join(f'M{round(cx + proj[a][0] * R)} {round(cy + proj[a][1] * R)}'
                    f'L{round(cx + proj[b][0] * R)} {round(cy + proj[b][1] * R)}' for a, b in edges)
        d = ''.join(f'M{round(cx + x * R)} {round(cy + y * R)}h0' for x, y, _ in proj)
        return e, d

    fr = [frame_paths(t) for t in thetas]
    loop = lambda seq: ';'.join(seq + [seq[0]])
    anim = lambda vals: (f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" '
                         f'calcMode="linear" values="{loop(vals)}"/>')

    still = frame_paths(thetas[4])
    grad = (f'<radialGradient id="{uid}g" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{round(R * 1.05)}">'
            f'<stop stop-color="{PAL["ice"]}" stop-opacity=".95"/><stop offset=".45" stop-color="{PAL["teal"]}" stop-opacity=".7"/>'
            f'<stop offset=".85" stop-color="{PAL["azure"]}" stop-opacity=".38"/>'
            f'<stop offset="1" stop-color="{PAL["violet"]}" stop-opacity=".16"/></radialGradient>')

    def body(e, d, moving):
        ea = anim([f[0] for f in fr]) if moving else ''
        da = anim([f[1] for f in fr]) if moving else ''
        return (f'<path d="{e}" fill="none" stroke="url(#{uid}g)" stroke-width="1.15" stroke-linecap="round">{ea}</path>'
                f'<path d="{d}" fill="none" stroke="url(#{uid}g)" stroke-width="5" stroke-linecap="round">{da}</path>'
                f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.8" stroke-linecap="round">{da}</path>')

    # data packets travelling along great circles while the whole lattice turns
    packets = ''
    specs = [((.2, 1, .1), 2, PAL['ember'], 4.2), ((1, .3, -.5), -3, PAL['ice'], 3.2), ((-.4, .6, 1), 1, PAL['teal'], 3.6)]
    for axis, spins, col, rad in specs:
        axis = _unit(axis)
        seed = _unit((axis[1], -axis[0] + .3, .4))
        base = _rot_axis(seed, axis, 0)
        xs, ys, os_ = [], [], []
        for f in range(frames + 1):
            t = f / frames
            v = _rot_axis(base, axis, 2 * math.pi * spins * t)
            x, y, z = project(v, 2 * math.pi * t)
            xs.append(n(cx + x * R * 1.012)); ys.append(n(cy + y * R * 1.012)); os_.append('1' if z > -.15 else '.22')
        packets += (f'<g><circle r="{rad * 2.6}" fill="{col}" fill-opacity=".18">'
                    f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" values="{";".join(xs)}"/>'
                    f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" values="{";".join(ys)}"/></circle>'
                    f'<circle r="{rad}" fill="{col}">'
                    f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" values="{";".join(xs)}"/>'
                    f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" values="{";".join(ys)}"/>'
                    f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" values="{";".join(os_)}"/></circle></g>')
    moving = body(fr[0][0], fr[0][1], True) + packets
    return moving, body(still[0], still[1], False), grad
