"""Abaqus input file: nodes, quadrilaterals and triangles of the surface, sets of nodes and elements for each part."""
from ..shapes import meshes
from .nastran import numbered

ORDER, TITLE = 5, "Abaqus"
ABOUT = {"aircraft.inp": "Abaqus: surface mesh, sets of nodes and elements for each part"}


def files(aircraft, size):
    out = ["*HEADING", aircraft.about[0]] + ["** " + line for line in aircraft.about[1:]] + [
        "** Each part has its own sets of nodes and elements; the parts overlap and are not joined.",
        "** Nodes and elements only: sections, materials, supports and loads are for the user.", "*NODE"]
    every = list(numbered(meshes(aircraft, size)))
    for _, _, nodes, _ in every:                                  # one block for all parts: some readers keep only the last one
        out += ["%d, %.8f, %.8f, %.8f" % (i, p[0] + 0.0, p[1] + 0.0, p[2] + 0.0) for i, p in nodes]
    for _, name, nodes, _ in every:
        out += ["*NSET, NSET=N_%s, GENERATE" % name.upper(), "%d, %d, 1" % (nodes[0][0], nodes[-1][0])]
    for _, name, _, faces in every:
        for corners, kind in ((4, "S4R"), (3, "S3R")):
            these = [(i, c) for i, c in faces if len(c) == corners]
            if these:
                out += ["*ELEMENT, TYPE=%s, ELSET=%s" % (kind, name.upper())] + [", ".join(map(str, [i] + c)) for i, c in these]
    return {"aircraft.inp": "\n".join(out) + "\n"}
