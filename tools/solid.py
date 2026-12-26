"""Draws solids as the pictures of bbox3d do: light from above in dithered red, edges that run, drips, and a pool below."""
import math

import ink

# The mark has three reds, for what looks up, left and right. The picture goes through all those between the last two.
FLAT = (ink.RED, "#8f1226", "#5c0e1c")
DARK, LIGHT = (0x34, 0x08, 0x10), (0xB5, 0x16, 0x2E)
TONES = 9


def turned(p, rx, ry, rz):
    """`p` turned around x, y and z, in degrees."""
    x, y, z = p
    c, s = math.cos(math.radians(rx)), math.sin(math.radians(rx))
    y, z = c * y - s * z, s * y + c * z
    c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry))
    x, z = c * x + s * z, c * z - s * x
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))
    return c * x - s * y, s * x + c * y, z


def add(a, b, k=1.0):
    return tuple(i + j * k for i, j in zip(a, b))


def dot(a, b):
    return sum(i * j for i, j in zip(a, b))


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def unit(a):
    size = math.sqrt(dot(a, a)) or 1.0
    return tuple(i / size for i in a)


def middle(points):
    return tuple(sum(v) / len(points) for v in zip(*points))


def path(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def box(center, size, angles=(0, 0, 0)):
    """The faces of a box. `size` is that of its sides."""
    x, y, z = (v / 2 for v in size)
    corner = {(i, j, k): add(center, turned((i * x, j * y, k * z), *angles)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)}
    faces = [[(i, -1, -1), (i, 1, -1), (i, 1, 1), (i, -1, 1)] for i in (-1, 1)]
    faces += [[(-1, j, -1), (1, j, -1), (1, j, 1), (-1, j, 1)] for j in (-1, 1)]
    faces += [[(-1, -1, k), (1, -1, k), (1, 1, k), (-1, 1, k)] for k in (-1, 1)]
    return [[corner[c] for c in face] for face in faces]


def prism(outline, z, depth):
    """The faces of a flat outline in x and y, made `depth` thick from `z` back."""
    front, back = [(x, y, z) for x, y in outline], [(x, y, z - depth) for x, y in outline]
    around = range(len(outline))
    return [front, back] + [[front[i], front[i - 1], back[i - 1], back[i]] for i in around]


def bone(a, b, width):
    """The faces of a bone from `a` to `b`, as editors draw them: two pyramids, the short one at `a`."""
    along = add(b, a, -1)
    u = unit(cross(along, (0.3, 0.2, 1.0)))
    v = unit(cross(along, u))
    ring = [add(add(a, along, 0.17), w, k * width) for w, k in ((u, 1), (v, 1), (u, -1), (v, -1))]
    return [[tip, ring[i - 1], ring[i]] for tip in (a, b) for i in range(4)]


def limb(a, b, wide, narrow, gap=0.0):
    """The faces of a block from `a` to `b`, that goes from `wide` to `narrow`. `gap` is what it leaves free at each end."""
    along = unit(add(b, a, -1))
    a, b = add(a, along, gap), add(b, along, -gap)
    u = unit(cross(along, (0.0, 0.0, 1.0)))
    v = unit(cross(along, u))
    ends = [[add(add(p, u, i * w / 2), v, j * w / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, w in ((a, wide), (b, narrow))]
    return ends + [[ends[0][i - 1], ends[0][i], ends[1][i], ends[1][i - 1]] for i in range(4)]


class Scene:
    """What is put in it is drawn from far to near, so that near things cover far ones.

    `x` and `y` are where `center` lands, and `scale` how many pixels a unit is there. The camera goes around by `yaw` and
    looks down by `pitch`, in degrees, from `far` units. `pen` makes lines, cells and drips larger. A `flat` one is for the mark.
    """

    def __init__(self, x, y, scale, yaw=31, pitch=19, far=26.0, center=(0, 0, 0), pen=1.0, flat=False):
        self.x, self.y, self.scale, self.yaw, self.pitch, self.far, self.center = x, y, scale, yaw, pitch, far, center
        self.pen, self.flat, self.items = pen, flat, []

    def seen(self, p):
        """Where a point is as the camera sees it: right, up and towards the camera."""
        return turned(turned(add(p, self.center, -1), 0, -self.yaw, 0), self.pitch, 0, 0)

    def point(self, p):
        a, b, c = self.seen(p)
        k = self.scale * self.far / (self.far - c)
        return self.x + a * k, self.y - b * k

    def depth(self, p):
        """More is nearer."""
        return -math.dist(self.seen(p), (0, 0, self.far))

    def put(self, svg, depth, layer=0):
        """Higher layers cover lower ones, wherever they are."""
        self.items.append((layer, depth, len(self.items), svg))
        return depth

    def solid(self, faces, layer=0, tone=0.0, depth=None, fill=None, line=3.2):
        """A convex solid. `tone` makes it lighter or darker, and `fill` gives it one color. Answers its depth, for its drips."""
        inside = middle([middle(face) for face in faces])
        depth = self.depth(inside) if depth is None else depth
        out = []
        for face in faces:
            at = middle(face)
            normal = unit(cross(add(face[1], face[0], -1), add(face[2], face[0], -1)))
            if dot(normal, add(at, inside, -1)) < 0:
                normal = tuple(-v for v in normal)
            a, b, c = turned(turned(normal, 0, -self.yaw, 0), self.pitch, 0, 0)
            x, y, z = self.seen(at)
            # A face that looks away from the camera is not seen.
            if -a * x - b * y + c * (self.far - z) <= 1e-9:
                continue
            # The light comes from above, a little from the left and the front.
            light = ink.clamp((-0.25 * normal[0] + 0.85 * normal[1] + 0.46 * normal[2] + 0.3) / 1.15 + tone)
            if fill:
                color = fill
            elif self.flat:
                color = FLAT[0] if light > 0.72 else FLAT[1] if light > 0.36 else FLAT[2]
            else:
                color = f"url(#tone{round(light * (TONES - 1))})"
            out.append(f'<path d="{path([self.point(p) for p in face])}" fill="{color}"/>')
        width = line * self.pen
        return self.put(f'<g stroke="{ink.BLACK}" stroke-width="{width:.1f}" stroke-linejoin="round">{"".join(out)}</g>', depth, layer)

    def ball(self, p, radius, layer=0, depth=None):
        """A small round thing: a joint, or a drop in the air."""
        x, y = self.point(p)
        r = radius * self.scale
        svg = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{ink.RED}" stroke="{ink.BLACK}" stroke-width="{3.2 * self.pen:.1f}"/>'
        return self.put(svg, self.depth(p) if depth is None else depth, layer)

    def vein(self, points, width, layer=0, depth=None, color=ink.RED, edge=ink.BLACK):
        """A tube through the points."""
        flat = [self.point(p) for p in points]
        d = f"M{flat[0][0]:.1f} {flat[0][1]:.1f}" + "".join(
            f"Q{b[0]:.1f} {b[1]:.1f} {(b[0] + c[0]) / 2:.1f} {(b[1] + c[1]) / 2:.1f}" for b, c in zip(flat[1:], flat[2:])
        ) + f"L{flat[-1][0]:.1f} {flat[-1][1]:.1f}"
        w = width * self.scale
        svg = "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{v:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
                      for c, v in ((edge, w + 6.4 * self.pen), (color, w)))
        return self.put(svg, self.depth(middle(points)) if depth is None else depth, layer)

    def drip(self, p, length, width, depth, layer=0):
        """Blood that runs down from `p`, over what has that depth."""
        px, py = self.point(p)
        u = self.pen
        w, h = width * u, length * u
        self.put(
            f'<path fill="{ink.RED}" d="M{px - 2.4 * w:.1f} {py - 2 * u:.1f}C{px - w:.1f} {py:.1f} {px - w / 2:.1f} {py + w:.1f} {px - w / 2:.1f} {py + 2 * w:.1f}'
            f'L{px - w / 2:.1f} {py + h - w:.1f}C{px - w:.1f} {py + h:.1f} {px - w:.1f} {py + h + 1.3 * w:.1f} {px:.1f} {py + h + 1.3 * w:.1f}'
            f'C{px + w:.1f} {py + h + 1.3 * w:.1f} {px + w:.1f} {py + h:.1f} {px + w / 2:.1f} {py + h - w:.1f}L{px + w / 2:.1f} {py + 2 * w:.1f}'
            f'C{px + w / 2:.1f} {py + w:.1f} {px + w:.1f} {py:.1f} {px + 2.4 * w:.1f} {py - 2 * u:.1f}Z"/>',
            depth + 1e-6, layer,
        )

    def pool(self, wide, deep, y=0.0, at=(0.0, 0.0), drops=7, seed=1):
        """The blood on the ground under it all, and the drops around it."""
        edge = [(at[0] + math.cos(a) * wide * (1 + 0.10 * math.sin(5 * a + seed) + 0.03 * math.sin(11 * a)), y,
                 at[1] + math.sin(a) * deep * (1 + 0.16 * math.sin(7 * a + 2 * seed))) for a in (i * math.tau / 72 for i in range(72))]
        self.put(f'<path d="{path([self.point(p) for p in edge])}" fill="#3a0a13"/>', 0, -9)
        for i in range(drops):
            turn = math.tau * (i + 0.7 * ink.lattice(i, 1, seed)) / drops
            away, r = 1.12 + 0.2 * ink.lattice(i, 2, seed), (5 + 9 * ink.lattice(i, 3, seed)) * self.pen
            px, py = self.point((at[0] + math.cos(turn) * wide * away, y, at[1] + math.sin(turn) * deep * away * 1.1))
            self.put(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r:.1f}" ry="{r * 0.42:.1f}" fill="#8a1023"/>', 0, -8)

    def svg(self):
        drawn = "".join(item[3] for item in sorted(self.items, key=lambda item: item[:3]))
        if self.flat:
            return drawn
        cell, u = max(2, round(3 * self.pen)), self.pen
        side = 96 * cell
        tones = [f'<image id="cells" width="{side}" height="{side}" style="image-rendering:pixelated" href="{ink.blood(96, 96, 3)}"/>']
        for i in range(TONES):
            k = i / (TONES - 1)
            base = "#" + "".join(f"{round(a + (b - a) * k):02x}" for a, b in zip(DARK, LIGHT))
            tones.append(f'<pattern id="tone{i}" width="{side}" height="{side}" patternUnits="userSpaceOnUse"><rect width="{side}" height="{side}" fill="{base}"/><use href="#cells" opacity="{0.3 + 0.7 * k:.2f}"/></pattern>')
        return (
            f'<defs>{"".join(tones)}</defs>'
            f'<filter id="run" x="-4%" y="-4%" width="108%" height="108%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="{0.045 / u:.4f} {0.06 / u:.4f}" numOctaves="2" seed="3"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="{4 * u:.2f}" xChannelSelector="R" yChannelSelector="G"/></filter>'
            f'<g filter="url(#run)">{drawn}</g>'
        )
