"""CPACS 2 (VAMPzero export, edition F1DOE) -> CPACS 3.5.1 transformation (AT-0015, DEC-0040; AT-0016, DEC-0043).

Input: the CPACS 2 intermediate written by VAMPzero's own export layer (export.cpacsExport, Vampzero.setUIDs,
Vampzero.exportToolspecific). Output: a CPACS 3.5.1 tree. Every element of the output is either copied unchanged
from the intermediate, moved or converted from it by a numbered rule below, or added by a rule from a value present in
the intermediate or in the run (AeroTess version, edition, source digest). Nothing is invented: content that 3.5.1
requires but that has no source is not filled with made-up values; the enclosing optional element is dropped instead,
and every drop, move, conversion, addition and uID repair is recorded (repairs list -> cpacs3_repairs.json). The one
exception is an owner-decided, flagged convention (AT-0016 header, DEC-0043): C1 below (rule A2), stated in the file
itself, in cpacs3_repairs.json ("conventions") and in run_summary.json.

Rules (ids are used in mapping.csv and cpacs3_repairs.json; evidence classes [VS] XSD/code, [INF] inference):
  H1  header: creator, timestamp move into versionInfos/versionInfo; header/cpacsVersion "2.0" (deprecated in 3.5.1)
      is dropped; the versionInfo gets cpacsVersion 3.5.1, @version = header/version, and a description naming
      VAMPzero 0.8.1b0, AeroTess version, edition and frozen-source digest.
  T1  toolspecific: dropped. 3.5.1 toolType requires name, version and at least one element of a strict xsd:any
      (namespace ##any); the schema declares no global element except <cpacs>, so no tool block can be valid, and
      toolspecific is optional. liftingLine, tWDat and any vampZero block are listed with their values.
  S1  structure of componentSegments and control-surface devices: dropped. Skins, ribs and spar webs require a
      material reference (materialUID, IDREF) and VAMPzero writes no material or stringer-structure definitions; no
      material data is invented.
  S2  wingFuelTanks, wingFuselageAttachments, wingWingAttachments: dropped (required references to the spars and
      ribs dropped by S1).
  C1  spoilers: dropped. 3.5.1 requires a deflection path; VAMPzero writes none.
  C2  control-surface borders: etaLE/etaTE/xsiLE/xsiTE (number text in CPACS 2) become etaIsoLineType/xsiIsoLineType
      (<eta>|<xsi> with the same text, <referenceUID> = uID of the enclosing componentSegment). Evidence [VS]: the
      VAMPzero export computes these coordinates on the componentSegment's spar positions and chord
      (Lib/CPACS/Export/Wing/ControlSurface/*); 3.5.1 docs: a componentSegment reference means componentSegment eta/xsi.
  C3  deflection path steps: relDeflection -> controlParameter (same text), steps sorted by ascending control
      parameter. Evidence [VS]: 3.5.1 controlParameter documentation (arbitrary floats, 0 = undeflected and within the
      range, ascending, no repeats) and relDeflection's documented meaning "relative deflection" in 3.5.1's old
      performance-map type; [INF] that it is the successor. Applied only when the values are unique and the range
      contains 0; otherwise the device is dropped (path is required).
  C4  tracks: track/eta -> track/etaPosition (<eta> same text, <referenceUID> = uID of the device; 3.5.1 docs: "eta
      refers to the control surface"); trackStructure (requires struts and jointPositions) and the track actuator
      (refers to undefined actuators and materials) are dropped.
  C5  cruiseRollers and actuators of devices: dropped (required material definitions; undefined actuators).
  G1  landingGear (CPACS 2 noseGears/mainGears): dropped; 3.5.1 landingGears/landingGear requires a componentAssembly
      or totalLength (with a transformation), which VAMPzero does not provide. AT-0016 (owner choice C2: write it only
      if a VAMPzero parameter provides totalLength, static proof): no such parameter exists [VS]: the landingGear
      component (AircraftTypes/Conventional/LandingGear/landingGear.py:45-55) holds mLandingGear, mNoseGear,
      dCDextendedLG, eta, xsi and the x/y/z positions of the main and nose gear; zLandingGear (Position/
      zLandingGear.py:23-55) is "the z-position of the landing gear", a position, not a gear length; totalLength
      occurs only in the generateDS bindings (Lib/CPACS/cpacs.py), never assigned; Wing/Geometry/dihedral.py:42 notes
      that a landing-gear length would be needed and is not available. Analysis: analysis/AT-0016/c2_landing_gear.md.
  A1  analyses/aeroPerformanceMap: dropped; 3.5.1 aeroMap requires boundary conditions and coefficients (the CPACS 2
      map holds only condition vectors).
  A2  analyses/massBreakdown (AT-0016, owner choice C1 = (a); AT-0015: dropped). 3.5.1 designMasses requires mMRM
      (maximum ramp mass), which VAMPzero does not compute. Convention C1: mMRM is added with <mass> = the text of
      designMasses/mTOM/mass (copied, checked by the value oracle) and <description> = MMRM_CONVENTION (zero taxi
      fuel); its uID is generated by U1. Every other mass element is copied unchanged. mOEM/mEM is dropped: 3.5.1
      mManufacturerEmptyType requires massDescription (the manufacturer empty mass), which the VAMPzero export does
      not write (it writes only the mEM breakdown: structure, power units, systems, furnishing); no total is
      computed. An optional element lacking its required massDescription or mass is dropped; if designMasses/mTOM/mass
      or a required part (designMasses, payload, fuel, mOEM, each with massDescription/mass) is missing, the whole
      massBreakdown is dropped (C1 = (b) behaviour for that file). analyses is dropped when empty.
  P1  global/paxSeats -> global/payload/paxSeats/required and global/machCruise ->
      global/performanceTargets/cruiseMach/required (same documented quantity; requirementType) [VS].
  W1  weightAndBalance coG: the CPACS 2 point with vector x/y/z becomes a 3.5.1 point list, one point per vector
      item (no value changed).
  E1  engines: the engine definition /cpacs/vehicles/engines/engine has uID "" and the model's engine position refers
      to it as engineUID "engine" (written by Vampzero.setUIDs): with exactly one definition, its uID becomes "engine"
      (retarget with evidence). A required <name> without a source takes the element's own uID.
  E2  enginePylon: required <transformation> added in its minimal schema-valid form (empty element: no values).
  U1  uIDs: an empty uID on an element whose uID is optional in 3.5.1 is removed (OPTIONAL_UID_TAGS); an empty,
      non-NCName or duplicate
      required uID becomes <nearest ancestor uID>_<tag><n> (deterministic, path-derived, unique).
  R1  references: every IDREF-like element (name ending in UID, or an IDREF-typed name with simple content) must
      resolve to a uID in the document; an unresolved reference is dropped (listed).
"""
import collections
import re

