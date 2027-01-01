"""The light viewer, `aerotess view`: it writes one self-contained HTML page with the results of one run.

    aerotess view RESULTS_DIR [--out FILE.html] [--title TEXT] [--note TEXT] [--no-open]
    python -m aerotess.view RESULTS_DIR …            the same

The page holds a 3D view (WebGL, own code), a three-view drawing, the main dimensions and results, and the
payload-range diagram. Python standard library only; the page loads nothing from anywhere.

Chain: read_results (files, refusals) -> load_geometry (CPACS file to rings of points) -> drawing/diagram/tables
(SVG and HTML text) -> build_page. Units are metres unless a name says otherwise.
"""
import argparse
import base64
import dataclasses
import hashlib
import html
import json
import math
import os
import pathlib
import re
import sys
import webbrowser
import xml.etree.ElementTree as ET

CPACS_FILE, RESULT_FILE, ERROR_FILE = "toolOutput_cpacs3.xml", "aerotess.m", "ResultOnError.m"
OLD_RESULT_FILE = "VAMPzero.m"                        # the name in results of 0.1; still read
RANGE_FILE, SUMMARY_FILE = "PRpoints.csv", "run_summary.json"
DEFAULT_OUT = "aerotess_view.html"
FAR = 0.05                                            # m: a wing in the file that stands farther from its place is worth a sentence
MARKER = '<meta name="generator" content="AeroTESS result viewer">'    # a page of ours: may be replaced
MAX_INPUT, MAX_PAGE = 50_000_000, 3_000_000                             # bytes
MAX_COORD, MAX_SECTIONS, MAX_POINTS = 500.0, 400, 1000                  # m, per component, per profile


class ViewError(Exception):
    """The page cannot be written; the text tells the user why and what to do."""


# ---------------------------------------------------------------------------------------------------- text and numbers
def clean(text, limit=90):
    """Text of the input made harmless for a terminal and a page: printable characters only, limited length."""
    text = "".join(c if c.isprintable() else " " for c in str(text)).strip()
    return text if len(text) <= limit else text[:limit - 1] + "\u2026"


def esc(text, limit=90):
    return html.escape(clean(text, limit), quote=True)


