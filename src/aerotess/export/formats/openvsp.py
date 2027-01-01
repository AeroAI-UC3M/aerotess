"""Script for OpenVSP that builds the aircraft from its own components, which can then be edited there."""
import math

ORDER, TITLE = 2, "OpenVSP"
ABOUT = {"aircraft.vspscript": "OpenVSP: a script that builds the aircraft from components that you can edit"}


def ellipse(ring):
    ys, zs = [p[1] for p in ring], [p[2] for p in ring]
    return ring[0][0], max(ys) - min(ys), max(zs) - min(zs), (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2


def sections(ring, nose):
    """Leading edge, chord, angle (nose up, degrees), upper and lower side with chord 1."""
    le, te = ring[nose], ring[0]
    dx, dz = te[0] - le[0], te[2] - le[2]
    chord, angle = math.hypot(dx, dz), math.atan2(-dz, dx)
    ca, sa = math.cos(angle), math.sin(angle)
    flat = [(((p[0] - le[0]) * ca - (p[2] - le[2]) * sa) / chord, ((p[0] - le[0]) * sa + (p[2] - le[2]) * ca) / chord) for p in ring]
    a, b = flat[nose::-1], flat[nose:] + flat[:1]                        # both from the leading to the trailing edge
    if sum(z for _, z in a) < sum(z for _, z in b):
        a, b = b, a
    return le, chord, math.degrees(angle), a, b


def straight(rings, tolerance=0.005):
    """Drop the rings that lie, within the tolerance, on straight lines between the ones that stay."""
    out, i = [rings[0]], 0
    while i < len(rings) - 1:
        j = i + 1
        while j + 1 < len(rings) and all(distance(rings[i], r, rings[j + 1]) < tolerance for r in rings[i + 1:j + 1]):
            j += 1
        out.append(rings[j])
        i = j
    return out


def distance(a, r, b):
    t = (r[0][0] - a[0][0]) / (b[0][0] - a[0][0])
    return max(math.dist(q, [u + t * (w - u) for u, w in zip(p, s)]) for p, q, s in zip(a, r, b))


def array(name, pairs):
    return ["    array<vec3d> %s(%d);" % (name, len(pairs))] + ["    %s[%d].set_xyz(%.7f, %.7f, 0.0);" % (name, i, x, z) for i, (x, z) in enumerate(pairs)]


def body(name, rings, mirrored):
    rings = straight(rings)
    e = [ellipse(r) for r in rings]
    length = e[-1][0] - e[0][0]
    out = ["{", '    string g = AddGeom("FUSELAGE", "");', '    SetGeomName(g, "%s");' % name,
           '    SetParmVal(g, "Length", "Design", %.7f);' % length, '    SetParmVal(g, "X_Rel_Location", "XForm", %.7f);' % e[0][0],
           '    SetParmVal(g, "Y_Rel_Location", "XForm", %.7f);' % e[0][3],
           '    SetParmVal(g, "Tess_W", "Shape", 33);',
           '    SetParmVal(g, "Sym_Planar_Flag", "Sym", %d);' % (2 if mirrored else 0),
           "    while (GetNumXSec(GetXSecSurf(g, 0)) > 2) CutXSec(g, 1);",
           "    for (int i = 0; i < %d; i++) InsertXSec(g, 0, XS_ELLIPSE);" % (len(e) - 2), "    string s = GetXSecSurf(g, 0);"]
    for i, (x, w, h, y, z) in reversed(list(enumerate(e))):                       # from the end: a section cannot pass the next one
        out += ["    ChangeXSecShape(s, %d, XS_ELLIPSE);" % i, "    { string x = GetXSec(s, %d);" % i,
                '      SetParmVal(GetXSecParm(x, "XLocPercent"), %.9f); SetParmVal(GetXSecParm(x, "ZLocPercent"), %.9f);' % ((x - e[0][0]) / length, z / length),
                '      SetParmVal(GetXSecParm(x, "Ellipse_Width"), %.7f); SetParmVal(GetXSecParm(x, "Ellipse_Height"), %.7f);' % (w, h),
                "      ResetXSecSkinParms(x); SetXSecContinuity(x, 0);" + (' SetParmVal(GetXSecParm(x, "SectTess_U"), 3); }' if i else " }")]
    return out + ["    Update();", "}"]


def nacelle(name, rings, mirrored):
    """The intake lies behind the lip, so the sections go back and forth: a STACK."""
    e = [ellipse(r) for r in rings]
    out = ["{", '    string g = AddGeom("STACK", "");', '    SetGeomName(g, "%s");' % name,
           '    SetParmVal(g, "Sym_Planar_Flag", "Sym", %d);' % (2 if mirrored else 0)]
    out += ['    SetParmVal(g, "%s_Rel_Location", "XForm", %.7f);' % p for p in zip("XYZ", (e[0][0], e[0][3], e[0][4]))]
    out += ["    while (GetNumXSec(GetXSecSurf(g, 0)) > 2) CutXSec(g, 1);",
            "    for (int i = 0; i < %d; i++) InsertXSec(g, 0, XS_ELLIPSE);" % (len(e) - 2), "    string s = GetXSecSurf(g, 0);"]
    for i, (x, w, h, y, z) in enumerate(e):
        out += ["    ChangeXSecShape(s, %d, XS_ELLIPSE);" % i, "    { string x = GetXSec(s, %d);" % i]
        if i:
            out += ['      SetParmVal(GetXSecParm(x, "%s"), %.7f);' % p for p in (("XDelta", x - e[i - 1][0]), ("YDelta", y - e[i - 1][3]), ("ZDelta", z - e[i - 1][4]))]
        out += ['      SetParmVal(GetXSecParm(x, "Ellipse_Width"), %.7f); SetParmVal(GetXSecParm(x, "Ellipse_Height"), %.7f);' % (w, h),
                "      ResetXSecSkinParms(x); SetXSecContinuity(x, 0);" + (' SetParmVal(GetXSecParm(x, "SectTess_U"), 3); }' if i else " }")]
    out += ['    SetParmVal(g, "%s", "EndCap", 1);' % p for p in ("CapUMinOption", "CapUMaxOption")]        # flat ends
    return out + ["    Update();", "}"]


def lifting(name, rings, nose, mirrored, vertical):
    out = ["{", '    string g = AddGeom("WING", "");', '    SetGeomName(g, "%s");' % name,
           '    SetParmVal(g, "Sym_Planar_Flag", "Sym", %d);' % (2 if mirrored else 0),
           "    for (int i = 0; i < %d; i++) InsertXSec(g, 1, XS_FILE_AIRFOIL);" % (len(rings) - 2), "    string s = GetXSecSurf(g, 0);"]
    if vertical:
        rings = [[(x, z, -y) for x, y, z in r] for r in rings]
    data = [sections(r, nose) for r in rings]
    x0, y0, z0 = data[0][0]
    if vertical:
        out += ['    SetParmVal(g, "X_Rel_Rotation", "XForm", 90.0);']
        y0, z0 = -z0, y0
    out += ['    SetParmVal(g, "%s_Rel_Location", "XForm", %.7f);' % p for p in zip("XYZ", (x0, y0, z0))]
    for i, (le, chord, angle, upper, lower) in enumerate(data):
        out += ["    ChangeXSecShape(s, %d, XS_FILE_AIRFOIL);" % i] + array("u%d" % i, upper) + array("l%d" % i, lower)
        out.append("    SetAirfoilPnts(GetXSec(s, %d), u%d, l%d);" % (i, i, i))
    out.append("    Update();")
    for i in range(1, len(data)):
        (a, ca, _, _, _), (b, cb, tb, _, _) = data[i - 1], data[i]
        dy, dz = b[1] - a[1], b[2] - a[2]
        values = (("Root_Chord", ca), ("Tip_Chord", cb), ("Span", math.hypot(dy, dz)), ("Sweep_Location", 0.0), ("Sweep", math.degrees(math.atan2(b[0] - a[0], math.hypot(dy, dz)))),
                  ("Dihedral", math.degrees(math.atan2(dz, dy))), ("Twist_Location", 0.0), ("Twist", tb))
        out += ['    SetParmVal(g, "%s", "XSec_%d", %.7f);' % (n, i, v) for n, v in values] + ["    Update();"]
    out += ['    SetParmVal(g, "Twist_Location", "XSec_0", 0.0);', '    SetParmVal(g, "Twist", "XSec_0", %.7f);' % data[0][2]]
    return out + ["    Update();", "}"]


def files(aircraft, size):
    out = ["// " + line for line in aircraft.about]
    out += ["// Run it in OpenVSP (File, Run Script) or with: vspscript -script aircraft.vspscript     It writes aircraft.vsp3 into the current folder.",
            "void main()", "{", "ClearVSPModel();"]
    for s in aircraft.solids:
        if s.pair == "left":                                                      # OpenVSP mirrors the right one
            continue
        name, right = s.name.removesuffix("_right"), s.pair == "right"
        if s.kind in ("fuselage", "nacelle"):
            out += (nacelle if s.kind == "nacelle" else body)(name, s.rings, right)
            continue
        half = [r for r in s.rings if sum(p[1] for p in r) / len(r) > -1e-6]
        both = len(half) < len(s.rings)
        width, height = (max(p[k] for r in half for p in r) - min(p[k] for r in half for p in r) for k in (1, 2))
        out += lifting(name, half, s.seams[1], right or both, not right and not both and 2 * width < height)
    out += ["Update();", 'WriteVSPFile("aircraft.vsp3", SET_ALL);',
            "while (GetNumTotalErrors() > 0) { ErrorObj e = PopLastError(); Print(e.GetErrorString()); }", "}"]
    return {"aircraft.vspscript": "\n".join(out) + "\n"}