from lxml import etree

CPACS_VERSION = "3.5.1"
NCNAME = re.compile(r"^[A-Za-z_][A-Za-z0-9._-]*$")
IDREF_NAMES_SIMPLE = ("mCargo", "mPax", "operatingAirline", "positionXUidEnd", "positionXUidMax", "positionXUidMid",
                      "positionXUidMin", "positionXUidStart")
DEVICES = ("trailingEdgeDevice", "leadingEdgeDevice", "spoiler")
BORDER_ISO = {"etaLE": "eta", "etaTE": "eta", "xsiLE": "xsi", "xsiTE": "xsi"}
# AT-0016 convention C1 (owner choice, DEC-0043); the text is written into designMasses/mMRM/description
MMRM_CONVENTION = ("AeroTess convention C1: maximum ramp mass not computed by VAMPzero; set equal to mTOM "
                   "(zero taxi fuel)")
MASS_REQUIRED = ("designMasses", "payload", "fuel", "mOEM")        # massBreakdownType (xsd:all, all required)
MASS_OPTIONAL = ("payload/mPax", "payload/mCargo", "mOEM/mEM", "mOEM/mOperatorItems")   # each needs massDescription


class Context(object):
    def __init__(self, tree, meta):
        self.tree = tree
        self.root = tree.getroot()
        self.meta = meta
        self.repairs = []
        self.origin = {}            # output element -> indexed path in the intermediate (copied/moved/converted)
        self.splits = []            # W1: (output coG element, source coG indexed path)
        for el in self.root.iter():
            self.origin[el] = tree.getpath(el)

    def path(self, el):
        return self.tree.getpath(el)

    def record(self, rule, action, el_or_path, **kw):
        """cpacs2_path: the element's path in the intermediate when it comes from there (paths in the output can shift
        after earlier drops), else its path in the output (elements added by a rule)."""
        if isinstance(el_or_path, str):
            p = el_or_path
        else:
            p = self.origin.get(el_or_path) or self.path(el_or_path)
        r = {"rule": rule, "action": action, "cpacs2_path": p}
        r.update(kw)
        self.repairs.append(r)

    def leaves(self, el):
        """[(indexed path relative to el, text)] of the leaf elements of el (the values that a drop removes)."""
        base = self.path(el)
        return [(self.path(x)[len(base):] or ".", (x.text or "").strip()) for x in el.iter() if len(x) == 0]

    def drop(self, rule, el, reason):
        self.record(rule, "drop", el, reason=reason, values=self.leaves(el))
        el.getparent().remove(el)


