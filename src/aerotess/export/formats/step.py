"""STEP file (ISO 10303-21, AP214) with one closed solid for each part.

Every face is one B-spline surface; its curves pass exactly through the points of the rings. A curve through points is a cubic with a
continuous slope (Bessel slopes, double knots), so no equation has to be solved."""
import math

from ..files import MARK
from ..shapes import area_vector, dot, middle, minus, signed_volume

ORDER, TITLE = 1, "STEP"
ABOUT = {"aircraft.step": "STEP (AP214) for CAD programs: one closed solid for each part"}


def parameters(chains):
    """One common parameter for all chains: mean relative arc length."""
    n = len(chains[0])
    t = [0.0] * n
    for c in chains:
        steps = [math.dist(p, q) for p, q in zip(c, c[1:])]
        total, run = sum(steps) or 1.0, 0.0
        for i, s in enumerate(steps):
            run += s
            t[i + 1] += run / total / len(chains)
    t[-1] = 1.0
    return t


def cubic(points, t):
    """Control points of the cubic spline with double inner knots through `points` at the parameters t."""
    n, dim = len(points), len(points[0])
    if n == 2:
        a, b = points
        return [a, tuple(u + (v - u) / 3 for u, v in zip(a, b)), tuple(u + 2 * (v - u) / 3 for u, v in zip(a, b)), b]
    h = [b - a for a, b in zip(t, t[1:])]
    d = [[(points[i + 1][k] - points[i][k]) / h[i] for k in range(dim)] for i in range(n - 1)]
    m = [[(h[i] * d[i - 1][k] + h[i - 1] * d[i][k]) / (h[i - 1] + h[i]) for k in range(dim)] if 0 < i < n - 1 else None for i in range(n)]
    m[0] = [2 * d[0][k] - m[1][k] for k in range(dim)]
    m[-1] = [2 * d[-1][k] - m[-2][k] for k in range(dim)]
    out = [tuple(points[0])]
    for i in range(n - 1):
        out.append(tuple(points[i][k] + m[i][k] * h[i] / 3 for k in range(dim)))
        out.append(tuple(points[i + 1][k] - m[i + 1][k] * h[i] / 3 for k in range(dim)))
    return out + [tuple(points[-1])]


def knots(t):
    return [4] + [2] * (len(t) - 2) + [4], list(t)


LINE = ([2, 2], [0.0, 1.0])


class File:
    def __init__(self):
        self.rows, self.points, self.directions = [], {}, {}

    def add(self, text):
        self.rows.append(text)
        return "#%d" % len(self.rows)

    def point(self, p):
        key = tuple(round(v, 9) + 0.0 for v in p)
        if key not in self.points:
            self.points[key] = self.add("CARTESIAN_POINT('',(%s))" % ",".join(real(v) for v in key))
        return self.points[key]

    def direction(self, d):
        return self.add("DIRECTION('',(%s))" % ",".join(real(v) for v in d))

    def vertex(self, p):
        return self.add("VERTEX_POINT('',%s)" % self.point(p))

    def curve(self, control, degree, k):
        return self.add("B_SPLINE_CURVE_WITH_KNOTS('',%d,(%s),.UNSPECIFIED.,.F.,.F.,(%s),(%s),.UNSPECIFIED.)" % (
            degree, ",".join(self.point(p) for p in control), ",".join(map(str, k[0])), ",".join(real(v) for v in k[1])))

    def surface(self, grid, degrees, ku, kv):
        return self.add("B_SPLINE_SURFACE_WITH_KNOTS('',%d,%d,(%s),.UNSPECIFIED.,.F.,.F.,.F.,(%s),(%s),(%s),(%s),.UNSPECIFIED.)" % (
            degrees[0], degrees[1], ",".join("(%s)" % ",".join(self.point(p) for p in row) for row in grid),
            ",".join(map(str, ku[0])), ",".join(map(str, kv[0])), ",".join(real(v) for v in ku[1]), ",".join(real(v) for v in kv[1])))


def real(v):
    s = "%.10g" % v
    if "e" in s:
        a, b = s.split("e")
        return "%s%sE%d" % (a, "" if "." in a else ".", int(b))
    return s if "." in s else s + "."