def script_json(data):
    """JSON that cannot leave a <script> element."""
    out = json.dumps(data, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return out.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def number(text, what, limit=1e4):
    try:
        value = float(text)
    except (TypeError, ValueError):
        raise ViewError("%s is not a number: %s" % (what, clean(text, 40))) from None
    if not math.isfinite(value) or abs(value) > limit:
        raise ViewError("%s has an impossible value: %s" % (what, clean(text, 40)))
    return value


def fmt(value, digits=0):
    """Point for decimals, narrow no-break space between thousands: a comma means decimals in many languages."""
    out = "{:,.{}f}".format(value, digits)
    return out.replace("-", "\u2212" if out.strip("-0.,") else "").replace(",", "\u202f")


# ------------------------------------------------------------------------------------------------------------ geometry
@dataclasses.dataclass
class Component:
    uid: str
    label: str              # plain name for the page (not escaped)
    kind: str               # fuselage, wing, tail, strut, nacelle: colour and shading
    mirrored: bool          # the file gives one side, symmetry x-z-plane
    strips: list            # chains of rings; a ring is a cyclic list of (x, y, z); all rings of a strip are equally long
    span: float = 0.0       # m; mirrored: twice the largest |y|, otherwise the larger extent in y or z
    volume: float = 0.0     # m3, one side, closed by flat ends

    def points(self):
        return [p for strip in self.strips for ring in strip for p in ring]

    def box(self):
        pts = self.points()
        lo, hi = [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]
        if self.mirrored:
            lo[1] = -max(-lo[1], hi[1])
            hi[1] = -lo[1]
        return lo, hi


KNOWN = {"fuselage": ("Fuselage", "fuselage"), "wing": ("Wing", "wing"), "htp": ("Tailplane", "tail"),
         "vtp": ("Fin", "tail"), "strut": ("Struts", "strut")}
# Schematic nacelle: x/length, r/diameter. The largest radius is 0.5, so the outline has exactly the given size.
NACELLE = ((.16, 0), (.16, .37), (.03, .395), (0, .425), (.02, .455), (.08, .48), (.25, .5), (.5, .495), (.75, .45),
           (1, .36), (1, 0))


def read_xml(path):
    """Root element. Only plain UTF-8/ASCII/Latin-1 files without DOCTYPE or ENTITY are parsed at all."""
    data = read_bytes(path)
    declared = re.match(rb"(?:\xef\xbb\xbf)?\s*<\?xml[^>]*?encoding\s*=\s*[\"']([^\"']*)", data)
    if b"\x00" in data or declared and declared[1].lower() not in (b"utf-8", b"us-ascii", b"ascii", b"iso-8859-1"):
        raise ViewError("%s is refused: only UTF-8 text is accepted" % path.name)
    if re.search(rb"<!\s*(DOCTYPE|ENTITY)", data, re.I):
        raise ViewError("%s is refused: it has a DOCTYPE or ENTITY declaration" % path.name)
    try:
        return ET.fromstring(data)
    except ET.ParseError as error:
        raise ViewError("%s is not a valid XML file (%s)" % (path.name, clean(error))) from None


def read_bytes(path):
    try:
        if path.stat().st_size > MAX_INPUT:
            raise ViewError("%s is too large (more than %d MB)" % (path.name, MAX_INPUT // 1_000_000))
        return path.read_bytes()
    except OSError as error:
        raise ViewError("cannot read %s: %s" % (path.name, error.strerror)) from None


def transform(points, element):
    """CPACS transformation: scaling, then rotation Rx.Ry.Rz (angles in degrees), then translation."""
    def triple(tag, default):
        return [number(element.findtext("transformation/%s/%s" % (tag, k)) or default, tag) for k in "xyz"]
    (ax, ay, az), scale, shift = triple("rotation", 0.0), triple("scaling", 1.0), triple("translation", 0.0)
    (sx, cx), (sy, cy), (sz, cz) = [(math.sin(math.radians(a)), math.cos(math.radians(a))) for a in (ax, ay, az)]
    out = []
    for p in points:
        x, y, z = p[0] * scale[0], p[1] * scale[1], p[2] * scale[2]
        x, y = cz * x - sz * y, sz * x + cz * y
        x, z = cy * x + sy * z, cy * z - sy * x
        y, z = cx * y - sx * z, sx * y + cx * z
        out.append((x + shift[0], y + shift[1], z + shift[2]))
    return out


def section_origins(component):
    """{section uID: origin} from the positionings, following fromSectionUID."""
    steps = {p.findtext("toSectionUID"): p for p in component.findall("positionings/positioning")}
    done = {}

    def origin(uid, seen=()):
        if uid in seen or len(seen) > MAX_SECTIONS:
            raise ViewError("the positionings of %s form a loop" % clean(component.get("uID"), 40))
        if uid not in done:
            step = steps.get(uid)
            if step is None:
                return 0.0, 0.0, 0.0
            length, sweep, dihedral = (number(step.findtext(k), k)
                                       for k in ("length", "sweepAngle", "dihedralAngle"))
            sweep, dihedral = math.radians(sweep), math.radians(dihedral)
            start = step.findtext("fromSectionUID")
            x, y, z = origin(start, seen + (uid,)) if start else (0.0, 0.0, 0.0)
            done[uid] = (x + length * math.sin(sweep), y + length * math.cos(sweep) * math.cos(dihedral),
                         z + length * math.cos(sweep) * math.sin(dihedral))
        return done[uid]
    return {s.get("uID"): origin(s.get("uID")) for s in component.findall("sections/section")}


def read_profiles(root):
    profiles = {}
    for p in root.iter():
        if p.tag in ("wingAirfoil", "fuselageProfile"):
            name = "profile " + clean(p.get("uID"), 40)
            axes = [[number(v, name) for v in (p.findtext("pointList/" + k) or "").split(";") if v.strip()] for k in "xyz"]
            if not 3 <= len(axes[0]) <= MAX_POINTS or len({len(a) for a in axes}) != 1:
                raise ViewError("%s has no usable list of points" % name)
            profiles[p.get("uID")] = list(zip(*axes))
    return profiles


def equal_length(profiles):
    """The same number of points for all profiles of a component: each one also gets the stations of the others
    (relative arc length, for airfoils on each side of the leading edge). The polygons themselves do not change."""
    if len({len(p) for p in profiles}) == 1:
        return profiles
    params = []
    for p in profiles:
        nose = min(range(len(p)), key=lambda i: p[i][0])
        cuts = [0, nose, len(p) - 1] if 0 < nose < len(p) - 1 else [0, len(p) - 1]
        t = [0.0]
        for side, (a, b) in enumerate(zip(cuts, cuts[1:])):
            steps = [math.dist(p[i], p[i + 1]) for i in range(a, b)]
            total, run = sum(steps) or 1.0, 0.0
            for s in steps:
                run += s
                t.append(side + run / total)
        params.append([v / (len(cuts) - 1) for v in t])
    stations = sorted({round(v, 6) for t in params for v in t})
    out = []
    for p, t in zip(profiles, params):
        ring, i = [], 0
        for s in stations:
            while i < len(t) - 2 and s > t[i + 1]:
                i += 1
            q = min(max((s - t[i]) / ((t[i + 1] - t[i]) or 1.0), 0.0), 1.0)
            ring.append(tuple(a + q * (b - a) for a, b in zip(p[i], p[i + 1])))
        out.append(ring)
    return out


def is_mirrored(element):
    symmetry = element.get("symmetry") or "none"
    if symmetry not in ("none", "x-z-plane"):
        raise ViewError("symmetry %s is not supported" % clean(symmetry, 40))
    return symmetry == "x-z-plane"


def read_component(element, profiles):
    uid = element.get("uID") or ""
    name = "component " + clean(uid, 40)
    if element.find("transformation/translation[@refType='absLocal']") is not None:
        raise ViewError("%s is placed relative to its parent; this is not supported" % name)
    places = []                                                       # (element uID, element, section, profile)
    for section in element.findall("sections/section"):
        for e in section.findall("elements/element"):
            profile = e.findtext("airfoilUID") or e.findtext("profileUID")
            if profile not in profiles:
                raise ViewError("%s uses a profile that is not in the file: %s" % (name, clean(profile, 40)))
            places.append((e.get("uID"), e, section, profile))
    if not 2 <= len(places) <= MAX_SECTIONS:
        raise ViewError("%s has %d sections; between 2 and %d are needed" % (name, len(places), MAX_SECTIONS))
    used = sorted({p[3] for p in places})
    shapes = dict(zip(used, equal_length([profiles[u] for u in used])))
    if all(math.dist(s[0], s[-1]) < 1e-9 for s in shapes.values()):
        shapes = {u: s[:-1] for u, s in shapes.items()}               # the last point repeats the first one
    origins, rings = section_origins(element), {}
    for key, e, section, profile in places:
        dx, dy, dz = origins[section.get("uID")]
        ring = transform(transform(shapes[profile], e), section)
        rings[key] = transform([(x + dx, y + dy, z + dz) for x, y, z in ring], element)
    strips, last = [], None
    for segment in element.findall("segments/segment"):
        a, b = segment.findtext("fromElementUID"), segment.findtext("toElementUID")
        if a not in rings or b not in rings:
            raise ViewError("%s: a segment names a section that is not in the file" % name)
        if a != last or not strips:
            strips.append([rings[a]])
        strips[-1].append(rings[b])
        last = b
    if not strips:
        raise ViewError("%s has no segments" % name)
    kind = "fuselage" if element.tag == "fuselage" else "wing"
    label, kind = KNOWN.get(uid, (clean(uid, 40) or element.tag, kind))
    return measure(Component(uid, label, kind, is_mirrored(element), strips))


def read_nacelle(root):
    """The engine of the file. Its position is the centre of the front face: xEngine is documented as the engine inlet
    and is 0.66 engine lengths ahead of the turbine; zEngine and yEngine are reckoned to the engine axis."""
    engine = root.find("vehicles/aircraft/model/engines/engine")
    size = root.find("vehicles/engines/engine/geometry")
    if engine is None or size is None:
        return None
    x, y, z = transform([(0.0, 0.0, 0.0)], engine)[0]
    length, diameter = (number(size.findtext(k), "engine " + k, 30.0) for k in ("length", "diameter"))
    if min(length, diameter) < 0.05:
        raise ViewError("the engine has no usable size")
    turn = [2 * math.pi * i / 48 for i in range(48)]
    rings = [[(x + a * length, y + r * diameter * math.cos(t), z + r * diameter * math.sin(t)) for t in turn]
             for a, r in NACELLE]
    return measure(Component("engine", "Nacelles (schematic)", "nacelle", is_mirrored(engine) and abs(y) > 1e-3, [rings]))


def det(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


def measure(c):
    """Span and enclosed volume (divergence theorem, flat ends) of the unrounded shape."""
    for p in c.points():
        if not all(abs(v) <= MAX_COORD for v in p):                    # false for NaN as well
            raise ViewError("component %s is larger than %d m" % (clean(c.uid, 40), MAX_COORD))
    lo, hi = c.box()
    if max(b - a for a, b in zip(lo, hi)) < 0.05:
        raise ViewError("component %s has no size" % clean(c.uid, 40))
    c.span = hi[1] - lo[1] if c.mirrored else max(hi[1] - lo[1], hi[2] - lo[2])
    six = 0.0
    for strip in c.strips:
        part = 0.0
        for a, b in zip(strip, strip[1:]):
            for i in range(len(a)):
                p, q, r, s = a[i - 1], a[i], b[i], b[i - 1]
                part += det(p, q, r) + det(p, r, s)
        for ring, sign in ((strip[0], 1), (strip[-1], -1)):
            centre = [sum(p[k] for p in ring) / len(ring) for k in range(3)]
            part += sign * sum(det(centre, ring[i], ring[i - 1]) for i in range(len(ring)))
        six += abs(part)
    c.volume = six / 6
    return c


def load_geometry(xml_path):
    """All parts of a CPACS 3 file written by AeroTESS, as a list of Component (the nacelle last, if there is one)."""
    root = read_xml(pathlib.Path(xml_path))
    model = root.find("vehicles/aircraft/model")
    if model is None:
        raise ViewError("the CPACS file has no aircraft model")
    profiles = read_profiles(root)
    parts = [read_component(e, profiles) for e in model.findall("fuselages/fuselage") + model.findall("wings/wing")]
    if not parts or len(parts) > 40:
        raise ViewError("the CPACS file has no usable fuselage or wing")
    nacelle = read_nacelle(root)
    return parts + ([nacelle] if nacelle else [])


# -------------------------------------------------------------------------------------------------------- result files
def read_results(folder):
    """(values of aerotess.m, names set by the input, points of PRpoints.csv or None, version and edition or None);
    refuses unusable folders."""
    folder = pathlib.Path(folder)
    if not folder.is_dir():
        raise ViewError("no such folder: %s. Give the output folder of a finished run (aerotess run ... --out FOLDER)."
                        % clean(folder, 300))
    summary = {}
    if (folder / SUMMARY_FILE).is_file():
        try:
            summary = json.loads(read_bytes(folder / SUMMARY_FILE).decode("utf-8"))
        except (ValueError, RecursionError):
            raise ViewError("%s is damaged; run the case again" % SUMMARY_FILE) from None
        summary = summary if isinstance(summary, dict) else {}
    code = summary.get("exit_code", 0)
    if (folder / ERROR_FILE).is_file() or code == 3:
        raise ViewError("the design in this folder did not converge, so there is no aircraft to show. Change the input "
                        "(for example range, thrust, field length or wing area) and run it again.")
    if code != 0:
        raise ViewError("the run in this folder ended with exit code %s, so its results are not shown. Read its log, "
                        "correct the input and run it again." % clean(code, 20))
    result_file = RESULT_FILE
    if not (folder / RESULT_FILE).is_file() and (folder / OLD_RESULT_FILE).is_file():
        result_file = OLD_RESULT_FILE
    cpacs = summary.get("cpacs3")
    if not (folder / CPACS_FILE).is_file() and isinstance(cpacs, dict) and "wing.LoD" in str(cpacs.get("reason")):
        raise ViewError("this run has no shape to show: %s." % clean(cpacs["reason"], 300))
    for name in (CPACS_FILE, result_file):
        if not (folder / name).is_file():
            raise ViewError("%s is missing in this folder. Give the output folder of a finished run; if the run was made "
                            "with --no-cpacs3, run it again without that option." % name)
    values = {}
    for line in read_bytes(folder / result_file).decode("utf-8", "replace").split("\n"):
        found = re.fullmatch(r"\s*(\w+\.\w+)\s*=\s*(.*?)\s*;?\s*", line)
        if found:                                                      # a later line replaces an earlier one, as in MATLAB
            values[found[1]] = found[2].strip("'")
    given = summary.get("toolspecific_inputs")
    inputs = {str(i.get("target")) for i in (given if isinstance(given, list) else ())
              if isinstance(i, dict) and "setValueFix" in str(i.get("actions"))
              and i.get("status") in (None, "", "fix")}               # any other status: the model computes the value again
    return values, inputs, read_range_points(folder / RANGE_FILE), version_of(summary)


def version_of(summary):
    """Version and edition of the run, or None if the summary does not say it."""
    version, edition = summary.get("aerotess"), summary.get("edition")
    if not version:
        return None
    return clean(version, 30) + (", edition %s" % clean(edition, 30) if edition in ("legacy", "corrected") else "")


def read_range_points(path):
    """[(range in km, payload in kg)] of the four corners, in the order of the file."""
    if not path.is_file():
        return None
    lines = read_bytes(path).decode("latin-1").split("\n")
    cells = [number(v, RANGE_FILE, 1e6) for v in (lines[1] if len(lines) > 1 else "").strip().split(";") if v]
    if len(cells) != 8 or min(cells) < 0 or max(cells[::2]) <= 0 or max(cells[1::2]) <= 0:
        raise ViewError("%s does not hold four usable points" % RANGE_FILE)
    return list(zip(cells[::2], cells[1::2]))


# ------------------------------------------------------------------------------------------------- three-view drawing
def hull(points):
    """Convex hull, always the same way round (so that overlapping hulls add up under the nonzero fill rule)."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    out = []
    for run in (pts, pts[::-1]):
        part = []
        for p in run:
            while len(part) > 1 and ((part[-1][0] - part[-2][0]) * (p[1] - part[-2][1])
                                     - (part[-1][1] - part[-2][1]) * (p[0] - part[-2][0])) <= 0:
                part.pop()
            part.append(p)
        out += part[:-1]
    return out


def inside(poly, p):
    return all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-3 for a, b in zip(poly, poly[1:] + poly[:1]))


def silhouette(pairs, project):
    """Outline of ruled segments as overlapping hulls, one per segment; hulls inside a larger one are left out."""
    hulls = [hull([tuple(round(v, 3) for v in project(p)) for ring in pair for p in ring]) for pair in pairs]
    hulls = [h for h in hulls if len(h) > 2]
    if len(hulls) > 8:
        def size(h):
            return -abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(h, h[1:] + h[:1])))
        kept = []
        for h in sorted(hulls, key=size):
            if not any(all(inside(k, p) for p in h) for k in kept):
                kept.append(h)
        hulls = kept
    return hulls


def mirror(pairs):
    return [tuple([(x, -y, z) for x, y, z in ring] for ring in pair) for pair in pairs]


def half_width(body, x, z):
    """Half width of the fuselage at (x, z), its sections taken as ellipses; 0 outside."""
    for a, b in body:
        x0, x1 = a[0][0], b[0][0]
        if x0 <= x <= x1 and x1 > x0:
            q = (x - x0) / (x1 - x0)
            w, lo, hi = [(1 - q) * f(p[k] for p in a) + q * f(p[k] for p in b) for f, k in ((max, 1), (min, 2), (max, 2))]
            t = (z - (lo + hi) / 2) / ((hi - lo) / 2 or 1)
            return w * math.sqrt(1 - t * t) if abs(t) < 1 else 0.0
    return 0.0


def trim(pairs, body):
    """The part of a wing outside the fuselage (first segment only), for the side view."""
    (a, b), rest = pairs[0], pairs[1:]
    n = len(a)
    y0, y1 = sum(p[1] for p in a) / n, sum(p[1] for p in b) / n
    w = half_width(body, sum(p[0] for p in a) / n, sum(p[2] for p in a) / n)
    if not y0 < w < y1:
        return pairs
    q = (w - y0) / (y1 - y0)
    return [([tuple(u + q * (v - u) for u, v in zip(p, r)) for p, r in zip(a, b)], b)] + rest


def view_layers(parts):
    """{view: [(kind, hulls)]} from back to front. Top: seen from above, side: from the left, front: from the front;
    image coordinates are metres, right and up."""
    pairs = {id(c): [p for s in c.strips for p in zip(s, s[1:])] for c in parts}
    body = [p for c in parts if c.kind == "fuselage" for p in pairs[id(c)]]
    engine_y = max([sum(p[1] for p in c.points()) / len(c.points()) for c in parts if c.kind == "nacelle"], default=0.0)
    layers = {"top": [], "side": [], "front": []}
    for c in parts:
        own = pairs[id(c)]
        both = own + mirror(own) if c.mirrored else own
        pts = c.points()
        # Top: what crosses the fuselage is over or under it according to its height in the plane of symmetry.
        centre = [p for p in pts if abs(p[1]) < 0.1]
        if c.kind == "fuselage":
            depth = (1, 0.0)
        elif not centre:
            depth = (0, min(p[2] for p in pts))
        else:
            high = max(centre, key=lambda p: p[2])
            roof = max((p[2] for a, b in body if a[0][0] <= high[0] <= b[0][0] for p in a), default=-1e9)
            depth = (2 if high[2] > roof else 0, high[2])
        layers["top"].append((depth, c.kind, silhouette(both, lambda p: (p[0], p[1]))))
        layers["front"].append((-min(p[0] for p in pts), c.kind, silhouette(both, lambda p: (-p[1], p[2]))))
        # Side: only the near half of mirrored parts; the wing outboard of the engine is in front of the nacelle.
        groups = [own]
        if c.mirrored and c.kind != "nacelle":
            own = trim(own, body)
            groups = [[p for p in own if p[0][0][1] < engine_y], [p for p in own if p[0][0][1] >= engine_y]]
        for group in groups:
            if group:
                near = sum(p[1] for pair in group for ring in pair for p in ring) / sum(len(r) for g in group for r in g)
                layers["side"].append((near if c.mirrored else -1.0 if c.kind == "fuselage" else -2.0, c.kind,
                                       silhouette(group, lambda p: (p[0], p[2]))))
    return {k: [(kind, hulls) for _, kind, hulls in sorted(v, key=lambda item: item[0])] for k, v in layers.items()}


def svg_path(hulls, place):
    def point(p):
        return " ".join("%g" % round(v, 1) for v in place(p))
    return "".join("M" + "L".join(point(p) for p in h) + "Z" for h in hulls)


def svg_text(x, y, text, cls="", anchor="middle"):
    return '<text x="%.1f" y="%.1f" text-anchor="%s"%s>%s</text>' % (x, y, anchor, ' class="%s"' % cls if cls else "", text)


def svg_dimension(x0, y0, x1, y1, text, ext=()):
    """A dimension line with end ticks, its text in the middle (vertical lines: turned text on the left)."""
    out = ['<path class="ext" d="%s"/>' % "".join("M%.1f %.1fL%.1f %.1f" % e for e in ext)] if ext else []
    tick = "M%.1f %.1fl8 -8" * 2 % (x0 - 4, y0 + 4, x1 - 4, y1 + 4)
    out.append('<path class="dim" d="M%.1f %.1fL%.1f %.1f%s"/>' % (x0, y0, x1, y1, tick))
    if abs(x1 - x0) > abs(y1 - y0):
        out.append(svg_text((x0 + x1) / 2, y0 - 7, text))
    elif text:
        x, y = x0 - 7, (y0 + y1) / 2
        out.append('<text x="%.1f" y="%.1f" text-anchor="middle" transform="rotate(-90 %.1f %.1f)">%s</text>' % (x, y, x, y, text))
    return "".join(out)


def drawing(parts):
    """The three views to one scale as SVG text; 1000 units wide."""
    boxes = [c.box() for c in parts]
    lo = [min(b[0][k] for b in boxes) for k in range(3)]
    hi = [max(b[1][k] for b in boxes) for k in range(3)]
    length, width, height = (b - a for a, b in zip(lo, hi))
    left, gap, right, top = 20.0, 150.0, 70.0, 20.0
    k = (1000 - left - gap - right) / (length + width)                 # units per metre
    side_x, front_x = left - lo[0] * k, left + length * k + gap + width * k / 2
    top_y = top + width * k / 2
    base = top + width * k + 60 + hi[2] * k                            # z = 0 in the side and front views
    foot = base - lo[2] * k
    total = foot + 95
    places = {"top": lambda p: (side_x + p[0] * k, top_y - p[1] * k), "side": lambda p: (side_x + p[0] * k, base - p[1] * k),
              "front": lambda p: (front_x + p[0] * k, base - p[1] * k)}
    out = ['<svg class="draw" viewBox="0 0 1000 %.0f" role="img" aria-label="Three-view drawing: top, side and front view '
           'to the same scale">' % total]
    for view, layers in view_layers(parts).items():
        out += ['<path class="s-%s" d="%s"/>' % (kind, svg_path(hulls, places[view])) for kind, hulls in layers]
    by = {c.uid: c for c in parts}
    tail_x = side_x + hi[0] * k
    if "wing" in by:                                                   # spans, right of the top view
        half, tip = by["wing"].span * k / 2, side_x + max(p[0] for p in by["wing"].points()) * k
        out.append(svg_dimension(tail_x + 80, top_y - half, tail_x + 80, top_y + half, "span %s m" % fmt(by["wing"].span, 2),
                                 [(tip, top_y - half, tail_x + 86, top_y - half), (tip, top_y + half, tail_x + 86, top_y + half)]))
    if "htp" in by:
        half, tip = by["htp"].span * k / 2, side_x + max(p[0] for p in by["htp"].points()) * k
        out.append(svg_dimension(tail_x + 32, top_y - half, tail_x + 32, top_y + half, "%s m" % fmt(by["htp"].span, 2),
                                 [(tip, top_y - half, tail_x + 38, top_y - half), (tip, top_y + half, tail_x + 38, top_y + half)]))
    y = foot + 40
    out.append(svg_dimension(side_x + lo[0] * k, y, tail_x, y, "length %s m" % fmt(length, 2),
                             [(side_x + lo[0] * k, base, side_x + lo[0] * k, y + 6), (tail_x, base, tail_x, y + 6)]))
    x = front_x + width * k / 2 + 50
    out.append(svg_text(x + 6, base - hi[2] * k - 12, "height %s m" % fmt(height, 2), "", "end"))
    out.append(svg_dimension(x, base - hi[2] * k, x, foot, "",
                             [(front_x, base - hi[2] * k, x + 6, base - hi[2] * k), (front_x, foot, x + 6, foot)]))
    bar_x, bar_y = front_x - 5 * k, foot + 40                          # scale bar: 10 m in two halves
    out.append('<path class="bar" d="M%.1f %.1fh%.1fv6h%.1fz"/><path class="ext" d="M%.1f %.1fh%.1fv6h%.1fz"/>'
               % (bar_x, bar_y, 5 * k, -5 * k, bar_x, bar_y, 10 * k, -10 * k))
    out.append(svg_text(bar_x + 5 * k, bar_y - 7, "10 m"))
    for x, y, text in ((side_x + (lo[0] + length / 2) * k, foot + 85, "Top view (above) and side view"),
                       (front_x, foot + 85, "Front view")):
        out.append(svg_text(x, y, text, "cap"))
    return "".join(out) + "</svg>"


# ----------------------------------------------------------------------------------------------- payload-range diagram
def ticks(top):
    """A round step that gives at most six intervals, and the axis end."""
    step = 10 ** math.floor(math.log10(top))
    step = next(s for s in (step / 10 * m for m in (1, 2, 2.5, 5, 10, 20, 50)) if top / s <= 6)
    count = math.ceil(top / step - 1e-9)
    return [i * step for i in range(count + 1)]


def range_diagram(points, design_km):
    x0, x1, y0, y1 = 78.0, 690.0, 330.0, 34.0
    xs, ys = ticks(max([p[0] for p in points] + [design_km or 0]) * 1.04), ticks(max(p[1] for p in points) * 1.15)

    def at(p):
        return x0 + p[0] / xs[-1] * (x1 - x0), y0 - p[1] / ys[-1] * (y0 - y1)
    out = ['<svg class="chart" viewBox="0 0 720 392" role="img" aria-label="Payload-range diagram; the table below holds the '
           'same points">']
    grid = "".join("M%.1f %.1fH%.1f" % (x0, at((0, v))[1], x1) for v in ys)
    out.append('<path class="grid" d="%s"/><path class="axis" d="M%.1f %.1fV%.1fH%.1f"/>' % (grid, x0, y1, y0, x1))
    out += [svg_text(x0 - 8, at((0, v))[1] + 5, fmt(v), "", "end") for v in ys]
    out += [svg_text(at((v, 0))[0], y0 + 21, fmt(v)) for v in xs]
    out += [svg_text((x0 + x1) / 2, y0 + 48, "Range (km)", "cap"), svg_text(x0 - 60, y1 - 14, "Payload (kg)", "cap", "start")]
    path = "L".join("%.1f %.1f" % at(p) for p in points)
    out.append('<path class="area" d="M%sL%.1f %.1fZ"/>' % (path, x0, y0))
    if design_km:
        x = at((design_km, 0))[0]
        out.append('<path class="mark" d="M%.1f %.1fV%.1f"/>' % (x, y0, y1))
        side = 1 if x < 330 else -1
        out.append(svg_text(x + 7 * side, y1 + 14, "design range %s km" % fmt(design_km), "", "start" if side > 0 else "end"))
    out.append('<path class="line" d="M%s"/>' % path)
    for name, p in zip("0ABC", points):
        x, y = at(p)
        out.append('<circle class="dot" cx="%.1f" cy="%.1f" r="5"><title>%s: %s km, %s kg</title></circle>'
                   % (x, y, name, fmt(p[0]), fmt(p[1])))
        dx, dy = {"0": (12, -10), "A": (-12, 23), "B": (14, -8), "C": (12, -10)}[name]
        out.append(svg_text(x + dx, y + dy, name, "corner"))
    return "".join(out) + "</svg>"


# -------------------------------------------------------------------------------------------------------------- tables
# (parameter, plain name, factor, digits, unit). Names, units and meanings: class docstrings and unit= in
# aerotess/core/AircraftTypes/Conventional. A missing parameter is left out.
RESULTS = (
    ("aircraft.mTOM", "Take-off mass (maximum)", 1, 0, "kg"),
    ("aircraft.oEM", "Operating empty mass", 1, 0, "kg"),
    ("payload.mPayload", "Payload (passengers, luggage, cargo)", 1, 0, "kg"),
    ("payload.paxSeats", "Seats", 1, 0, ""),
    ("fuel.mFM", "Mission fuel, with reserves", 1, 0, "kg"),
    ("fuel.mFuelMAX", "Fuel that fits in the tanks", 1, 0, "kg"),
    ("aircraft.desRange", "Design range", 1e-3, 0, "km"),
    ("aircraft.machCR", "Cruise Mach number", 1, 3, ""),
    ("aircraft.altCR", "Initial cruise altitude", 1, 0, "m"),
    ("aircraft.loDCR", "Lift-to-drag ratio in cruise", 1, 2, ""),
    ("engine.nEngine", "Number of engines", 1, 0, ""),
    ("engine.thrustTO", "Take-off thrust per engine, at the airport conditions", 1e-3, 1, "kN"),
    ("aircraft.twTO", "Thrust-to-weight ratio at take-off, all engines", 1, 3, ""),
    ("aircraft.wsTO", "Wing loading at take-off", 1, 0, "kg/m\u00b2"),
    ("aircraft.sTOFL", "Take-off field length, at the airport conditions", 1, 0, "m"),
    ("aircraft.sLFL", "Landing field length", 1, 0, "m"),
    ("aircraft.vAPPR", "Approach speed", 1, 0, "km/h"),
    ("aircraft.DOC", "Direct operating cost per flight hour", 1, 0, "EUR/h"),
)
DIMENSIONS = (
    ("fuselage.lfus", "Fuselage length", 1, 2, "m"),
    ("fuselage.dfus", "Fuselage diameter", 1, 2, "m"),
    ("wing.span", "Wing span", 1, 2, "m"),
    ("wing.refArea", "Wing area (reference)", 1, 1, "m\u00b2"),
    ("wing.aspectRatio", "Wing aspect ratio", 1, 2, ""),
    ("wing.phi25", "Wing sweep at 25 % of the chord", 1, 1, "\u00b0"),
    ("strut.span", "Strut length, root to tip", 1, 2, "m"),
    ("htp.span", "Tailplane span", 1, 2, "m"),
    ("htp.refArea", "Tailplane area (reference)", 1, 1, "m\u00b2"),
    ("vtp.span", "Fin height, root to tip", 1, 2, "m"),
    ("vtp.refArea", "Fin area (reference)", 1, 1, "m\u00b2"),
    ("engine.lEngine", "Engine length, with nacelle", 1, 2, "m"),
    ("engine.dEngine", "Engine diameter, with nacelle", 1, 2, "m"),
)


def value_of(values, key):
    """A finite number, or None if the run did not write this parameter."""
    return number(values[key], "%s in %s" % (key, RESULT_FILE), 1e12) if key in values else None


def row(name, value, unit, source):
    return ('<tr><th scope="row">%s</th><td class="n">%s</td><td><code>%s</code></td></tr>'
            % (name, value + (" " + unit if unit else ""), source))


def table(caption, rows):
    return ('<table><caption>%s</caption><thead><tr><th scope="col">Quantity</th><th scope="col" class="n">Value</th>'
            '<th scope="col">Parameter</th></tr></thead><tbody>%s</tbody></table>' % (caption, "".join(rows)))


def result_rows(values, inputs, spec):
    rows = []
    for key, name, factor, digits, unit in spec:
        value = value_of(values, key)
        if value is not None and not (key == "strut.span" and value == 0):          # no strut in this design
            name += ' <span class="in">input</span>' if key in inputs else ""
            rows.append(row(name, fmt(value * factor, digits), unit, key))
    return rows


def checks(values, parts):
    """Sentences about the consistency of the run, as HTML text."""
    out = []
    mass = [value_of(values, k) for k in ("aircraft.oEM", "payload.mPayload", "fuel.mFM", "aircraft.mTOM")]
    if None not in mass:
        total = sum(mass[:3])
        out.append("<b>Mass sum.</b> Operating empty mass %s + payload %s + mission fuel %s = %s kg; take-off mass %s kg; "
                   "difference %s kg." % (*(fmt(m, 1) for m in (*mass[:3], total, mass[3])), fmt(mass[3] - total, 3)))
    span, drawn = value_of(values, "wing.span"), next((c.span for c in parts if c.uid == "wing"), None)
    if span and drawn:
        out.append("<b>Span.</b> The drawn wing measures %s m; the result <code>wing.span</code> is %s m."
                   % (fmt(drawn, 3), fmt(span, 3)))
    fuel, tank = value_of(values, "fuel.mFM"), value_of(values, "fuel.mFuelMAX")
    if None not in (fuel, tank):
        fits = "fits in the tanks" if fuel <= tank else "<strong>does not fit in the tanks</strong>"
        out.append("<b>Fuel.</b> The mission fuel (%s kg) %s (%s kg)." % (fmt(fuel), fits, fmt(tank)))
    return out


def edges(rings):
    """[(y, x of the leading edge, chord)]: the first point of a ring is the trailing edge, the leading edge is the one farthest from it."""
    out = []
    for ring in rings:
        nose = max(ring, key=lambda p: math.dist(ring[0], p))
        out.append((nose[1], nose[0], math.dist(ring[0], nose)))
    return out


def quarter_point(rings):
    """x of the quarter point of the mean chord of a wing with straight edges between its sections (Simpson, exact)."""
    s, area, moment = edges(rings), 0.0, 0.0
    for a, b in zip(s, s[1:]):
        for t, weight in ((0.0, 1.0), (0.5, 4.0), (1.0, 1.0)):
            c = a[2] + t * (b[2] - a[2])
            area += weight * (b[0] - a[0]) * c
            moment += weight * (b[0] - a[0]) * c * (a[1] + t * (b[1] - a[1]) + 0.25 * c)
    return moment / area if area else math.nan


def wing_offset(parts, values):
    """m; positive: the drawn wing stands behind its place in the calculation. None if it cannot be compared."""
    wing, place = next((c for c in parts if c.uid == "wing"), None), value_of(values, "wing.xMAC25")
    if wing is None or place is None:
        return None
    offset = quarter_point(wing.strips[0]) - place
    return offset if math.isfinite(offset) else None


def missing_engines(parts, values):
    """A sentence if the file has fewer engines than the aircraft, else None."""
    count, nacelle = value_of(values, "engine.nEngine"), next((c for c in parts if c.kind == "nacelle"), None)
    if count is None:
        return None
    drawn = 0 if nacelle is None else 2 if nacelle.mirrored else 1
    if count == drawn:
        return None
    return "The aircraft has %s engine%s; the file holds %s." % (fmt(count, 0 if count == int(count) else 1), "" if count == 1 else "s", drawn or "none")


def folded(rings):
    """A sentence if the sections of the fuselage do not follow each other from the nose to the tail, else None."""
    x = [sum(p[0] for p in r) / len(r) for r in rings]
    back = max((max(x[:i]) - v for i, v in enumerate(x) if i), default=0.)
    return "The fuselage is too short for its diameter: its nose and its tail overlap by %.2f m." % back if back > 1e-3 else None


def round_fuselage(parts, values):
    """A sentence if the calculation has an oval fuselage: the file has a round one, with the mean diameter. Else None."""
    height, width, mean = (value_of(values, "fuselage." + n) for n in ("height", "width", "dfus"))
    if None in (height, width, mean) or abs(height - width) < 0.01 or not any(c.kind == "fuselage" for c in parts):
        return None
    return "The fuselage is %.2f m high and %.2f m wide in the calculation; the file has a round one of %.2f m." % (height, width, mean)


def shape_notes(values, parts):
    """What else the drawing does not show as the calculation has it."""
    fuselage = next((c for c in parts if c.kind == "fuselage"), None)
    return [text for text in (round_fuselage(parts, values), folded(fuselage.strips[0]) if fuselage else None) if text]


def wing_note(values, parts):
    """Where the drawn wing stands: files of the versions before 0.4 and of the edition legacy have it at another place than the calculation."""
    offset = wing_offset(parts, values)
    if offset is None:
        return "The place of the wing could not be compared with the calculation."
    if abs(offset) <= FAR:
        return "The wing stands where the calculation has it."
    return ("<strong>The wing stands %.1f m too far %s:</strong> the file has it at another place than the calculation. Its area and its sweep are right. "
            "A new run with the edition corrected of version 0.4 or later puts it at its place." % (abs(offset), "aft" if offset > 0 else "forward"))


def engine_note(values, parts):
    """What the drawn nacelles are, and what the file does not hold."""
    nacelle = next((c for c in parts if c.kind == "nacelle"), None)
    if nacelle is None:
        return "The file has no engine position or size, so no nacelle is drawn."
    count = value_of(values, "engine.nEngine")
    drawn = "one on each side" if nacelle.mirrored else "one"
    text = ("<b>Nacelles</b> (orange, %s) have a schematic shape: only their position, length and diameter are results. The "
            "position in the file is the centre of the front face, the engine inlet; the nacelle extends backwards from it. "
            "The diameter includes the nacelle." % drawn)
    if count is not None and count != (2 if nacelle.mirrored else 1):
        where = "one engine position per side" if nacelle.mirrored else "a single engine position"
        text += (" <strong>This design has %s engines, but the file holds only %s, so only that is drawn.</strong>"
                 % (fmt(count, 0 if count == int(count) else 2), where))
    return text


def range_section(points, values):
    if points is None:
        return "<p>The run did not write %s, so there is no diagram.</p>" % RANGE_FILE
    design = value_of(values, "aircraft.desRange")
    design = design / 1000 if design else None
    # Meaning of the points: calcPayloadRange in Aircraft/aircraft.py.
    text = {"0": "design payload, no range", "A": "design payload; fuel up to the take-off mass, or full tanks if that is less",
            "B": "full tanks at the take-off mass; the rest is payload", "C": "the fuel of B, no payload"}
    notes = []
    fuel, tank = value_of(values, "fuel.mFM"), value_of(values, "fuel.mFuelMAX")
    more = points[2][1] > points[0][1]
    if more and None not in (fuel, tank) and fuel > tank:                                # messages.about_diagram says the same
        return range_figure(points, design, text, [
            "<strong>The diagram is cut to the tanks.</strong> Its points A, B and C hold the %s kg of fuel that fit in the tanks, not the "
            "mission fuel (%s kg). <strong>They do not belong to this design:</strong> point A ends at %s km%s, and point B has %s kg of "
            "payload, the design %s kg." % (fmt(tank), fmt(fuel), fmt(points[1][0]),
                                            " and the design range is %s km" % fmt(design) if design else "", fmt(points[2][1]), fmt(points[0][1]))])
    if more and points[2][1] > points[0][1] * 1.0001:
        notes.append("Point B carries more than the design payload%s: with full tanks this design does not reach its take-off "
                     "mass at the design payload. The line is drawn as the program wrote it."
                     % (" and lies at a shorter range than A" if points[2][0] < points[1][0] else ""))
    if design and design > points[1][0] * 1.01:
        notes.append("The design range (%s km) lies beyond point A (%s km)." % (fmt(design), fmt(points[1][0])))
    return range_figure(points, design, text, notes)


def range_figure(points, design, text, notes):
    """The diagram, the table of its points and the notes below."""
    rows = "".join('<tr><th scope="row">%s</th><td class="n">%s</td><td class="n">%s</td><td>%s</td></tr>'
                   % (n, fmt(p[0]), fmt(p[1]), text[n]) for n, p in zip("0ABC", points))
    return ('<figure>%s</figure><table class="points"><caption>Corner points</caption><thead><tr><th scope="col">Point</th>'
            '<th scope="col" class="n">Range (km)</th><th scope="col" class="n">Payload (kg)</th><th scope="col">Meaning</th></tr>'
            '</thead><tbody>%s</tbody></table>%s' % (range_diagram(points, design), rows,
                                                    "".join('<p class="warn">%s</p>' % n for n in notes)))


# ---------------------------------------------------------------------------------------------------------------- page
def mesh_data(parts):
    """The rings in whole millimetres, as flat lists."""
    return [{"k": c.kind, "m": int(c.mirrored), "s": int(c.kind in ("fuselage", "nacelle")),
             "r": [{"n": len(strip[0]), "p": [round(v * 1000) for ring in strip for p in ring for v in p]}
                   for strip in c.strips]} for c in parts]


def default_title(values):
    seats, reach = value_of(values, "payload.paxSeats"), value_of(values, "aircraft.desRange")
    return "Aircraft design" + (" for %s seats and %s km" % (fmt(seats), fmt(reach / 1000)) if seats and reach else "")


def build_page(results_dir, *, title=None, note=None):
    """The page as text. The same files (and title and note) always give the same text; no path is in it."""
    folder = pathlib.Path(results_dir)
    values, inputs, points, version = read_results(folder)
    parts = load_geometry(folder / CPACS_FILE)
    lo, hi = zip(*(c.box() for c in parts))
    extent = [max(b[k] for b in hi) - min(a[k] for a in lo) for k in range(3)]
    measured = [row("Overall length", fmt(extent[0], 2), "m", "drawn shape"),
                row("Overall height, without landing gear", fmt(extent[2], 2), "m", "drawn shape")]
    layout = values.get("fuselage.refLayout")
    cabin = [row("Cabin layout code (classes and range type)", esc(layout, 30), "", "fuselage.refLayout")] if layout else []
    heading = esc(title) if title else default_title(values)
    toggles = "".join('<label class="k-%s"><input type="checkbox" checked data-part="%d"><i></i>%s</label>' % (c.kind, i, esc(c.label, 40))
                      for i, c in enumerate(parts))
    fill = {
        "TITLE": heading, "MARKER": MARKER, "HEADING": heading,
        "NOTE": '<p class="note">%s</p>' % esc(note, 600) if note else "",
        "VERSION": "Computed with AeroTESS %s." % esc(version, 70) if version else "Computed with AeroTESS.",
        "HONEST": HONEST["corrected" if version and version.endswith("edition corrected") else None],
        "TOGGLES": toggles, "DRAWING": drawing(parts), "ENGINES": engine_note(values, parts),
        "WING": " ".join([wing_note(values, parts)] + [esc(t, 300) for t in shape_notes(values, parts)]),
        "DIMENSIONS": table("Main dimensions", measured + result_rows(values, inputs, DIMENSIONS)),
        "INPUTS": '<p>Values marked <span class="in">input</span> were given by the user; the others come from the model.</p>'
                  if inputs else "",
        "RESULTS": table("Main results", result_rows(values, inputs, RESULTS) + cabin),
        "CHECKS": "".join("<li>%s</li>" % c for c in checks(values, parts)), "RANGE": range_section(points, values),
        "DATA": script_json(mesh_data(parts)), "CSS": CSS, "JS": JS, "CSSHASH": sha(CSS), "JSHASH": sha(JS),
        "LOGO": LOGO, "ICON": base64.b64encode(ICON.encode("utf-8")).decode("ascii"),
    }
    page = re.sub(r"@@([A-Z]+)@@", lambda m: fill[m[1]], PAGE)         # one pass: inserted text is never filled again
    if len(page.encode("utf-8")) > MAX_PAGE:
        raise ViewError("the page would be larger than %d MB; the geometry is too detailed" % (MAX_PAGE // 1_000_000))
    return page


def sha(text):
    return "sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii")


LIGHT = """--logo:#011577;--bg:#fff;--panel:#f4f6fb;--ink:#141a33;--soft:#4c5575;--rule:#d5daea;--accent:#011577;--link:#c04f0c;
--fuselage:#b9c5e8;--wing:#3f5cc0;--tail:#6f88d8;--strut:#26409e;--nacelle:#ec6a1e;--edge:#011577;--area:#e6eaf7;color-scheme:light"""
DARK = """--logo:#fff;--bg:#0d1224;--panel:#161d36;--ink:#e9edfb;--soft:#aab4d6;--rule:#303a5e;--accent:#a9bbff;--link:#ff9a5c;
--fuselage:#c3cdf0;--wing:#6c88ee;--tail:#8fa5f3;--strut:#5673dc;--nacelle:#f07c35;--edge:#0a0f20;--area:#1f2949;color-scheme:dark"""
CSS = """
:root{%(LIGHT)s}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){%(DARK)s}}
:root[data-theme=dark]{%(DARK)s}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1080px;margin:0 auto;padding:24px 20px 48px}
h1{font-size:1.7rem;line-height:1.2;margin:0 0 4px;color:var(--accent);overflow-wrap:anywhere}
h2{font-size:1.2rem;margin:36px 0 10px;color:var(--accent)}
p{margin:8px 0;max-width:75ch}.sub{color:var(--soft)}.note{overflow-wrap:anywhere}
.honest,.warn{border-left:4px solid var(--nacelle);background:var(--panel);padding:10px 14px;margin:14px 0}
#stage{position:relative;height:min(62vh,560px);min-height:320px;background:var(--panel);border:1px solid var(--rule);border-radius:8px;overflow:hidden}
canvas{display:block;width:100%%;height:100%%;touch-action:none;cursor:grab;outline-offset:-3px}
canvas:focus-visible{outline:3px solid var(--nacelle)}
.bar3{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 10px}
button{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--rule);border-radius:6px;padding:6px 12px;min-height:36px;cursor:pointer}
button[aria-pressed=true]{background:var(--accent);color:var(--bg);border-color:var(--accent)}
button:focus-visible,input:focus-visible{outline:3px solid var(--nacelle);outline-offset:1px}
.parts{display:flex;flex-wrap:wrap;gap:4px 18px;margin:10px 0}
.parts label{display:inline-flex;align-items:center;gap:6px;min-height:28px;overflow-wrap:anywhere}
.parts i{width:12px;height:12px;border-radius:3px;border:1px solid var(--soft)}
.k-fuselage i{background:var(--fuselage)}.k-wing i{background:var(--wing)}.k-tail i{background:var(--tail)}
.k-strut i{background:var(--strut)}.k-nacelle i{background:var(--nacelle)}
.short{display:none}
figure{margin:0}
svg{display:block;width:100%%;height:auto}
.logo{width:168px;margin:0 0 14px}.logo path{fill:var(--logo)}.logo .t{fill:#ec6a1e}
svg text{fill:var(--ink);font-size:15px}svg .cap{fill:var(--soft)}
.draw path{stroke-linejoin:round}
.draw [class^=s-]{stroke:var(--edge);stroke-width:2.2;paint-order:stroke}
.s-fuselage{fill:var(--fuselage)}.s-wing{fill:var(--wing)}.s-tail{fill:var(--tail)}.s-strut{fill:var(--strut)}.s-nacelle{fill:var(--nacelle)}
.dim{stroke:var(--ink);stroke-width:1.2;fill:none}.ext{stroke:var(--soft);stroke-width:.7;fill:none}.bar{fill:var(--ink)}
.chart{max-width:760px}.grid{stroke:var(--rule);fill:none}.axis{stroke:var(--soft);fill:none;stroke-width:1.2}
.area{fill:var(--area);opacity:.7}.line{stroke:var(--accent);stroke-width:2.5;fill:none;stroke-linejoin:round}
.dot{fill:var(--accent);stroke:var(--bg);stroke-width:2}.corner{font-weight:700}.mark{stroke:var(--nacelle);stroke-width:2;stroke-dasharray:6 5;fill:none}
table{border-collapse:collapse;width:100%%;margin:10px 0 18px;font-size:.95rem}
caption{text-align:left;font-weight:600;padding:4px 0}
th,td{text-align:left;font-weight:400;padding:5px 10px 5px 0;border-bottom:1px solid var(--rule);vertical-align:top;overflow-wrap:break-word}
thead th{color:var(--soft);font-size:.85rem}.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
td code{color:var(--soft);white-space:nowrap}.in{color:var(--link);font-size:.82em;border:1px solid;border-radius:4px;padding:0 4px}
code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%%,430px),1fr));gap:0 44px}
@media (max-width:640px){main{padding:16px 14px 36px}h1{font-size:1.35rem}#stage{height:min(56vh,400px);min-height:260px}
button{padding:6px 9px}.draw text{font-size:27px}.chart text{font-size:21px}table{font-size:.88rem}th,td{padding-right:7px}}
.embed body{height:100vh;overflow:hidden}
.embed main{max-width:none;padding:8px;height:100vh;display:flex;flex-direction:column}
.embed main>*{display:none}
.embed.gl #view{display:flex;flex-direction:column;flex:1;min-height:0}
.embed:not(.gl) #sheet{display:flex;flex-direction:column;flex:1;min-height:0}
.embed #sheet figure{flex:1;min-height:0}.embed .draw{height:100%%}
.embed h2,.embed .long{display:none}.embed .short{display:block;margin:6px 0 0;font-size:12px;color:var(--soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:none}
.embed #stage{flex:1;height:auto;min-height:0}.embed .bar3{gap:6px;margin:0 0 6px}.embed .parts{font-size:.85rem;gap:0 12px;margin:4px 0 0}
@media (max-width:640px){.embed .bar3{gap:4px}.embed button{font-size:.85rem;padding:6px 7px}.embed .short{white-space:normal}}
@media print{:root,:root[data-theme]{%(LIGHT)s}@page{margin:14mm}body{font-size:10.5pt}main{max-width:none;padding:0}
#view{display:none!important}h2{margin:14px 0 6px;break-after:avoid}.cols{grid-template-columns:1fr 1fr;gap:0 24px}table{font-size:8pt}th,td{padding-top:3px;padding-bottom:3px}figure,table,.warn,.honest{break-inside:avoid}.chart{max-width:480px}
.honest,.warn{background:none}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
""" % {"LIGHT": LIGHT, "DARK": DARK}

# The logo and the icon of AeroTESS, so that the page needs no other file. The paths are those of AeroTESS_compacto.svg; its two
# colours come from the style sheet. The icon is AeroTESS_icono.svg.
LOGO = """<svg class="logo" viewBox="119.000 333.560 1594.081 397.440" role="img" aria-label="AeroTESS">
<g transform="translate(41.7200 187.8800) scale(0.72)">
<path fill-rule="evenodd" d="M 241 526 L 231 526 C 201.97 586.36 175.01 647.28 149 709 L 159 706 L 177 666 L 171 665 L 178 664 L 207 598 L 200 596 L 209 594 L 241 526 Z"/>
<path fill-rule="evenodd" d="m 433,244 c -30.75,-5.4 -58.06,34.3 -73.68,55.73 -14.11,19.36 -26.39,40.03 -38.84,60.48 C 288.2,413.27 259.48,468.34 232,524 l 10,-1 31,-62 -7,-1 9,-2 C 293.98,421.18 312.98,384.41 333.81,348.59 343.85,331.32 353.35,310.9 368,297 l 1,2 c -17.19,28.18 -34.89,56.18 -51,85 -13.74,24.58 -26.2,49.93 -39,75 l 20,1 -21,1 -31,63 20,1 -21,1 -32,69 20,1 -21,2 -28,66 21,1 -22,1 -16,36 c 25.11,-13.35 48.25,-29.55 66.06,-52.11 16.76,-21.24 28.25,-47.23 41.92,-70.5 15.06,-25.62 31.48,-50.45 47.33,-75.58 C 335.82,483.99 358.98,439.53 378,428 l 4,1 3,4 -1,101 c -0.40331,1.93003 -1.3198,3.34687 -4,3 -31.71,-0.66 -62.9,11.58 -84.9,34.58 -5.53,5.79 -9.57,12.81 -13.82,19.55 -0.21,0.34 -4.56,6.44 -4.28,6.87 0.83,1.25 2.57,-1.57 3.86,-2.34 1.83,-1.11 3.67,-2.22 5.52,-3.32 7.84,-4.67 15.43,-9.17 24.1,-12.1 23.87,-8.07 45.63,-8.49 70.52,-6.24 3.19745,1.01062 4.41394,2.87021 5,5 1.26,22.53 2.72,44.77 6.26,67.06 0.75,4.7 1.38,19.24 3.74,22.94 3.45,5.41 30.7,2.85 36.68,2.55 0.5,-0.02 9.19,-0.08 9.32,-0.55 0.63,-2.37 -3.47,-9.62 -4.27,-11.88 -3.08,-8.77 -5.24,-17.7 -7.31,-26.75 -7.04,-30.69 -11.26,-61.83 -13.08,-93.26 -3.8,-65.81 0.71,-132.66 7.25,-198.14 1.96,-19.64 5.75,-39.07 8.48,-58.61 0.4394,-9.75492 6.04979,-36.35632 -0.07,-38.36 z"/>
</g>
<g transform="translate(-82.0400 0)">
<path fill-rule="evenodd" d="M 522 501 C 463.05 517.98 437.89 594.15 476 643 C 498.03 671.24 538.16 681.36 572.21 674.01 C 591.29 669.89 604.56 660.78 619 648 L 598 626 C 593.83 629.42 589.66 633.26 585 636 C 562.41 649.27 528.43 646.42 511 626 C 504.76 618.69 502.52 610.07 500 601 L 629 600 C 632.09 588.93 631.41 578.43 629.15 567.25 C 618.32 513.79 574.46 489.07 522 501 Z M 501 568 C 506.61 538.39 544.76 519.06 571 537 C 584.07 545.93 588.96 557 592 572 L 590 574 L 502 574 C 501.55 572.01 501.15 570.04 501 568 Z"/>
<path fill-rule="evenodd" d="m 757,499 c -26.93,-0.8 -45.31245,5.83707 -62.14245,27.35707 C 694.82808,518.13021 695,509.46977 695,501 l -40,1 1,169 h 39 c -0.38,-19.13 -0.56,-38.26 -0.39,-57.39 0.27,-31.92 -0.5,-66.8 37.75,-75.72 8.35,-1.95 17.19,-0.6 25.64,0.11 z"/>
<path fill-rule="evenodd" d="M 839 501 C 776.13 517.5 748.49 598.1 794 647 C 821.75 676.81 867.84 683.09 905 669 C 959.05 648.51 975.76 578.16 942 533 C 918.88 502.06 875.37 491.46 839 501 Z M 862 531 C 936.21 527.25 939.53 642.1 867 644 C 796.15 645.86 794.07 534.44 862 531 Z"/>
</g>
<g transform="translate(-82.0400 0)">
<path class="t" d="M 982 441 H 1170 L 1155 477 H 1095 V 671 H 1057 V 477 H 997 Z"/>
<path class="t" transform="translate(1172.8591 671) scale(0.15436242 -0.15436242)" d="M124 0H1159V229H388V644H1101V869H388V1261H1159V1490H124Z"/>
<path class="t" transform="translate(1367.4966 671) scale(0.15436242 -0.15436242)" d="M663 -24C1016 -24 1237 152 1237 430C1237 649 1098 778 789 847L638 882C444 927 367 983 367 1083C367 1205 484 1290 649 1290C823 1290 937 1195 948 1038H1199C1190 1334 983 1514 650 1514C321 1514 102 1336 102 1070C102 861 239 730 537 662L697 626C896 580 974 519 974 414C974 283 851 199 665 199C458 199 334 306 332 486H73C73 167 294 -24 663 -24Z"/>
<path class="t" transform="translate(1574.1745 671) scale(0.15436242 -0.15436242)" d="M663 -24C1016 -24 1237 152 1237 430C1237 649 1098 778 789 847L638 882C444 927 367 983 367 1083C367 1205 484 1290 649 1290C823 1290 937 1195 948 1038H1199C1190 1334 983 1514 650 1514C321 1514 102 1336 102 1070C102 861 239 730 537 662L697 626C896 580 974 519 974 414C974 283 851 199 665 199C458 199 334 306 332 486H73C73 167 294 -24 663 -24Z"/>
</g>
</svg>"""
ICON = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="96 118 690 690" width="690" height="690">
  <title>AeroTESS</title>
  <rect x="96" y="118" width="690" height="690" rx="110" fill="#FFFFFF"/>
  <g id="ala_a">
    <path id="ala_a_p1" d="M 241 526 L 231 526 C 201.97 586.36 175.01 647.28 149 709 L 159 706 L 177 666 L 171 665 L 178 664 L 207 598 L 200 596 L 209 594 L 241 526 Z" fill="#011577" fill-rule="evenodd"/>
    <path id="ala_a_p2" d="m 433,244 c -30.75,-5.4 -58.06,34.3 -73.68,55.73 -14.11,19.36 -26.39,40.03 -38.84,60.48 C 288.2,413.27 259.48,468.34 232,524 l 10,-1 31,-62 -7,-1 9,-2 C 293.98,421.18 312.98,384.41 333.81,348.59 343.85,331.32 353.35,310.9 368,297 l 1,2 c -17.19,28.18 -34.89,56.18 -51,85 -13.74,24.58 -26.2,49.93 -39,75 l 20,1 -21,1 -31,63 20,1 -21,1 -32,69 20,1 -21,2 -28,66 21,1 -22,1 -16,36 c 25.11,-13.35 48.25,-29.55 66.06,-52.11 16.76,-21.24 28.25,-47.23 41.92,-70.5 15.06,-25.62 31.48,-50.45 47.33,-75.58 C 335.82,483.99 358.98,439.53 378,428 l 4,1 3,4 -1,101 c -0.40331,1.93003 -1.3198,3.34687 -4,3 -31.71,-0.66 -62.9,11.58 -84.9,34.58 -5.53,5.79 -9.57,12.81 -13.82,19.55 -0.21,0.34 -4.56,6.44 -4.28,6.87 0.83,1.25 2.57,-1.57 3.86,-2.34 1.83,-1.11 3.67,-2.22 5.52,-3.32 7.84,-4.67 15.43,-9.17 24.1,-12.1 23.87,-8.07 45.63,-8.49 70.52,-6.24 3.19745,1.01062 4.41394,2.87021 5,5 1.26,22.53 2.72,44.77 6.26,67.06 0.75,4.7 1.38,19.24 3.74,22.94 3.45,5.41 30.7,2.85 36.68,2.55 0.5,-0.02 9.19,-0.08 9.32,-0.55 0.63,-2.37 -3.47,-9.62 -4.27,-11.88 -3.08,-8.77 -5.24,-17.7 -7.31,-26.75 -7.04,-30.69 -11.26,-61.83 -13.08,-93.26 -3.8,-65.81 0.71,-132.66 7.25,-198.14 1.96,-19.64 5.75,-39.07 8.48,-58.61 0.4394,-9.75492 6.04979,-36.35632 -0.07,-38.36 z" fill="#011577" fill-rule="evenodd"/>
  </g>
  <path id="t_custom" d="M 982 441 H 1170 L 1155 477 H 1095 V 671 H 1057 V 477 H 997 Z" fill="#EC6A1E" transform="translate(-1021.0 -335.5) scale(1.50)"/>
</svg>
"""

HONEST = {None: "These are results of a conceptual sizing model with known errors. They are not validated against real aircraft.",
          "corrected": "These are results of a conceptual sizing model with simple formulas. The model was compared with real aircraft, but it is not "
                       "validated. The thrust is its weakest result."}
PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src '@@CSSHASH@@'; script-src '@@JSHASH@@'; img-src data:; base-uri 'none'; form-action 'none'">
@@MARKER@@
<title>@@TITLE@@</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,@@ICON@@">
<style>@@CSS@@</style>
</head>
<body>
<main>
<header>
@@LOGO@@
<h1>@@HEADING@@</h1>
<p class="sub">@@VERSION@@</p>
@@NOTE@@
<p class="honest">@@HONEST@@</p>
</header>
<section id="view" hidden>
<h2>3D view</h2>
<div class="bar3">
<button type="button" data-view="persp" aria-pressed="true">Perspective</button>
<button type="button" data-view="top" aria-pressed="false">Top</button>
<button type="button" data-view="side" aria-pressed="false">Side</button>
<button type="button" data-view="front" aria-pressed="false">Front</button>
<button type="button" data-zoom="1.25" aria-label="Zoom in">+</button>
<button type="button" data-zoom="0.8" aria-label="Zoom out">&minus;</button>
</div>
<div id="stage"><canvas id="c" tabindex="0" role="application" aria-label="3D view of the aircraft. Arrow keys turn it, plus and minus zoom, shift with an arrow key moves it, 0 resets the view."></canvas></div>
<div class="parts">@@TOGGLES@@</div>
<p class="sub long">Drag to turn, shift-drag or right-drag to move. The wheel zooms once the view has been clicked. On a touch screen: one finger turns, two fingers zoom and move. Keys: arrows, + and &minus;, shift with an arrow, 0.</p>
<p class="short">Conceptual sizing result, not validated. Nacelle shape schematic.</p>
</section>
<p id="nogl" class="sub" hidden>This browser does not offer WebGL, so the 3D view is not available. The drawing below shows the same shape.</p>
<noscript><p class="sub">The 3D view needs JavaScript. The drawing below shows the same shape.</p></noscript>
<section id="sheet">
<h2>Three-view drawing</h2>
<figure>@@DRAWING@@</figure>
<p class="short">Conceptual sizing result, not validated. Nacelle shape schematic.</p>
</section>
<section>
<h2>What is drawn</h2>
<p>Fuselage, wing and tail surfaces (and struts, if there are any) are the sections stored in the result file, joined with straight lines.</p>
<p>@@WING@@</p>
<p>@@ENGINES@@</p>
<p><b>Not drawn:</b> landing gear, engine pylons, flaps and other control surfaces.</p>
</section>
<section>
<h2>Dimensions and results</h2>
@@INPUTS@@
<div class="cols"><div>@@DIMENSIONS@@</div><div>@@RESULTS@@</div></div>
<h2>Checks</h2>
<ul>@@CHECKS@@</ul>
</section>
<section>
<h2>Payload and range</h2>
@@RANGE@@
</section>
</main>
<script type="application/json" id="mesh">@@DATA@@</script>
<script>@@JS@@</script>
</body>
</html>
"""

JS = r"""
(function () {
'use strict';
var doc = document, root = doc.documentElement, canvas = doc.getElementById('c'), view = doc.getElementById('view');
var parts = JSON.parse(doc.getElementById('mesh').textContent), gl = null, prog, at, un, bufs = [], shown = parts.map(function () { return true; });
var cam = {az: 0, el: 0, x: 0, y: 0, h: 1, ortho: false, preset: 'persp'}, queued = false;
var VIEWS = {persp: [-128, 20, false], top: [-90, 90, true], side: [-90, 0, true], front: [180, 0, true]};

function readHash() {
  var t = /theme=(dark|light)/.exec(location.hash);
  if (t) root.setAttribute('data-theme', t[1]); else root.removeAttribute('data-theme');
  root.classList.toggle('embed', /embed/.test(location.hash));
}

/* mesh: rings to triangles with normals; edges sharper than the limits stay sharp */
var lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function unit(a) { var l = Math.sqrt(dot(a, a)); return l > 1e-9 ? [a[0] / l, a[1] / l, a[2] / l] : null; }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function build(part) {
  var out = [];
  function put(p, n) {
    var k; out.push(p[0], p[1], p[2], n[0], n[1], n[2]);
    for (k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
  }
  part.r.forEach(function (strip) {
    var n = strip.n, m = strip.p.length / 3 / n, rings = [], face = [], i, j;
    for (i = 0; i < m; i++) { rings.push([]); for (j = 0; j < n; j++) { var o = 3 * (i * n + j); rings[i].push([strip.p[o] / 1000, strip.p[o + 1] / 1000, strip.p[o + 2] / 1000]); } }
    for (i = 0; i < m - 1; i++) { face.push([]); for (j = 0; j < n; j++) { var q = (j + 1) % n; face[i].push(unit(cross(sub(rings[i + 1][q], rings[i][j]), sub(rings[i + 1][j], rings[i][q])))); } }
    function normal(i, j, atRing, atPoint) {
      var own = face[i][j], s = [0, 0, 0], a, b;
      for (a = atRing - 1; a <= atRing; a++) {
        if (a < 0 || a > m - 2 || (a !== i && !part.s)) continue;
        for (b = atPoint - 1; b <= atPoint; b++) {
          var f = face[a][(b + n) % n];
          if (f && dot(f, own) > (a === i ? -0.3 : 0.5)) { s[0] += f[0]; s[1] += f[1]; s[2] += f[2]; }
        }
      }
      return unit(s) || own;
    }
    for (i = 0; i < m - 1; i++) for (j = 0; j < n; j++) {
      if (!face[i][j]) continue;
      var k = (j + 1) % n, A = rings[i][j], B = rings[i][k], C = rings[i + 1][k], D = rings[i + 1][j];
      var na = normal(i, j, i, j), nb = normal(i, j, i, j + 1), nc = normal(i, j, i + 1, j + 1), nd = normal(i, j, i + 1, j);
      put(A, na); put(B, nb); put(C, nc); put(A, na); put(C, nc); put(D, nd);
    }
    [rings[0], rings[m - 1]].forEach(function (ring) {      /* flat ends, except in the plane of symmetry */
      var c = [0, 0, 0], off = 0;
      ring.forEach(function (p) { c[0] += p[0] / n; c[1] += p[1] / n; c[2] += p[2] / n; off = Math.max(off, Math.abs(p[1])); });
      if (part.m && off < 0.05) return;
      for (j = 0; j < n; j++) { var q = ring[(j + 1) % n], f = unit(cross(sub(ring[j], c), sub(q, c))); if (f) { put(c, f); put(ring[j], f); put(q, f); } }
    });
  });
  if (part.m) for (var t = 0, end = out.length; t < end; t += 6) put([out[t], -out[t + 1], out[t + 2]], [out[t + 3], -out[t + 4], out[t + 5]]);
  return new Float32Array(out);
}
var meshes = parts.map(build), mid = [0, 1, 2].map(function (k) { return (lo[k] + hi[k]) / 2; }), size = [0, 1, 2].map(function (k) { return (hi[k] - lo[k]) / 2; });
var radius = Math.sqrt(dot(size, size)), far = 4 * radius;

var VS = 'attribute vec3 p,n;uniform vec3 c,r,u,d;uniform vec4 k;uniform vec3 z;varying vec3 vn,ve;' +
  'void main(){vec3 q=p-c;vec3 e=vec3(dot(q,r)+k.z,dot(q,u)+k.w,dot(q,d));vn=vec3(dot(n,r),dot(n,u),dot(n,d));' +
  've=z.x>0.?vec3(-e.xy,z.x-e.z):vec3(0.,0.,1.);float w=z.x>0.?(z.x-e.z)/z.x:1.;' +
  'gl_Position=vec4(e.x*k.x,e.y*k.y,z.x>0.?w*z.y-z.z:-e.z/z.z,w);}';
var FS = 'precision mediump float;varying vec3 vn,ve;uniform vec3 col;void main(){vec3 n=normalize(vn);if(dot(n,ve)<0.)n=-n;' +
  'float l=max(dot(n,normalize(vec3(-.35,.75,.6))),0.),f=max(n.z,0.);gl_FragColor=vec4(col*(.42+.52*l+.14*f),1.);}';

function start() {
  function shader(type, text) { var s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); return s; }
  prog = gl.createProgram(); gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
  gl.linkProgram(prog); if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
  at = [gl.getAttribLocation(prog, 'p'), gl.getAttribLocation(prog, 'n')]; un = {};
  ['c', 'r', 'u', 'd', 'k', 'z', 'col'].forEach(function (v) { un[v] = gl.getUniformLocation(prog, v); });
  bufs = meshes.map(function (m) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, m, gl.STATIC_DRAW); return b; });
  return true;
}
function basis() {
  var a = cam.az * Math.PI / 180, e = cam.el * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), ce = Math.cos(e), se = Math.sin(e);
  return {r: [-sa, ca, 0], u: [-se * ca, -se * sa, ce], d: [ce * ca, ce * sa, se]};
}
function fit() {                                              /* centre and half height that show the whole aircraft */
  var b = basis(), x = [1e9, -1e9], y = [1e9, -1e9];
  meshes.forEach(function (m) {
    for (var i = 0; i < m.length; i += 30) {
      var q = [m[i] - mid[0], m[i + 1] - mid[1], m[i + 2] - mid[2]], w = cam.ortho ? 1 : 1 - dot(q, b.d) / far, u = dot(q, b.r) / w, v = dot(q, b.u) / w;
      x = [Math.min(x[0], u), Math.max(x[1], u)]; y = [Math.min(y[0], v), Math.max(y[1], v)];
    }
  });
  cam.x = -(x[0] + x[1]) / 2; cam.y = -(y[0] + y[1]) / 2;
  cam.h = Math.max(y[1] - y[0], (x[1] - x[0]) * canvas.clientHeight / Math.max(canvas.clientWidth, 1)) * 0.56;
}
function colour(kind) {
  var v = parseInt(getComputedStyle(root).getPropertyValue('--' + kind).trim().slice(1), 16);
  return [(v >> 16 & 255) / 255, (v >> 8 & 255) / 255, (v & 255) / 255];
}
function draw() {
  queued = false; if (!gl || gl.isContextLost()) return;
  var ratio = window.devicePixelRatio || 1, W = Math.round(canvas.clientWidth * ratio), H = Math.round(canvas.clientHeight * ratio);
  if (!W || !H) return;
  if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
  if (cam.preset) fit();
  var b = basis(), near = far - 1.02 * radius, back = far + 1.02 * radius;
  gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST);
  gl.useProgram(prog); gl.uniform3fv(un.c, mid); gl.uniform3fv(un.r, b.r); gl.uniform3fv(un.u, b.u); gl.uniform3fv(un.d, b.d);
  gl.uniform4f(un.k, H / W / cam.h, 1 / cam.h, cam.x, cam.y);
  if (cam.ortho) gl.uniform3f(un.z, 0, 0, 1.02 * radius);
  else gl.uniform3f(un.z, far, (back + near) / (back - near), 2 * back * near / (back - near) / far);
  bufs.forEach(function (buf, i) {
    if (!shown[i]) return;
    gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.uniform3fv(un.col, colour(parts[i].k));
    at.forEach(function (a, j) { gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 3, gl.FLOAT, false, 24, 12 * j); });
    gl.drawArrays(gl.TRIANGLES, 0, meshes[i].length / 6);
  });
}
function redraw() { if (!queued) { queued = true; requestAnimationFrame(draw); } }
function each(sel, fn) { Array.prototype.forEach.call(doc.querySelectorAll(sel), fn); }
function preset(name) {
  var v = VIEWS[name]; cam = {az: v[0], el: v[1], x: 0, y: 0, h: 1, ortho: v[2], preset: name}; press(name); redraw();
}
function press(name) { each('[data-view]', function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === name)); }); }
function free() { if (cam.preset) fit(); cam.preset = null; press(''); }
function turn(dx, dy) { free(); cam.az -= dx; cam.el = Math.max(-90, Math.min(90, cam.el + dy)); redraw(); }
function zoom(f) { free(); cam.h = Math.max(radius / 60, Math.min(radius * 6, cam.h / f)); redraw(); }
function pan(dx, dy) { free(); var m = 2 * cam.h / canvas.clientHeight; cam.x += dx * m; cam.y -= dy * m; redraw(); }

readHash();
gl = canvas.getContext('webgl', {alpha: true, antialias: true, premultipliedAlpha: true});
if (gl && !start()) gl = null;
if (!gl) doc.getElementById('nogl').hidden = false;
else {
  view.hidden = false; root.classList.add('gl'); preset('persp');
  canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); });
  canvas.addEventListener('webglcontextrestored', function () { if (start()) redraw(); });
  each('[data-view]', function (b) { b.addEventListener('click', function () { preset(b.getAttribute('data-view')); }); });
  each('[data-zoom]', function (b) { b.addEventListener('click', function () { zoom(+b.getAttribute('data-zoom')); }); });
  each('[data-part]', function (b) { b.checked = true; b.addEventListener('change', function () { shown[+b.getAttribute('data-part')] = b.checked; redraw(); }); });
  var touch = {}, gap = 0;
  canvas.addEventListener('pointerdown', function (e) { touch[e.pointerId] = [e.clientX, e.clientY]; gap = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', function (e) {
    var was = touch[e.pointerId], ids = Object.keys(touch); if (!was) return;
    var dx = e.clientX - was[0], dy = e.clientY - was[1]; touch[e.pointerId] = [e.clientX, e.clientY];
    if (ids.length === 2) {
      var a = touch[ids[0]], b = touch[ids[1]], now = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (gap && now) zoom(now / gap);
      gap = now; pan(dx / 2, dy / 2);
    } else if (ids.length === 1) { if (e.shiftKey || e.buttons & 2) pan(dx, dy); else turn(dx * 0.4, dy * 0.4); }
  });
  ['pointerup', 'pointercancel'].forEach(function (t) { canvas.addEventListener(t, function (e) { delete touch[e.pointerId]; gap = 0; }); });
  canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  canvas.addEventListener('wheel', function (e) {
    if (doc.activeElement !== canvas && !e.ctrlKey) return;
    e.preventDefault(); zoom(Math.exp(-Math.max(-60, Math.min(60, e.deltaY * (e.deltaMode ? 20 : 1))) * 0.004));
  }, {passive: false});
  canvas.addEventListener('keydown', function (e) {
    var k = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[e.key];
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (k) { if (e.shiftKey) pan(k[0] * 24, k[1] * 24); else turn(k[0] * 6, k[1] * 6); }
    else if (e.key === '+' || e.key === '=') zoom(1.15); else if (e.key === '-') zoom(1 / 1.15); else if (e.key === '0') preset('persp'); else return;
    e.preventDefault();
  });
  if (window.ResizeObserver) new ResizeObserver(redraw).observe(canvas);
  window.addEventListener('resize', redraw);
  var dark = window.matchMedia('(prefers-color-scheme: dark)'); if (dark.addEventListener) dark.addEventListener('change', redraw);
}
window.addEventListener('hashchange', function () { readHash(); redraw(); });
}());
"""


# -------------------------------------------------------------------------------------------------------- command line
DESCRIPTION = ("Write one self-contained HTML page with the 3D shape, a three-view drawing and the main results of an AeroTESS run, "
               "and show it in the browser.")
EPILOG = "exit status: 0 page written; 2 wrong use, missing files or a design that did not converge (no page is written)"


def add_arguments(parser):
    parser.add_argument("results_dir", metavar="RESULTS_DIR", help="output folder of a finished run (it is only read)")
    parser.add_argument("--out", metavar="FILE.html", default=None,
                        help="the page to write (default: %s in the current folder). An existing file is replaced only if "
                             "it is a page of this program; any other file is left alone" % DEFAULT_OUT)
    parser.add_argument("--title", default=None, help="heading of the page (default: seats and design range)")
    parser.add_argument("--note", default=None, help="a sentence to show under the heading")
    parser.add_argument("--no-open", action="store_true", help="do not open the page in the browser")


def is_our_page(path):
    """A page that this program wrote: it may be replaced."""
    try:
        with open(path, "rb") as f:
            return MARKER.encode("ascii") in f.read(2000)
    except OSError:
        return False


def write_page(out, page):
    if out.is_dir():
        raise ViewError("%s is a folder; give a file name with --out" % clean(out, 300))
    try:
        if out.exists() and not is_our_page(out):
            raise ViewError("%s exists and is not a page of this program; it was not changed. Give another name "
                            "with --out." % clean(out, 300))
        with open(out, "wb") as f:
            f.write(page.encode("utf-8"))
    except OSError as error:
        raise ViewError("cannot write %s: %s" % (clean(out, 300), error.strerror)) from None


def run(args):
    """The command after argument parsing; the exit status: 0 page written, 2 refused (no page)."""
    out = pathlib.Path(args.out or DEFAULT_OUT)
    try:
        write_page(out, build_page(args.results_dir, title=args.title, note=args.note))
    except ViewError as error:
        print("aerotess view: %s" % error, file=sys.stderr)
        return 2
    print("aerotess view: page written to %s" % out)
    parts, values = load_geometry(os.path.join(args.results_dir, CPACS_FILE)), read_results(args.results_dir)[0]
    for note in [missing_engines(parts, values)] + shape_notes(values, parts):
        if note:
            print("aerotess view: %s" % note)
    if not args.no_open and not webbrowser.open(out.resolve().as_uri()):
        print("aerotess view: no browser found; open the file yourself")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="aerotess view", description=DESCRIPTION, epilog=EPILOG)
    add_arguments(parser)
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:                                         # argparse: 2 for wrong use, 0 for --help
        return int(stop.code or 0)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