def _ancestor(el, tag):
    a = el.getparent()
    while a is not None and a.tag != tag:
        a = a.getparent()
    return a


def _sub(parent, tag, text=None, index=None):
    e = etree.Element(tag)
    if text is not None:
        e.text = text
    if index is None:
        parent.append(e)
    else:
        parent.insert(index, e)
    return e


# --- rules ---------------------------------------------------------------------------------------------------------
def rule_header(c):
    h = c.root.find("header")
    if h is None:
        return
    creator, ts, cv, version = (h.find(t) for t in ("creator", "timestamp", "cpacsVersion", "version"))
    vis = _sub(h, "versionInfos")
    vi = _sub(vis, "versionInfo")
    vi.set("version", (version.text or "").strip() if version is not None else "")
    for old in (creator, ts):
        if old is not None:
            h.remove(old)
            vi.append(old)
            c.record("H1", "move", c.origin[old], cpacs3_path=c.path(old), evidence="3.5.1 header/versionInfos "
                     "(header/cpacsVersion documentation names versionInfos) [VS]")
    _sub(vi, "cpacsVersion", CPACS_VERSION)
    desc = ("CPACS %s transformation of the CPACS 2 export of VAMPzero %s; %s" % (
        CPACS_VERSION, c.meta.get("vampzero", "0.8.1b0"), c.meta.get("producer", "AeroTess")))
    _sub(vi, "description", desc)
    c.record("H1", "add", c.path(vi), values=[("cpacsVersion", CPACS_VERSION), ("description", desc),
                                              ("@version", vi.get("version"))],
             evidence="versionInfo requires cpacsVersion, description, timestamp, creator, @version [VS]")
    if cv is not None:
        c.drop("H1", cv, "header/cpacsVersion is deprecated in 3.5.1 and its value '2.0' would state the wrong "
                         "version; the CPACS version is versionInfo/cpacsVersion")


def rule_toolspecific(c):
    ts = c.root.find("toolspecific")
    if ts is not None:
        c.drop("T1", ts, "3.5.1 toolType requires name, version and at least one element of a strict xsd:any "
                         "(namespace ##any); the 3.5.1 schema declares no global element except cpacs, so no tool "
                         "block can be schema-valid; toolspecific is optional in cpacsType")


def rule_structure(c):
    for st in c.root.xpath("//componentSegment/structure | //trailingEdgeDevice/structure | "
                           "//leadingEdgeDevice/structure | //spoiler/structure"):
        c.drop("S1", st, "requires material definitions (materialUID IDREF) that VAMPzero does not write")
    for el in c.root.xpath("//componentSegment/wingFuelTanks | //componentSegment/wingFuselageAttachments | "
                           "//componentSegment/wingWingAttachments"):
        c.drop("S2", el, "refers to spar and rib definitions of the structure dropped by S1 (required references)")


def rule_spoilers(c):
    for sp in c.root.xpath("//controlSurfaces/spoilers/spoiler"):
        if sp.find("path") is None:
            c.drop("C1", sp, "3.5.1 spoilerType requires path; VAMPzero writes no spoiler deflection path")
    for sps in c.root.xpath("//controlSurfaces/spoilers"):
        if len(sps) == 0:
            c.drop("C1", sps, "empty after dropping its spoilers")


def rule_borders(c):
    for el in c.root.xpath("//controlSurfaces/*/*/outerShape/*[self::innerBorder or self::outerBorder]/*"):
        kind = BORDER_ISO.get(el.tag)
        if kind is None or len(el):
            continue
        cs = _ancestor(el, "componentSegment")
        text = el.text
        el.text = None
        child = _sub(el, kind, text)
        c.origin[child] = c.origin[el]
        _sub(el, "referenceUID", cs.get("uID"))
        c.record("C2", "convert", c.origin[el], cpacs3_path=c.path(child), values=[(kind, (text or "").strip()),
                 ("referenceUID", cs.get("uID"))], evidence="etaIsoLineType/xsiIsoLineType; coordinates computed on "
                 "the componentSegment by the VAMPzero export [VS]")