def add_solid(f, s):
    """A solid: faces between the seams, one for each strip (straight) or one for the whole length (smooth), and two flat ends."""
    rings, n = s.rings, len(s.rings[0])
    outward = signed_volume(rings) > 0
    seams = list(s.seams) + [n]
    arcs = [[[r[k % n] for k in range(a, b + 1)] for r in rings] for a, b in zip(seams, seams[1:])]            # arcs[j][i]: ring i, side j
    smooth = s.along == "smooth"
    levels = [0, len(rings) - 1] if smooth else list(range(len(rings)))
    across = [parameters(arc) for arc in arcs]
    along = parameters([[r[k] for r in rings] for k in range(0, n, max(1, n // 8))])
    corner = {(i, j): f.vertex(rings[i][s.seams[j]]) for i in levels for j in range(len(s.seams))}
    ring_edge, side_edge = {}, {}
    for i in levels:                                                              # along each ring, from seam j to seam j + 1
        for j, arc in enumerate(arcs):
            c = f.curve(cubic(arc[i], across[j]), 3, knots(across[j]))
            ring_edge[i, j] = f.add("EDGE_CURVE('',%s,%s,%s,.T.)" % (corner[i, j], corner[i, (j + 1) % len(s.seams)], c))
    for a, b in zip(levels, levels[1:]):                                          # along each seam, from ring a to ring b
        for j, k in enumerate(s.seams):
            c = (f.curve(cubic([r[k] for r in rings], along), 3, knots(along)) if smooth
                 else f.curve([rings[a][k], rings[b][k]], 1, LINE))
            side_edge[a, j] = f.add("EDGE_CURVE('',%s,%s,%s,.T.)" % (corner[a, j], corner[b, j], c))
    faces = []

    def face(surface, loop, same):
        """loop: (edge, forward) in the direction that belongs to the normal of the surface."""
        if not same:
            loop = [(e, not d) for e, d in reversed(loop)]
        ids = [f.add("ORIENTED_EDGE('',*,*,%s,%s)" % (e, ".T." if d else ".F.")) for e, d in loop]
        bound = f.add("FACE_OUTER_BOUND('',%s,.T.)" % f.add("EDGE_LOOP('',(%s))" % ",".join(ids)))
        faces.append(f.add("ADVANCED_FACE('',(%s),%s,%s)" % (bound, surface, ".T." if same else ".F.")))

    m = len(s.seams)
    for a, b in zip(levels, levels[1:]):
        for j, arc in enumerate(arcs):
            if smooth:
                rows = [cubic(ring, across[j]) for ring in arc]                    # first around, then along
                grid = list(zip(*[cubic(list(column), along) for column in zip(*rows)]))
                surface = f.surface(grid, (3, 3), knots(along), knots(across[j]))
            else:
                surface = f.surface([cubic(arc[a], across[j]), cubic(arc[b], across[j])], (1, 3), LINE, knots(across[j]))
            # u from ring a to ring b, v around; the normal is Su x Sv and looks inwards if `outward` is true
            face(surface, [(side_edge[a, j], True), (ring_edge[b, j], True), (side_edge[a, (j + 1) % m], False), (ring_edge[a, j], False)], not outward)
    for i, back in ((levels[0], True), (levels[-1], False)):
        ring = rings[i]
        origin, normal = middle(ring), area_vector(ring)
        size = math.hypot(*normal)
        normal = [v / size for v in normal]
        ref = minus(ring[0], origin)
        off = dot(ref, normal)
        ref = [a - off * b for a, b in zip(ref, normal)]
        size = math.hypot(*ref)
        plane = f.add("PLANE('',%s)" % f.add("AXIS2_PLACEMENT_3D('',%s,%s,%s)" % (f.point(origin), f.direction(normal), f.direction([v / size for v in ref]))))
        # the ring runs counter-clockwise about `normal`
        face(plane, [(ring_edge[i, j], True) for j in range(m)], (not back) == outward)
    shell = f.add("CLOSED_SHELL('',(%s))" % ",".join(faces))
    return f.add("MANIFOLD_SOLID_BREP('%s',%s)" % (s.name, shell))


def files(aircraft, size):
    return {"aircraft.step": text(aircraft)}


def text(aircraft):
    f = File()
    context = f.add("APPLICATION_CONTEXT('automotive design')")
    f.add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,%s)" % context)
    product = f.add("PRODUCT('aircraft','aircraft','%s',(%s))" % (MARK, f.add("PRODUCT_CONTEXT('',%s,'mechanical')" % context)))
    f.add("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(%s))" % product)
    definition = f.add("PRODUCT_DEFINITION('design','',%s,%s)" % (f.add("PRODUCT_DEFINITION_FORMATION('','',%s)" % product),
                                                                f.add("PRODUCT_DEFINITION_CONTEXT('part definition',%s,'design')" % context)))
    shape = f.add("PRODUCT_DEFINITION_SHAPE('','',%s)" % definition)
    length = f.add("(LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT($,.METRE.))")
    angle = f.add("(NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.))")
    solid = f.add("(NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT())")
    tolerance = f.add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-6),%s,'distance_accuracy_value','confusion accuracy')" % length)
    space = f.add("(GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((%s)) GLOBAL_UNIT_ASSIGNED_CONTEXT((%s,%s,%s)) "
                  "REPRESENTATION_CONTEXT('Context','3D'))" % (tolerance, length, angle, solid))
    origin = f.add("AXIS2_PLACEMENT_3D('',%s,%s,%s)" % (f.point((0, 0, 0)), f.direction((0, 0, 1)), f.direction((1, 0, 0))))
    bodies = [add_solid(f, s) for s in aircraft.solids]
    f.add("SHAPE_DEFINITION_REPRESENTATION(%s,%s)" % (shape, f.add("ADVANCED_BREP_SHAPE_REPRESENTATION('aircraft',(%s),%s)" % (
        ",".join([origin] + bodies), space))))
    head = ["ISO-10303-21;"] + ["/* %s */" % line for line in aircraft.about] + [
        "HEADER;", "FILE_DESCRIPTION(('A %s, metres'),'2;1');" % MARK,
        "FILE_NAME('aircraft.step','%s',(''),(''),'AeroTESS','AeroTESS','');" % aircraft.stamp,
        "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]
    return "\n".join(head + ["#%d=%s;" % (i + 1, r) for i, r in enumerate(f.rows)] + ["ENDSEC;", "END-ISO-10303-21;", ""])
