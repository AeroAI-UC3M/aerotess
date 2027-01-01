"""The aircraft of a CPACS file as closed solids, the one geometry behind every format. Metres.

A solid is a chain of plane rings; every ring has the same number of points, and point k of all rings lies on the same line along
the solid. `seams` are the point numbers where faces meet (wing: trailing and leading edge). `along`: "straight" (ruled between two
rings, as CPACS defines it) or "smooth" (cubic through all rings: the fuselage). Both sides of a mirrored wing are one solid, so
there is no face in the plane of symmetry."""
import dataclasses
import math
import pathlib
import re

from .. import view
from .files import MARK, ExportError, checksum, seal

CAP = 0.02                      # m: a ring that is a single point (nose, tail of the fuselage) becomes one of this size
SMALL = 1e-3                    # m: a section smaller than this has no size
MAX_FACES = 2_000_000


@dataclasses.dataclass
class Solid:
    name: str                   # letters, digits and _, starts with a letter
    kind: str                   # fuselage, wing, tail, strut, nacelle
    label: str                  # for messages: "Tailplane"
    rings: list
    seams: tuple
    along: str
    pair: str = ""              # "right" or "left": one of two solids, the other one is its mirror image


@dataclasses.dataclass
class Aircraft:
    parts: list                 # view.Component, as in the file
    solids: list
    made_by: str                # "AeroTESS x.y.z, edition corrected", or ""
    stamp: str                  # time stamp in the head of the CPACS file, or ""

    @property
    def about(self):
        """The first lines of every file, without the signs of a comment."""
        return ["A %s: surfaces in metres, x to the tail, y to the right, z up." % MARK] + (
            ["The design was calculated with %s." % self.made_by] if self.made_by else []) + [
            "Not a detailed geometry: no pylons, fairings, control surfaces, flow through the engine or structure.",
            "Changed files are not replaced by a new export: %s." % seal(self.shape)]

    @property
    def shape(self):
        """A checksum of the solids, to know the files of one aircraft."""
        return checksum(";".join("%s:%s" % (s.name, ",".join("%.6f" % v for r in s.rings for p in r for v in p)) for s in self.solids).encode("ascii"))