def rule_paths(c):
    for path in c.root.xpath("//controlSurfaces/*/*/path"):
        steps = path.find("steps")
        dev = path.getparent()
        if steps is None:
            continue
        items = []
        for st in steps.findall("step"):
            rd = st.find("relDeflection")
            items.append((st, rd))
        values = []
        try:
            values = [float(rd.text) for _, rd in items]
        except (AttributeError, TypeError, ValueError):
            values = None
        ok = values is not None and len(values) >= 2 and len(set(values)) == len(values) and min(values) <= 0 <= max(values)
        if not ok:
            c.drop("C3", dev, "deflection path cannot be expressed with 3.5.1 control parameters (relDeflection values "
                              "%r: need >= 2 unique values whose range contains 0)" % (values,))
            continue
        for st, rd in items:
            new = etree.Element("controlParameter")
            new.text = rd.text
            st.replace(rd, new)
            c.origin[new] = c.origin[rd]
            c.record("C3", "convert", c.origin[rd], cpacs3_path=c.path(new), values=[("controlParameter", rd.text)],
                     evidence="controlParameter documentation [VS]; successor of relDeflection [INF]")
        order = sorted(items, key=lambda it: float(it[0].find("controlParameter").text))
        if [it[0] for it in order] != [it[0] for it in items]:
            for st, _ in order:
                steps.append(st)            # re-append in ascending order
            c.record("C3", "reorder", c.path(steps), values=[("controlParameter order", [v for v in sorted(values)])],
                     evidence="3.5.1: steps sorted in ascending order of the control parameter [VS]")


def rule_tracks(c):
    for tr in c.root.xpath("//controlSurfaces/*/*/tracks/track"):
        dev = tr.getparent().getparent()
        eta = tr.find("eta")
        if eta is not None:
            pos = etree.Element("etaPosition")
            tr.replace(eta, pos)
            pos.append(eta)
            _sub(pos, "referenceUID", dev.get("uID"))
            c.record("C4", "convert", c.origin[eta], cpacs3_path=c.path(pos), values=[("eta", (eta.text or "").strip()),
                     ("referenceUID", dev.get("uID"))], evidence="controlSurfaceTrackTypeType/etaPosition: 'eta refers "
                     "to the control surface' [VS]")
        ts = tr.find("trackStructure")
        if ts is not None:
            c.drop("C4", ts, "trackStructure requires struts and jointPositions (no source) and refers to materials")
        act = tr.find("actuator")
        if act is not None:
            c.drop("C4", act, "track actuator refers to actuator and material definitions that VAMPzero does not write")
        # 3.5.1 order: etaPosition, trackType, trackSubType, actuator, trackStructure (xsd:all -> any order is valid)


def rule_device_parts(c):
    for el in c.root.xpath("//controlSurfaces/*/*/cruiseRollers | //controlSurfaces/*/*/actuators"):
        c.drop("C5", el, "requires material definitions or refers to actuators that VAMPzero does not define")


def rule_analyses(c):
    for el in c.root.xpath("/cpacs/vehicles/aircraft/model/analyses/aeroPerformanceMap"):
        c.drop("A1", el, "3.5.1 analyses/aeroPerformance/aeroMap requires name, boundaryConditions and an "
                         "aeroPerformanceMap with altitude, angleOfSideslip and coefficients; the CPACS 2 map holds only "
                         "the condition vectors (no coefficients, no altitude)")
    for el in c.root.xpath("/cpacs/vehicles/aircraft/model/analyses/massBreakdown"):
        rule_mass_breakdown(c, el)
    for el in c.root.xpath("/cpacs/vehicles/aircraft/model/analyses"):
        if len(el) == 0:
            c.drop("A2", el, "empty after A1/A2")


def _has_mass(el):
    """genericMassType content: a <mass> child with text."""
    m = el.find("mass") if el is not None else None
    return m is not None and bool((m.text or "").strip())


