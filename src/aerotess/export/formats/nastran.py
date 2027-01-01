"""Nastran bulk data file: nodes, quadrilaterals and triangles of the surface, one property number for each part."""
from ..shapes import meshes

ORDER, TITLE = 4, "Nastran"
ABOUT = {"aircraft.bdf": "Nastran: surface mesh, one property number for each part"}


def numbered(parts):
    """Numbers from 1 through all parts: (part number, name, [(node, point)], [(element, corners)])."""
    node = element = 0
    for number, (name, points, quads, triangles) in enumerate(parts, 1):
        nodes = [(node + i + 1, p) for i, p in enumerate(points)]
        faces = [(element + i + 1, [node + k + 1 for k in f]) for i, f in enumerate(list(quads) + list(triangles))]
        node, element = node + len(nodes), element + len(faces)
        yield number, name, nodes, faces


def files(aircraft, size):
    out = ["$ %s" % line for line in aircraft.about]
    out += ["$ Each part has its own property number; the parts overlap and are not joined.",
            "$ Nodes and elements only: thickness, material, supports and loads are for the user.", "CEND", "BEGIN BULK"]
    for number, name, nodes, faces in numbered(meshes(aircraft, size)):
        out.append("$ property %d: %s" % (number, name))
        for i, p in nodes:
            x, y, z = (v + 0.0 for v in p)
            out += ["%-8s%16d%16d%16.8f%16.8f%-8s" % ("GRID*", i, 0, x, y, "*"), "%-8s%16.8f%16d" % ("*", z, 0)]
        out += ["%-8s" % ("CQUAD4" if len(c) == 4 else "CTRIA3") + "".join("%8d" % v for v in [i, number] + c) for i, c in faces]
    return {"aircraft.bdf": "\n".join(out + ["ENDDATA", ""])}
