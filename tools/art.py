"""What `tools/cards.py` draws of bworld: a world in pieces, of which some come and go."""
import math

import ink
from solid import Scene, dot, unit

NAME = "bworld"
TITLE = "bworld: a world in pieces, with blood"
LINES = [["Worlds for many players."], ["In pieces that come and go."], [["pure Blood"], ", no FFI."]]
LAST = ["split, stream, ", ["replicate"], "."]


def piece(lat, lon, low, high):
    """The faces of a piece of a ball, between two latitudes, two longitudes and two radii."""
    corner = {}
    for a, u in enumerate(lat):
        for b, v in enumerate(lon):
            way = (math.cos(u) * math.sin(v), math.sin(u), math.cos(u) * math.cos(v))
            for c, r in enumerate((low, high)):
                corner[a, b, c] = tuple(r * w for w in way)
    faces = [[(0, 0, c), (0, 1, c), (1, 1, c), (1, 0, c)] for c in (0, 1)]
    faces += [[(a, 0, 0), (a, 1, 0), (a, 1, 1), (a, 0, 1)] for a in (0, 1)]
    faces += [[(0, b, 0), (1, b, 0), (1, b, 1), (0, b, 1)] for b in (0, 1)]
    return [[corner[c] for c in face] for face in faces]


def ball(scene, rows, columns, out, land, line, rough):
    """`out` says how far each piece has gone from its place."""
    camera = scene.seen
    for i in range(rows):
        lat = [math.pi * ((i + e) / rows - 0.5) for e in (0, 1)]
        for j in range(columns):
            lon = [math.tau * (j + e) / columns for e in (0, 1)]
            u, v = sum(lat) / 2, sum(lon) / 2
            way = (math.cos(u) * math.sin(v), math.sin(u), math.cos(u) * math.cos(v))
            facing = camera(tuple(a + b for a, b in zip(way, scene.center)))[2]
            gone = out.get((i, j), 0)
            if facing < -0.25 and not gone:
                continue
            ground = ink.layered(way[0] * 1.7 + 2.35, way[1] * 1.7 - way[2] * 0.6 + 8.2, 33) if rough else 0
            high = 1.0 + (0.06 + 0.4 * (ground - land) if ground > land else 0)
            shape = piece(lat, lon, 0.74, high)
            shape = [[tuple(a + gone * b for a, b in zip(p, way)) for p in face] for face in shape]
            scene.solid(shape, layer=1 if gone else 0, tone=(0.3 if ground > land else -0.95) if rough else 0.05, line=line)
            if not rough and gone:
                continue
            if gone:
                # What is left where it was: the dark inside.
                scene.solid(piece(lat, lon, 0.5, 0.7), layer=-1, tone=-0.5, line=line)


def picture(x, y, k):
    scene = Scene(x - 34, y - 8, 164 * k, yaw=-14, pitch=17, far=8, pen=0.9 * k)
    out = {(7, 2): 0.30, (7, 3): 0.62, (6, 3): 0.44, (8, 3): 0.36, (5, 4): 0.5, (6, 4): 0.8}
    ball(scene, 12, 24, out, 0.5, 2.3, True)
    for lat, lon, length, width in ((-6, -46, 64, 8), (-16, -8, 48, 8), (-34, -28, 40, 7), (12, -30, 34, 6), (-30, 14, 56, 8)):
        u, v = math.radians(lat), math.radians(lon)
        scene.drip((1.05 * math.cos(u) * math.sin(v), 1.05 * math.sin(u), 1.05 * math.cos(u) * math.cos(v)), length, width, 0, layer=2)
    scene.pool(1.45, 0.62, y=-1.27, at=(0.05, 0.05), seed=4)
    return scene.svg()


def mark():
    scene = Scene(46, 53, 42, yaw=-12, pitch=20, far=400, flat=True, pen=0.62)
    ball(scene, 5, 8, {(3, 1): 0.34}, 9, 3.2, False)
    scene.drip((0.74, 0.3, 0.6), 17, 6, 0, layer=2)
    scene.drip((-0.1, -0.31, 0.95), 19, 7, 0, layer=2)
    return scene.svg()