def rule_mass_breakdown(c, mb):
    """A2 with convention C1 (AT-0016): see the module docstring."""
    dm = mb.find("designMasses")
    tom = dm.find("mTOM/mass") if dm is not None else None
    missing = [p for p in MASS_REQUIRED if mb.find(p) is None]
    missing += ["designMasses/%s/mass" % t for t in ("mTOM", "mZFM", "mMLM") if dm is not None and
                not _has_mass(dm.find(t))]
    missing += ["%s/massDescription/mass" % p for p in MASS_REQUIRED[1:] if mb.find(p) is not None and
                not _has_mass(mb.find(p + "/massDescription"))]
    if dm is not None and dm.find("mMRM") is not None:
        missing.append("designMasses/mMRM already present (unexpected in a VAMPzero export)")
    if missing or tom is None:
        c.drop("A2", mb, "3.5.1 massBreakdown requires %s, missing in the intermediate; no value is invented "
                         "(convention C1 not applicable)" % ", ".join(missing or ["designMasses/mTOM/mass"]))
        return
    for p in MASS_OPTIONAL:
        for el in mb.findall(p):
            if not _has_mass(el.find("massDescription")):
                c.drop("A2", el, "3.5.1 requires %s/massDescription with a mass (the %s total), which the VAMPzero "
                                 "export does not write; no total is computed or invented; %s is optional" % (
                                     el.tag, el.tag, el.tag))
    mrm = _sub(dm, "mMRM")
    mrm.set("uID", "")                      # generated by U1, as the other massDescription uIDs of the export
    _sub(mrm, "description", MMRM_CONVENTION)
    mass = _sub(mrm, "mass", tom.text)
    c.origin[mass] = c.origin[tom]          # value oracle: mMRM/mass must equal the intermediate's mTOM/mass
    c.record("A2", "add", c.path(mrm), convention="C1", source=c.origin[tom],
             values=[("description", MMRM_CONVENTION), ("mass", (tom.text or "").strip())],
             evidence="owner choice C1 = (a) (AT-0016 header, DEC-0043); 3.5.1 designMassesType requires mMRM "
                      "(genericMassType: mass required, description optional) [VS]")


def conventions(tree):
    """The AeroTess conventions present in a CPACS 3.5.1 tree (JSON-able): C1 mMRM elements with the C1 text."""
    out = []
    for d in tree.xpath("/cpacs/vehicles/aircraft/model/analyses/massBreakdown/designMasses/mMRM/description"):
        if (d.text or "") == MMRM_CONVENTION:
            m = d.getparent()
            out.append({"id": "C1", "path": tree.getpath(m), "uID": m.get("uID"), "statement": MMRM_CONVENTION,
                        "mass": (m.findtext("mass") or "").strip(),
                        "value_source": "designMasses/mTOM/mass of the CPACS 2 intermediate (value oracle)",
                        "decision": "owner choice C1 = (a), AT-0016 header (DEC-0043)"})
    return out


def rule_global(c):
    """P1: CPACS 2 global/paxSeats and global/machCruise -> 3.5.1 requirement targets (identical documentation)."""
    g = c.root.find("vehicles/aircraft/model/global")
    if g is None:
        return
    for old, cont, new in (("paxSeats", "payload", "paxSeats"), ("machCruise", "performanceTargets", "cruiseMach")):
        el = g.find(old)
        if el is None:
            continue
        holder = g.find(cont)
        if holder is None:
            holder = _sub(g, cont)
        req = _sub(holder, new)
        g.remove(el)
        el.tag = "required"
        req.append(el)
        c.record("P1", "convert", c.origin[el], cpacs3_path=c.path(el), values=[("required", (el.text or "").strip())],
                 evidence="3.5.1 global/%s/%s documented as '%s' (requirementType: required value) [VS]; VAMPzero "
                          "writes the design requirement" % (cont, new, {"paxSeats": "Number of passenger seats",
                                                                        "cruiseMach": "Cruise Mach number"}[new]))


def rule_weight_balance(c):
    """W1: CPACS 2 coG/point with vector x/y/z ('a; b; ...') -> 3.5.1 coG point list (pointListType, >= 2 points), one
    point per vector item, x/y/z texts = the items (no value changed). Not applicable (vectors of unequal length, or
    fewer than 2 items) -> the coG element is dropped (optional)."""
    for cog in c.root.xpath("/cpacs/vehicles/aircraft/model/analyses/weightAndBalance//coG"):
        pts = cog.findall("point")
        if len(pts) != 1 or any(len(ch) for ch in pts[0]):
            continue
        comps = {}
        for ch in pts[0]:
            items = [v.strip() for v in (ch.text or "").split(";")]
            if items and items[-1] == "":
                items = items[:-1]
            comps[ch.tag] = (ch, items)
        n = {len(v[1]) for v in comps.values()}
        if len(n) != 1 or n.pop() < 2:
            c.drop("W1", cog, "coG vectors of unequal length or fewer than 2 items cannot form a 3.5.1 point list")
            continue
        count = len(next(iter(comps.values()))[1])
        old_point = pts[0]
        for i in range(count):
            p = etree.SubElement(cog, "point")
            if i == 0:
                c.origin[p] = c.origin[old_point]       # the first point continues the CPACS 2 point element
            for tag in ("x", "y", "z"):
                if tag in comps:
                    e = _sub(p, tag, comps[tag][1][i])
                    c.origin[e] = "%s#%d" % (c.origin[comps[tag][0]], i + 1)
        cog.remove(old_point)
        c.splits.append((cog, c.origin[cog]))
        c.record("W1", "convert", c.origin[cog], cpacs3_path=c.path(cog), values=[("points", count)],
                 evidence="3.5.1 weightAndBalanceCaseType/coG is pointListType (point x/y/z scalars); the CPACS 2 "
                          "vectors are split item by item [VS]")