def read(xml_path):
    """The Aircraft of a CPACS file of AeroTESS. ExportError if a part gives no closed solid, ViewError if the file cannot be read."""
    parts = view.load_geometry(xml_path)
    root = view.read_xml(pathlib.Path(xml_path))
    info = root.find("header/versionInfos/versionInfo")
    text, stamp = ("", "") if info is None else ((info.findtext(k) or "").strip() for k in ("description", "timestamp"))
    made_by = re.search(r"AeroTESS [0-9][\w.]*(, edition [a-z]+)?", text)
    solids = []
    for c in parts:
        solids += of_component(c)
    names = [s.name for s in solids]
    if len({n.upper() for n in names}) != len(names):
        raise ExportError("two parts of the CPACS file have the same name")
    for s in solids:
        check(s)
    return Aircraft(parts, solids, made_by[0] if made_by else "", stamp if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", stamp) else "")


def size(ring):
    return max(math.dist(ring[0], p) for p in ring)


def flip(ring):
    return [(x, -y, z) for x, y, z in ring]


def middle(ring):
    return tuple(sum(p[k] for p in ring) / len(ring) for k in range(3))


def disc(at, like):
    """A ring of the size CAP around the point `at`, in the plane x = const, with the shape of the ring `like`."""
    f, centre = CAP / size(like), middle(like)
    small = [tuple(c + f * (v - c) for v, c in zip(p, centre)) for p in like]
    centre = middle(small)
    return [(at[0], y - centre[1] + at[1], z - centre[2] + at[2]) for _, y, z in small]


def of_component(c):
    """The solids of one part of the file."""
    out = []
    for number, strip in enumerate(c.strips):
        name = re.sub(r"[^A-Za-z0-9_]", "_", c.uid) or "part"
        name = ("" if name[0].isalpha() else "p_") + name[:40] + ("_%d" % (number + 1) if len(c.strips) > 1 else "")
        rings, n = [list(r) for r in strip], len(strip[0])
        quarters = (0, n // 4, n // 2, 3 * n // 4)

        def solid(rings, seams, along="straight", pair=""):
            out.append(Solid(name + ("_" + pair if pair else ""), c.kind, c.label, rings, seams, along, pair))
        if c.kind == "fuselage":
            for end, inner in ((0, 1), (-1, -2)):
                if size(rings[end]) < CAP and size(rings[inner]) >= SMALL:       # a point: a small disc instead
                    rings[end] = disc(middle(rings[end]), rings[inner])
            keep = [rings[0]] + [b for a, b in zip(rings, rings[1:]) if abs(b[0][0] - a[0][0]) > 1e-6]
            solid(keep, quarters, "smooth")
        elif c.kind == "nacelle":
            keep = [r for r in rings if size(r) > CAP]
            solid(keep, quarters, pair="right" if c.mirrored else "")
            if c.mirrored:
                solid([flip(r) for r in keep], quarters, pair="left")
        else:
            seams = (0, max(range(n), key=lambda i: math.dist(rings[0][0], rings[0][i])))
            if c.mirrored and max(abs(p[1]) for p in rings[0]) < 1e-6:            # both sides in one solid
                solid([flip(r) for r in reversed(rings[1:])] + rings, seams)
            elif c.mirrored:
                solid(rings, seams, pair="right")
                solid([flip(r) for r in rings], seams, pair="left")
            else:
                solid(rings, seams)
    return out


# ------------------------------------------------------------------------------------------------------------- vectors
def minus(p, q):
    return (p[0] - q[0], p[1] - q[1], p[2] - q[2])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def area_vector(ring):
    """Normal of a plane ring; its length is twice the area."""
    m, out = middle(ring), (0.0, 0.0, 0.0)
    for p, q in zip(ring, ring[1:] + ring[:1]):
        out = tuple(u + v for u, v in zip(out, cross(minus(p, m), minus(q, m))))
    return out


# -------------------------------------------------------------------------------------------------- is it a closed solid?
def check(solid):
    """ExportError if the rings give no closed solid: a section without size or without thickness, or two sections that cross."""
    def refuse(what, ring):
        x, y, z = middle(ring)
        why = view.folded(solid.rings) if solid.kind == "fuselage" else None
        raise ExportError("the %s gives no closed solid: %s (x = %.2f m, y = %.2f m, z = %.2f m). %sNothing was written. Look at the shape with `aerotess view` "
                          "and change the input" % (solid.label.lower(), what, x, abs(y) if solid.kind != "tail" else y, z, why + " " if why else ""))
    rings = solid.rings
    if len(rings) < 2:
        refuse("it has only one section", rings[0])
    normals = []
    for ring in rings:
        n, d = area_vector(ring), size(ring)
        length = math.hypot(*n)
        if d < SMALL:
            refuse("a section has no size", ring)
        if length < 2e-4 * d * d:                                                # thinner than about 0.03 % of the chord
            refuse("a section has no thickness", ring)
        normals.append(tuple(v / length for v in n))
    if solid.kind == "nacelle":                                                  # its sections go forward inside the lip and back outside
        if abs(signed_volume(rings)) < SMALL ** 3:
            refuse("it has no volume", rings[0])
        return
    way = 1.0 if dot(normals[0], minus(middle(rings[1]), middle(rings[0]))) > 0 else -1.0
    for a, b, na, nb in zip(rings, rings[1:], normals, normals[1:]):             # all of b on one side of a, all of a on the other side of b
        ma, mb = middle(a), middle(b)
        if min(way * dot(na, minus(p, ma)) for p in b) <= 0 or min(way * dot(nb, minus(mb, p)) for p in a) <= 0:
            refuse("two sections cross", b)


# ------------------------------------------------------------------------------------------------ polygons (STL, meshes)
def signed_volume(rings):
    """Of the polyhedron with flat ends; positive if the quadrilateral (i, k), (i, k+1), (i+1, k+1), (i+1, k) looks outwards."""
    six = 0.0
    for a, b in zip(rings, rings[1:]):
        for k in range(len(a)):
            p, q, r, s = a[k - 1], a[k], b[k], b[k - 1]
            for t in ((p, q, r), (p, r, s)):
                six += dot(t[0], cross(t[1], t[2]))
    for ring, sign in ((rings[0], -1), (rings[-1], 1)):
        m = middle(ring)
        for k in range(len(ring)):
            six += sign * dot(m, cross(ring[k - 1], ring[k]))
    return six / 6


def refine(solid, step):
    """Rings so close that no strip is longer than `step` (straight between two sections)."""
    out = [solid.rings[0]]
    for a, b in zip(solid.rings, solid.rings[1:]):
        n = max(1, math.ceil(max(math.dist(p, q) for p, q in zip(a, b)) / step))
        for i in range(1, n + 1):
            t = i / n
            out.append(list(b) if i == n else [tuple(u + t * (v - u) for u, v in zip(p, q)) for p, q in zip(a, b)])
    return out


def ladder(a, b):
    """Triangles between two chains of numbers with common ends: the upper and the lower side of a wing tip."""
    i = j = 0
    out = []
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or i < len(a) - 1 and (i + 1) * (len(b) - 1) <= (j + 1) * (len(a) - 1):
            out.append((a[i], a[i + 1], b[j]))
            i += 1
        else:
            out.append((a[i], b[j + 1], b[j]))
            j += 1
    return [f for f in out if len(set(f)) == 3]


def mesh(solid, step):
    """(points, quads, triangles): a closed surface, numbers from 0, normals outwards."""
    rings = refine(solid, step)
    n = len(rings[0])
    points = [p for r in rings for p in r]
    quads = [(i * n + (k - 1) % n, i * n + k, (i + 1) * n + k, (i + 1) * n + (k - 1) % n) for i in range(len(rings) - 1) for k in range(n)]
    triangles = []
    for start, looks_back in ((0, True), ((len(rings) - 1) * n, False)):
        ring = list(range(start, start + n))
        if len(solid.seams) == 2:
            nose = solid.seams[1]
            faces = ladder(ring[:nose + 1], [ring[0]] + ring[:nose - 1:-1])
        else:                                                                     # round: a fan from the middle
            points.append(middle([points[k] for k in ring]))
            faces = [(ring[k - 1], ring[k], len(points) - 1) for k in range(n)]
        triangles += [f[::-1] for f in faces] if looks_back else faces
    if signed_volume(solid.rings) < 0:
        quads, triangles = [q[::-1] for q in quads], [t[::-1] for t in triangles]
    return points, quads, triangles


def meshes(aircraft, step):
    """[(name, points, quads, triangles)] of all solids; the numbers of the points start at 0 in every part."""
    faces = 0
    for s in aircraft.solids:
        faces += len(s.rings[0]) * sum(max(1, math.ceil(max(math.dist(p, q) for p, q in zip(a, b)) / step)) for a, b in zip(s.rings, s.rings[1:]))
    if faces > MAX_FACES:
        raise ExportError("elements of %g m give a mesh of %.1f million elements; take a larger --size" % (step, faces / 1e6))
    return [(s.name,) + mesh(s, step) for s in aircraft.solids]


def area_volume(points, quads, triangles):
    """Area and volume of a closed mesh."""
    area = six = 0.0
    for f in halves(quads) + list(triangles):
        p, q, r = (points[i] for i in f)
        area += math.hypot(*cross(minus(q, p), minus(r, p))) / 2
        six += dot(p, cross(q, r))
    return area, six / 6


def halves(quads):
    """Two triangles for each quadrilateral."""
    return [t for q in quads for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
