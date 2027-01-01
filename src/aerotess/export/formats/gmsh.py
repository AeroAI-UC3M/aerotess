"""Script for Gmsh: it joins the solids of aircraft.step and meshes the air around one half of the aircraft."""
from . import step

ORDER, TITLE = 6, "Gmsh"
ABOUT = {"aircraft.geo": "Gmsh: a script that joins the parts of aircraft.step and meshes the air around them", **step.ABOUT}

SCRIPT = """\
// Run: gmsh -3 aircraft.geo -o aircraft.su2      (only the surface: gmsh -2 aircraft.geo -o surface.stl)
// The mesh is a start for a flow calculation: refine it where the flow needs it before you use a result.
SetFactory("OpenCASCADE");
Geometry.OCCTargetUnit = "M";
Geometry.ToleranceBoolean = 1e-4;   // m; without it OpenCASCADE cuts a T-tail wrongly
size_surface = %g;      // largest element on the aircraft, m
size_far = 40;           // element at the outer boundary, m
radius = 400;            // half length of the box of air, m
v() = ShapeFromFile("aircraft.step");
If (#v() > 1)
  body() = BooleanUnion{ Volume{v(0)}; Delete; }{ Volume{v({1:#v()-1})}; Delete; };
Else
  body() = v();
EndIf
skin() = Abs(Boundary{ Volume{body()}; });
box = newv; Box(box) = {-radius, 0, -radius, 2*radius, radius, 2*radius};
air() = BooleanDifference{ Volume{box}; Delete; }{ Volume{body()}; Delete; };
all() = Abs(Boundary{ Volume{air()}; });
e = 0.001;
wall() = Surface In BoundingBox{-radius/2, -e, -radius/2, radius/2, radius/2, radius/2};
sym() = Surface In BoundingBox{-radius-e, -e, -radius-e, radius+e, e, radius+e};
wall() -= sym();
far() = all(); far() -= wall(); far() -= sym();
Physical Surface("aircraft") = wall();
Physical Surface("symmetry") = sym();
Physical Surface("farfield") = far();
Physical Volume("air") = air();
MeshSize{ PointsOf{ Surface{far()}; } } = size_far;
MeshSize{ PointsOf{ Surface{wall()}; } } = size_surface;
Mesh.MeshSizeFromCurvature = 12;
Mesh.MeshSizeMin = 0.02;
Printf("volumes read %%g, bodies %%g, surfaces of the aircraft %%g, symmetry %%g, outer %%g", #v(), #body(), #wall(), #sym(), #far());
"""


def files(aircraft, size):
    return {**step.files(aircraft, size), "aircraft.geo": "".join("// %s\n" % line for line in aircraft.about) + SCRIPT % size}