def rule_landing_gear(c):
    for lg in c.root.xpath("/cpacs/vehicles/aircraft/model/landingGear"):
        c.drop("G1", lg, "3.5.1 landingGears/landingGear requires componentAssembly or totalLength (no source; "
                         "AT-0016 static search: no VAMPzero parameter defines a landing-gear length)")


def rule_engines(c):
    defs = c.root.xpath("/cpacs/vehicles/engines/engine")
    refs = c.root.xpath("/cpacs/vehicles/aircraft/model/engines/engine/engineUID")
    targets = {(r.text or "").strip() for r in refs}
    if len(defs) == 1 and len(targets) == 1 and not (defs[0].get("uID") or "").strip():
        new = targets.pop()
        defs[0].set("uID", new)
        c.record("E1", "uid-retarget", defs[0], values=[("uID", new)], evidence="single engine definition; the engine "
                 "position's engineUID '%s' was written by Vampzero.setUIDs (VAMPzero/__init__.py:267) [VS]" % new)
    for el in c.root.xpath("/cpacs/vehicles/aircraft/model/engines/engine | /cpacs/vehicles/engines/engine"):
        if el.find("name") is None and el.get("uID"):
            n = _sub(el, "name", el.get("uID"), 0)
            c.record("E1", "add", c.path(n), values=[("name", el.get("uID"))],
                     evidence="name is required; no source except the element's own uID")


def rule_pylons(c):
    for p in c.root.xpath("/cpacs/vehicles/aircraft/model/enginePylons/enginePylon"):
        if p.find("transformation") is None:
            t = _sub(p, "transformation")
            c.record("E2", "add", c.path(t), values=[], evidence="transformation is required; minimal schema-valid "
                     "form (empty; no values written)")


def rule_uids(c, optional_uid_tags):
    """U1: empty/non-NCName/duplicate uIDs."""
    seen = collections.Counter(el.get("uID") for el in c.root.iter() if el.get("uID"))
    taken = set(seen)
    counters = collections.Counter()
    for el in c.root.iter():
        uid = el.get("uID")
        if uid is None:
            continue
        bad = (not uid) or not NCNAME.match(uid) or seen[uid] > 1
        if not bad:
            continue
        if not uid and el.tag in optional_uid_tags:
            del el.attrib["uID"]
            c.record("U1", "uid-remove-empty", el, evidence="uID is optional for <%s> in 3.5.1" % el.tag)
            continue
        if seen[uid] > 1 and uid and NCNAME.match(uid):
            seen[uid] -= 1           # keep the first occurrence, rename the later ones
        anc = el.getparent()
        while anc is not None and not (anc.get("uID") and NCNAME.match(anc.get("uID"))):
            anc = anc.getparent()
        base = "%s_%s" % (anc.get("uID") if anc is not None else "cpacs", el.tag)
        while True:
            counters[base] += 1
            new = "%s%d" % (base, counters[base])
            if new not in taken:
                break
        taken.add(new)
        el.set("uID", new)
        c.record("U1", "uid-generate", el, values=[("old", uid), ("new", new)],
                 evidence="uID required (xsd:ID); generated from the nearest ancestor uID and the element name")


def idref_elements(root):
    out = []
    for el in root.iter():
        if not isinstance(el.tag, str) or len(el):
            continue
        if el.tag.endswith("UID") or el.tag in IDREF_NAMES_SIMPLE:
            out.append(el)
    return out


def rule_references(c):
    ids = {el.get("uID") for el in c.root.iter() if el.get("uID")}
    for el in idref_elements(c.root):
        v = (el.text or "").strip()
        if v in ids:
            continue
        c.drop("R1", el, "reference '%s' has no uID target in the document" % v)
