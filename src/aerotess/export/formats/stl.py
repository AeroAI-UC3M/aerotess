"""STL file (text) with one closed surface of triangles for each part. The format has no comments: the note stands behind the first name."""
import math

from ..files import MARK, seal
from ..shapes import cross, halves, meshes, minus

ORDER, TITLE = 3, "STL"
ABOUT = {"aircraft.stl": "STL: one closed surface of triangles for each part"}


def files(aircraft, size):
    out = []
    for number, (name, points, quads, triangles) in enumerate(meshes(aircraft, size)):
        out.append("solid %s%s" % (name, "" if number else " - a %s; %s" % (MARK, seal(aircraft.shape))))
        for p, q, r in ((points[i] for i in f) for f in halves(quads) + triangles):
            n = cross(minus(q, p), minus(r, p))
            length = math.hypot(*n)
            if length < 1e-12:                                   # two of the three points are the same
                continue
            out += ["facet normal %.6e %.6e %.6e" % tuple(v / length + 0.0 for v in n), " outer loop"]
            out += ["  vertex %.6e %.6e %.6e" % (x[0] + 0.0, x[1] + 0.0, x[2] + 0.0) for x in (p, q, r)] + [" endloop", "endfacet"]
        out.append("endsolid %s" % name)
    return {"aircraft.stl": "\n".join(out) + "\n"}
