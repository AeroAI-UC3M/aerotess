"""Parameter catalogue of AeroTESS and its HTML browser.

collect(input_xml, workdir)            runs the installed package once in a child process and returns plain data
check(catalogue, notes)                the editorial notes still fit the code (raises CatalogueError)
check_links(catalogue, issue_links)    every link names a parameter that exists and an anchor that is allowed
render(catalogue, notes, issue_links, model_links)  the HTML fragment (no html, head or body element); model_links: the pages with the equations

The catalogue holds the texts of the code literally (only line breaks inside a paragraph are joined). Everything
editorial happens in render(): the notes, which source texts count as sources, the names of persons left out. The
catalogue itself holds names of persons (author fields, texts), so do not publish it as a file.
Standard library only; the child process also needs the installed `aerotess` package (its run needs numpy and lxml).

    python -I aerotess_parameters.py INPUT.xml WORKDIR OUT.html [CATALOGUE.json]     (notes and links next to this file)
"""
import csv
import html
import inspect
import json
import os
import re
import subprocess
import sys

EDITION = "corrected"                                     # the default edition: the one the browser describes
PACKAGE = "aerotess.%s.AircraftTypes.Conventional." % EDITION
BASE = "aerotess.%s.Handler.Parameter" % EDITION
NEW_INPUTS = "aerotess.%s._physics" % EDITION             # the parameters that the original program does not have
STATUS = {"fix": "input", "calc": "calculated", "init": "start value"}
MISSING = "not stated in the code"

COMPONENTS = {
    "aircraft": "Aircraft", "atmosphere": "Atmosphere", "engine": "Engine", "fuel": "Fuel", "fuselage": "Fuselage",
    "htp": "Horizontal tail", "htpairfoil": "Horizontal tail, airfoils", "elevator": "Elevator",
    "landingGear": "Landing gear", "payload": "Payload", "pylon": "Pylon", "strut": "Strut",
    "strutrootairfoil": "Strut, root airfoil", "struttipairfoil": "Strut, tip airfoil", "systems": "Systems",
    "tool": "Entries for the output file", "vtp": "Vertical tail", "vtpairfoil": "Vertical tail, airfoils",
    "rudder": "Rudder", "wing": "Wing", "aileron": "Aileron", "wingrootairfoil": "Wing, root airfoil",
    "wingtipairfoil": "Wing, tip airfoil", "flap": "Flaps", "slat": "Slats", "spoiler": "Spoilers"}
DISCIPLINES = {
    "Aerodynamic": "Aerodynamics", "CoG": "Centre of gravity", "Crew": "Crew", "DOC": "Operating cost",
    "Inertia": "Moments of inertia", "Mass": "Mass", "Parameter": "Identifier", "Performance": "Performance",
    "Sizing": "Sizing", "Atmosphere": "Atmosphere", "Propulsion": "Propulsion", "Geometry": "Geometry",
    "Cabin": "Cabin", "Position": "Position", "CPACS": "Geometry for the CPACS output", "Tool": "Output file",
    "Aircraft": "General", "Htp": "General", "Vtp": "General", "Wing": "General", "Strut": "General"}

# Texts in a "Source" field that name no source. They are shown as "not stated".
NOT_A_SOURCE = (
    "me", "Missing Source", "Eurequa", "Discussion at DLR-LY", "Daniel Boehnke", "Daniel's Thesis", "boeh_da",
    "Simple Geometry based on phi and dihedral")
# Sources that are not published works, or that the code names only by a person: shown without the name of the person.
REWRITTEN_SOURCES = {
    "Patrick Goden, Technische Universitaet Hamburg Harburg, Master Thesis":
        "Master's thesis, Technische Universitaet Hamburg Harburg (the code gives no title and no year)",
    "adapted from DLR-LY-IL Performance Tool, J. Fuchte, 2011": "adapted from DLR-LY-IL Performance Tool, 2011",
    "adapted from DLR-LY-IL Cabin Tool, J. Fuchte, 2011": "adapted from DLR-LY-IL Cabin Tool, 2011",
    "Adapted from DLR-Cabin tool, J. Fuchte": "Adapted from DLR-Cabin tool",
    "adapted from DLR-LY-IL DOC Tool, S. Langhans, 2010": "adapted from DLR-LY-IL DOC Tool, 2010",
    "T.Klimmek, EngineData_Statistics.xls": "EngineData_Statistics.xls (a data file)",
    "T.Klimmek. EngineData_Statistics.xls": "EngineData_Statistics.xls (a data file)",
    "Schwerpunkt Abschaetzungen, T. Pfeiffer, DLR-LY, 2011": "Schwerpunkt Abschaetzungen, DLR-LY, 2011",
    "Source: Jenkinson, Civil Jet Aircraft Design, 1999": "Jenkinson, Civil Jet Aircraft Design, 1999"}
# Sentences that name a person outside a published source: (text in the code, text on the page).
NAMES_LEFT_OUT = (
    ("This is a simplified version of Joerg Fuchte's implementation.",
     "This is a simplified version of another implementation."),
    ("This class was mostly adapted from Daniel Boehnke's oswald class. ", ""),
    ("using the cabin design tool from J. Fuchte, DLR-LY-IL", "using the cabin design tool of DLR-LY-IL"))
# A sentence that the code never finished.
UNFINISHED = ("calculates the",)

LIMITATIONS, CORRECTIONS = "limitations.html#", "corrected-edition.html#"
ANCHORS = (
    "fix-bounds", "fix-rounding", "fix-oswald-factor", "fix-best-lift", "fix-flap-drag", "fix-gear-drag", "fix-hot-day", "fix-air-density",
    "fix-flap-lift", "fix-stall-margins", "fix-field-length-thrust", "fix-calculated-field-length", "fix-air-flow", "fix-climb-consumption",
    "fix-contingency", "fix-installed-engine", "fix-take-off-fuel", "fix-climb-speed", "fix-cruise-time", "fix-landing-mass", "fix-nose-gear",
    "fix-gear-mass", "fix-operator-items", "fix-fuselage-shape", "fix-t-tail", "fix-factors", "fix-tail-geometry", "fix-mean-chord",
    "fix-wing-position", "fix-centres-of-gravity", "fix-neutral-point", "fix-fuel-price", "fix-engine-price", "fix-reserve-fuel",
    "fix-strut-section", "fix-control-surfaces", "fix-file-parts",
    "lim-thrust", "lim-bypass", "lim-tanks", "lim-more-engines", "lim-drawn-fuselage", "lim-slender-wing", "err-drawn-wing", "lim-engine-position", "lim-static-margin", "lim-field-length", "lim-heavy",
    "lim-small", "lim-rear-pylon", "lim-gear-wing", "lim-depreciation",
    "care-names", "care-factor", "care-bypass", "care-mach-altitude", "care-temperature", "care-thrust", "care-classes", "care-contingency",
    "care-fixed-mass", "care-field-length", "care-too-many-inputs", "care-slats", "care-twist", "care-wing-shape")
RELATIONS = {"changed": "Changed", "weak": "Weak point", "care": "Needs care"}


def address(anchor):
    return (CORRECTIONS if anchor.startswith("fix-") else LIMITATIONS) + anchor


NOTE_FIELDS = ("description", "unit", "wiki")            # and "method:<name of the method>"


class CatalogueError(Exception):
    """The run failed, or the notes or links no longer fit the code."""


# --------------------------------------------------------------------------------------------- texts of the code
FIELD = re.compile(r"^(\s*)(?:[:@](Unit|Source|Author|Wiki|return|param|Discipline|Method|note|todo)\b[^:\[]*?:?"
                   r"|(Source|Author):)(?:\s+|(?=\[)|$)(.*)$", re.I)
DIRECTIVE = re.compile(r"^(\s*)\.\.\s*(todo|note|deprecated)\s*:{0,2}\s*(.*)$|^(\s*)(todo)::\s*$", re.I)


def squeeze(text):
    return " ".join(text.split())


def parse_doc(doc):
    """Split a docstring into {'text', 'unit' (None: no field), 'source', 'author', 'wiki', 'todo'}. The text keeps its
    paragraphs (blank line between them) and list items (one per line). A deeper indented line continues a source."""
    out = {"text": "", "unit": None, "source": [], "author": [], "wiki": [], "todo": False}
    blocks, current = [], []
    lines = inspect.cleandoc(doc or "").splitlines()
    i = 0

    def indent(s):
        return len(s) - len(s.lstrip())

    def flush():
        if current:
            blocks.append(" ".join(current))
            current.clear()

    while i < len(lines):
        line = lines[i]
        i += 1
        d = DIRECTIVE.match(line)
        if d:
            flush()
            kind, level = (d[2] or d[5]).lower(), len(d[1] if d[1] is not None else d[4])
            body = [d[3]] if d[3] else []
            while i < len(lines) and (not lines[i].strip() or indent(lines[i]) > level):
                body.append(lines[i].strip())
                i += 1
            if kind == "todo":                                   # notes of the developers to themselves: only a flag
                out["todo"] = True
            else:
                words = squeeze(" ".join(body))
                blocks.append(("Note: " if kind == "note" else "Deprecated since version ") + words)
            continue
        f = FIELD.match(line)
        if f:
            flush()
            name, value = (f[2] or f[3]).lower(), f[4].strip()
            while i < len(lines) and lines[i].strip() and indent(lines[i]) > len(f[1]) and not FIELD.match(lines[i]):
                value += " " + lines[i].strip()
                i += 1
            if name == "unit":
                out["unit"] = value
            elif name in ("source", "author", "wiki"):
                if value:
                    out[name].append(squeeze(value))
            elif name in ("todo", "note"):
                out["todo"] = True
            continue
        if not line.strip():
            flush()
        elif re.match(r"^\s*\*\s*\S", line) and not re.match(r"^\s*\*[^*\s][^*]*\*", line):
            flush()
            current.append("* " + line.strip().lstrip("*").strip())
        else:
            current.append(squeeze(line))
    flush()
    text = ""
    for b in blocks:
        text += ("\n" if text and b.startswith("* ") and text.splitlines()[-1].startswith("* ") else "\n\n" if text else "") + b
    out["text"] = text
    return out


# --------------------------------------------------------------------------------------------- the run (child process)
def _child(input_xml, out_dir, result):
    """Run the installed package; write the raw records of the converged design point, before any output is written.
    The names of the calculation methods that ran are observed with sys.monitoring, which changes nothing in the run."""
    import ast
    from aerotess import runner
    from aerotess.corrected.Handler.Component import component
    from aerotess.corrected.Handler.Parameter import parameter

    last = {}                                                    # id(parameter) -> methods run in its last calculation
    mon, tool = sys.monitoring, sys.monitoring.PROFILER_ID
    mon.use_tool_id(tool, "aerotess_parameters")
    watched = set()

    def started(code, _offset):
        frame = sys._getframe(1)
        me = frame.f_locals.get("self")
        if frame.f_back is not None and frame.f_back.f_code.co_name == "performCalc":
            last[id(me)] = []
        last.setdefault(id(me), []).append(code.co_name)

    def watch():
        todo = [parameter]
        while todo:
            c = todo.pop()
            todo += c.__subclasses__()
            for n, f in vars(c).items():
                if c is not parameter and n.startswith("calc") and inspect.isfunction(f) and f.__code__ not in watched:
                    watched.add(f.__code__)
                    mon.set_local_events(tool, f.__code__, mon.events.PY_START)

    mon.register_callback(tool, mon.events.PY_START, started)
    facts, trees = {}, {}

    def method_facts(f):
        if f.__name__ == "<lambda>":                             # a new input without a calculation (NEW_INPUTS)
            return {"empty": True, "constant": False}
        if f not in facts:
            path = f.__code__.co_filename
            if path not in trees:
                with open(path, encoding="utf-8") as h:
                    trees[path] = [n for n in ast.walk(ast.parse(h.read())) if isinstance(n, ast.FunctionDef)]
            node = next(n for n in trees[path] if (n.name, n.lineno) == (f.__name__, f.__code__.co_firstlineno))
            body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant))]
            live = [s for s in body if not (isinstance(s, ast.Expr) and ast.unparse(s).startswith("self.setDeviation("))]
            constant = (len(live) >= 1 and isinstance(live[0], ast.Return) and live[0].value is not None and
                        not any(isinstance(n, ast.Call) or (isinstance(n, ast.Name) and n.id == "self")
                                for n in ast.walk(live[0].value)))
            facts[f] = {"empty": all(isinstance(s, ast.Pass) for s in body), "constant": constant}
        return facts[f]

    def methods(cl):
        found = {}
        for c in cl.__mro__:
            if c is parameter:
                break
            for n, f in vars(c).items():
                if n.startswith("calc") and inspect.isfunction(f) and n not in found:
                    found[n] = f
        reach, todo = [], ["calc"] if "calc" in found else []
        while todo:
            n = todo.pop(0)
            reach.append(n)
            todo += [m for m in found[n].__code__.co_names if m in found and m not in reach and m not in todo]
        order = sorted(found, key=lambda n: (n != "calc", n not in reach, found[n].__code__.co_firstlineno))
        return [dict(name=n, doc=found[n].__doc__ or "", reachable=n in reach, **method_facts(found[n])) for n in order]

    records, tree = [], []

    def default_of(cl):
        p = inspect.signature(cl.__init__).parameters.get("value")
        return None if cl is parameter or p is None or p.default is p.empty else repr(p.default)

    def walk(c, path, used):
        attrs = sorted(c.__dict__, key=str.lower)                # the order of component.getParameters
        home = type(c).__module__.rsplit(".", 1)[0]
        switch = getattr(c, "active", None)
        used = used and not (isinstance(switch, parameter) and not dict.__getitem__(switch, "value"))
        own = [(n, getattr(c, n)) for n in attrs if isinstance(getattr(c, n), parameter)]
        tree.append({"id": c.id, "path": path, "entries": len(own), "used": used})
        for n, v in own:
            cl = type(v)
            value = dict.__getitem__(v, "value")
            records.append({
                "name": v.longName, "attribute": n, "component": c.id, "path": path, "used": used,
                "module": cl.__module__, "own_class": cl is not parameter, "home": home,
                "folder": dict.__getitem__(v, "discipline"),
                "unit": dict.__getitem__(v, "unit"), "status": dict.__getitem__(v, "status"),
                "value": runner.writers.py2_str(value.real if isinstance(value, complex) else value),
                "default": default_of(cl), "doc": (cl.__doc__ or "") if cl is not parameter else "",
                "methods": methods(cl), "ran": list(dict.fromkeys(last.get(id(v), []))), "object": v})
        for n in attrs:
            x = getattr(c, n)
            if isinstance(x, component) and x.level > c.level:
                walk(x, path + [n], used)

    original_status, original_create = runner.writers.write_statuses, runner.importlib.import_module

    def import_module(*a, **k):
        m = original_create(*a, **k)
        watch()
        return m

    def write_statuses(aircraft, path):
        mon.set_events(tool, 0)
        for code in watched:
            mon.set_local_events(tool, code, 0)
        walk(aircraft, ["aircraft"], True)
        same = [r.pop("object") for r in records]
        if [id(x) for x in same] != [id(x) for x in aircraft.getParameters(True)]:
            raise RuntimeError("the walk through the components differs from getParameters")
        return original_status(aircraft, path)

    runner.importlib.import_module = import_module
    runner.writers.write_statuses = write_statuses
    code = runner.run(input_xml, out_dir, edition=EDITION)[0]
    with open(result, "w", encoding="utf-8") as f:
        json.dump({"exit": code, "tree": tree, "records": records}, f)


def _run(input_xml, workdir):
    """One child process; everything it writes stays inside workdir, which must not hold an earlier run."""
    workdir = os.path.abspath(workdir)
    tmp, out, raw = (os.path.join(workdir, n) for n in ("tmp", "run", "raw.json"))
    os.makedirs(tmp)
    env = dict(os.environ, TMPDIR=tmp, TEMP=tmp, TMP=tmp)
    p = subprocess.run([sys.executable, "-I", "-B", os.path.abspath(__file__), "--child", os.path.abspath(input_xml), out, raw],
                       env=env, cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
    if p.returncode or not os.path.isfile(raw):
        raise CatalogueError("the run failed (exit %s):\n%s" % (p.returncode, p.stdout.decode("utf-8", "replace")[-4000:]))
    with open(raw, encoding="utf-8") as f:
        data = json.load(f)
    if data["exit"] != 0:
        raise CatalogueError("the run did not converge (status %s)" % data["exit"])
    with open(os.path.join(out, "aerotess.m"), encoding="utf-8") as f:
        data["m"] = [line.rstrip("\n").rstrip(";").split("=", 1) for line in f if "=" in line]
    with open(os.path.join(out, "statuses.csv"), encoding="utf-8", newline="") as f:
        data["statuses"] = list(csv.DictReader(f))
    with open(os.path.join(out, "run_summary.json"), encoding="utf-8") as f:
        summary = json.load(f)
    data["label"], data["given"] = summary["label"], [x["target"] for x in summary["toolspecific_inputs"]]
    return data


def _values(records, lines):
    """The value of every record as written in aerotess.m. The export adds entries of its own, some with a name that
    exists already, so the lines are matched in order; a line that fits no record is an entry of the export."""
    values, k, extra = [], 0, []
    for r in records:
        want = "'%s'" % r["value"]
        while k < len(lines) and not (lines[k][0] == r["name"] and
                                      (not lines[k][1].startswith("'") or lines[k][1] == want)):
            extra.append(lines[k][0])
            k += 1
        if k == len(lines):
            raise CatalogueError("no line of aerotess.m for %s" % r["name"])
        values.append(lines[k][1])
        k += 1
    return values, extra + [n for n, _ in lines[k:]]


# --------------------------------------------------------------------------------------------- catalogue
def collect(input_xml, workdir):
    """Run the installed package once on input_xml and return the catalogue (see the module docstring). workdir must be
    new or empty; it keeps the outputs of the run."""
    data = _run(input_xml, workdir)
    records = data["records"]
    if [(r["name"], r["status"]) for r in records] != [(s["longName"], s["status"]) for s in data["statuses"]]:
        raise CatalogueError("statuses.csv does not fit the parameters found")
    values, extra = _values(records, data["m"])
    order, components, merged, raw = [], {}, {}, {}
    for t in data["tree"]:
        c = components.get(t["id"])
        if c is None:
            order.append(t["id"])
            components[t["id"]] = c = {"id": t["id"], "paths": [], "entries": 0, "names": 0, "used": False,
                                       "parent": None}
        c["paths"].append("/".join(t["path"]))
        c["entries"] += t["entries"]
        c["used"] = c["used"] or t["used"]
    by_path = {p: c for c in components.values() for p in c["paths"]}
    for c in components.values():
        up = c["paths"][0].rpartition("/")[0]
        c["parent"] = by_path[up]["id"] if up else None
    for r, value in zip(records, values):
        path = "/".join(r["path"])
        inst = {"path": path, "attribute": r["attribute"], "status": STATUS[r["status"]], "value": value}
        same = [r[k] for k in ("component", "module", "unit", "default", "doc", "methods", "ran", "used")]
        if r["name"] in merged:
            if raw[r["name"]] != same:
                raise CatalogueError("two different parameters have the name %s" % r["name"])
            merged[r["name"]]["instances"].append(inst)
            continue
        raw[r["name"]] = same
        doc = parse_doc(r["doc"])
        module = r["module"][len(PACKAGE):] if r["module"].startswith(PACKAGE) else r["module"]
        folder = module.split(".")[-2] if r["own_class"] and r["module"] != NEW_INPUTS else r["folder"]
        if module.startswith("Atmosphere."):
            folder = "Atmosphere"
        home = r["home"][len(PACKAGE):]
        shared = module.split(".")[0] if r["own_class"] and r["module"] != NEW_INPUTS and not module.startswith(home + ".") else None
        merged[r["name"]] = {
            "name": r["name"], "component": r["component"], "discipline": folder, "module": module,
            "own_class": r["own_class"], "shared_from": shared, "unit": r["unit"], "unit_in_text": doc["unit"],
            "status": STATUS[r["status"]], "in_input_file": r["name"] in data["given"], "used": r["used"],
            "default": (value if r["status"] == "init" else None) if r["module"] == NEW_INPUTS else r["default"], "description": doc["text"], "source": doc["source"], "author": doc["author"], "wiki": doc["wiki"],
            "todo": doc["todo"], "ran": r["ran"], "instances": [inst],
            "methods": [dict(name=m["name"], reachable=m["reachable"], empty=m["empty"], constant=m["constant"],
                             **{k: v for k, v in parse_doc(m["doc"]).items() if k != "unit"}) for m in r["methods"]]}
    rank = {c: i for i, c in enumerate(order)}
    params = sorted(merged.values(), key=lambda p: (rank[p["component"]], p["name"].lower(), p["name"]))
    for p in params:
        components[p["component"]]["names"] += 1
    return {"program": data["label"], "entries": len(records),
            "names": len(params), "components": [components[c] for c in order],
            "added_by_export": sorted(set(extra) - set(merged)), "parameters": params}


# --------------------------------------------------------------------------------------------- notes and links
def _field_text(p, field):
    if field in ("description", "unit"):
        return p[field]
    if field == "wiki":
        return " ".join(p["wiki"])
    kind, _, name = field.partition(":")
    for m in p["methods"]:
        if kind == "method" and m["name"] == name:
            return m["text"]
    return None


def check(catalogue, notes):
    """Every note names a parameter that exists, and the text it replaces is literally in the code: a part of the text,
    or an empty text only where the code has none. Raises CatalogueError with all the problems."""
    params = {p["name"]: p for p in catalogue["parameters"]}
    bad, seen = [], set()
    for n in notes["notes"]:
        if not n["id"] or n["id"] in seen or not n["why"].strip() or not n["evidence"] or not n["items"]:
            bad.append("note %r: id, reason, evidence and items are needed, and the id must be unique" % n["id"])
        seen.add(n["id"])
        for item in n["items"]:
            name, field, code = item["parameter"], item.get("field", n.get("field")), item["code"]
            where = "note %s, %s, %s" % (n["id"], name, field)
            if name not in params:
                bad.append(where + ": no such parameter")
                continue
            text = _field_text(params[name], field)
            if text is None:
                bad.append(where + ": no such text")
            elif not code and text:
                bad.append(where + ": the code has a text here")
            elif squeeze(text).count(squeeze(code)) != 1 and code:
                bad.append(where + ": %r is not (exactly once) in the code" % code)
            if (name, field, code) in seen:
                bad.append(where + ": twice")
            seen.add((name, field, code))
    if bad:
        raise CatalogueError("\n".join(bad))


def check_evidence(notes, package_dir):
    """Every evidence line of the notes ('file:line' and the literal code) is still in the installed package."""
    bad = []
    for n in notes["notes"]:
        for e in n["evidence"]:
            path, line = e["at"].rsplit(":", 1)
            f = os.path.join(package_dir, *path.split("/"))
            try:
                with open(f, encoding="utf-8") as h:
                    text = h.read().splitlines()[int(line) - 1]
            except (OSError, IndexError) as x:
                bad.append("%s: %s (%s)" % (n["id"], e["at"], type(x).__name__))
                continue
            if squeeze(e["code"]) not in squeeze(text):
                bad.append("%s: %s holds %r" % (n["id"], e["at"], text.strip()))
    if bad:
        raise CatalogueError("\n".join(bad))


def check_links(catalogue, issue_links):
    names = {p["name"] for p in catalogue["parameters"]}
    bad = ["no such parameter: %s" % n for n in issue_links if n not in names]
    for n, links in issue_links.items():
        for x in links:
            if x["anchor"] not in ANCHORS or x["relation"] not in RELATIONS or not x["label"].strip():
                bad.append("%s: %r" % (n, x))
    if bad:
        raise CatalogueError("\n".join(bad))


def check_model_links(catalogue, model_links):
    names = {p["name"] for p in catalogue["parameters"]}
    bad = ["%s: no such parameter: %s" % (page, n) for page, x in model_links.items() for n in x["parameters"] if n not in names]
    bad += ["no title: " + page for page, x in model_links.items() if not x["title"].strip()]
    if bad:
        raise CatalogueError("\n".join(bad))


# --------------------------------------------------------------------------------------------- what the page says
def classify_source(text):
    """('none' | 'rewritten' | 'stated', text for the page)"""
    if text in NOT_A_SOURCE:
        return "none", ""
    if text in REWRITTEN_SOURCES:
        return "rewritten", REWRITTEN_SOURCES[text]
    return "stated", text


def shown_sources(texts):
    return [s for k, s in map(classify_source, texts) if k != "none"]


def reachable_sources(p):
    """Texts in the source fields that hold for the value: those of the parameter itself, of `calc` and of the methods
    that `calc` can choose. Methods that the program never calls do not count."""
    return list(dict.fromkeys(p["source"] + [s for m in p["methods"] if m["reachable"] for s in m["source"]]))


def unit_of(p):
    """(short text, long text, state) for the unit. States: stated, in_text, empty, missing."""
    raw = p["unit_in_text"]
    inner = None if raw is None else raw.strip().strip("[]'").strip()
    if p["unit"] and p["unit"] != "-":
        extra = ""
        if raw is not None and inner != p["unit"]:
            extra = " The description in the code says %s." % (raw or "nothing")
        return p["unit"], p["unit"] + ("." + extra if extra else ""), "stated"
    if inner and inner != "-":
        return inner, inner + " (from the description in the code; the parameter itself has no unit)", "in_text"
    if p["unit"] == "-" or (raw is not None and raw.strip()):
        mark = raw.strip() if raw and raw.strip() else "-"
        return mark, mark + " in the code: it states no unit here", "empty"
    return "", MISSING, "missing"


def unit_conflicts(catalogue):
    """Parameters whose two units differ: (name, unit of the parameter, unit in the description)."""
    return [(p["name"], p["unit"], p["unit_in_text"]) for p in catalogue["parameters"]
            if p["unit"] and p["unit_in_text"] is not None and p["unit_in_text"].strip()
            and p["unit_in_text"].strip().strip("[]'").strip() != p["unit"]]


def _clean(text):
    for old, new in NAMES_LEFT_OUT:
        text = text.replace(old, new)
    return text.strip()


def _esc(text):
    return html.escape(str(text), quote=True)


URL = re.compile(r"https?://[^\s<>\"']+")


EMPHASIS = re.compile(r"(?<![\w*])\*(\w(?:[^*\n]*\w)?)\*(?![\w*])")     # *word*, but not a*b*c


def _inline(text, names):
    """Escape; *x* becomes emphasis; :ref:`x` and `x` become code, with a link when x is a parameter of the page."""
    def ref(m):
        x = m[1]
        return '<a href="#%s"><code>%s</code></a>' % (x, x) if x in names else "<code>%s</code>" % x
    return EMPHASIS.sub(r"<em>\1</em>", re.sub(r"(?::ref:)?`([^`\n]+)`", ref, _esc(text)))


def _blocks(text, names):
    out, items = [], []
    for para in text.split("\n"):
        if para.startswith("* "):
            items.append("<li>%s</li>" % _inline(para[2:], names))
            continue
        if items:
            out.append("<ul>%s</ul>" % "".join(items))
            items = []
        if para.strip():
            out.append("<p>%s</p>" % _inline(para, names))
    if items:
        out.append("<ul>%s</ul>" % "".join(items))
    return "".join(out)


def _link_urls(text):
    """Escape a source and turn an address written in the code into a link."""
    out, at = [], 0
    for m in URL.finditer(text):
        url = m[0].rstrip(".,;")
        out.append(_esc(text[at:m.start()]))
        out.append('<a href="%s" rel="noopener noreferrer">%s</a>' % (_esc(url), _esc(url)))
        at = m.start() + len(url)
    return "".join(out) + _esc(text[at:])


def _short(text, limit=130):
    """First sentence of the first paragraph, for the summary line."""
    first = text.split("\n")[0].strip()
    m = re.match(r"(.{12,}?[a-z)\]%0-9]{2}\.)\s+[A-Z(]", first)
    first = (m[1] if m else first).replace("`", "")
    first = EMPHASIS.sub(r"\1", first.replace(":ref:", ""))
    if len(first) > limit:
        first = first[:limit].rsplit(" ", 1)[0].rstrip(",;:") + " …"
    return first.rstrip(":")


class _Page:
    def __init__(self, catalogue, notes, issue_links, model_links):
        self.cat, self.notes, self.links, self.models = catalogue, notes["notes"], issue_links, model_links
        self.names = {p["name"] for p in catalogue["parameters"]}
        self.components = {c["id"]: c for c in catalogue["components"]}
        self.by = {}
        for i, n in enumerate(self.notes, 1):
            for item in n["items"]:
                self.by.setdefault((item["parameter"], item.get("field", n.get("field"))), []).append((i, item))

    def corrected(self, p, field, text):
        """(text for the page, [(number of the note, item)])"""
        hits = self.by.get((p["name"], field), [])
        flat = text
        for _, item in hits:
            if item["code"]:
                pattern = r"\s+".join(map(re.escape, item["code"].split()))
                flat = re.sub(pattern, lambda m, s=item["shown"]: s, flat, count=1)
            else:
                flat = item["shown"]
        return flat, hits

    def mark(self, hits):
        """The visible mark, the original text and the link to the note."""
        out = []
        for number, item in hits:
            code = _clean(item["code"])
            out.append('<p class="atp-fix"><strong>Corrected.</strong> %s <a href="#atp-note-%d">Why (note %d)</a></p>' % (
                "The code says: <q>%s</q>" % _esc(code) if code else "The code says nothing here.", number, number))
        return "".join(out)

    def status(self, p):
        """(key for the filter, chip, sentence)"""
        if not p["used"]:
            return "unused", "not used in this example", "Not used: the example has no strut, so the value has no meaning."
        if p["status"] == "input" and p["in_input_file"]:
            return "input", "input", "Input: given in the input file of the example."
        if p["status"] == "input":
            return "fixed", "fixed by the program", "Fixed by the program; it is not in the input file of the example."
        if p["status"] == "start value":
            return "start", "start value", "Start value, not calculated in this example."
        if all(m["empty"] for m in p["methods"] if m["reachable"]):
            return "calc", "calculated", "Marked as calculated by the program, but this parameter has no formula of its own."
        return "calc", "calculated", "Calculated."

    def sources(self, texts):
        shown = shown_sources(texts)
        if not shown:
            return '<span class="atp-none">%s</span>' % MISSING
        if len(shown) == 1:
            return '<span class="atp-src">%s</span>' % _link_urls(shown[0])
        return "<ul>%s</ul>" % "".join('<li class="atp-src">%s</li>' % _link_urls(s) for s in shown)

    def method(self, p, m, heading):
        text, hits = self.corrected(p, "method:" + m["name"], _clean(m["text"]) if m["text"] else "")
        if not text:
            body = '<p class="atp-none">The code gives no text for this method.</p>'
        elif text in UNFINISHED:
            body = '<p class="atp-none">The text in the code is unfinished: <q>%s</q></p>' % _esc(text)
        else:
            body = _blocks(text, self.names)
        extra = ""
        if m["empty"]:
            extra = "<p>This method is empty: the code has no formula here.</p>"
        elif m["constant"]:
            extra = "<p>The method returns a fixed value.</p>"
        elif m["todo"]:
            extra = "<p>The code marks this method as unfinished.</p>"
        src = "" if m["empty"] and not m["source"] else "<div>Source: %s</div>" % self.sources(m["source"])
        return '<div class="atp-m"><h3>%s <code>%s</code></h3>%s%s%s%s</div>' % (
            heading, _esc(m["name"]), body, self.mark(hits), extra, src)

    def methods(self, p):
        if not p["methods"]:
            return "<p>This parameter has no formula of its own: it keeps the value that the program gives it.</p>"
        by = {m["name"]: m for m in p["methods"]}
        ran = [n for n in p["ran"] if n in by]
        main = [by["calc"]] if "calc" in by else []
        main += [by[n] for n in ran if n != "calc"]
        choice = [m for m in p["methods"] if m["reachable"] and m not in main]
        rest = [m for m in p["methods"] if not m["reachable"] and m not in main]
        out = []
        for m in main:
            used = m["name"] in ran and m["name"] != "calc"
            out.append(self.method(p, m, "Used in this example:" if used else "Method"))
        for title, group in (("Other methods that <code>calc</code> can choose", choice),
                             ("Methods in the code that the program does not call", rest)):
            if group:
                out.append('<details class="atp-more"><summary>%s (%d)</summary>%s</details>' % (
                    title, len(group), "".join(self.method(p, m, "Method") for m in group)))
        return "".join(out)

    def value(self, p):
        vals = list(dict.fromkeys(i["value"] for i in p["instances"]))
        return vals[0] if len(vals) == 1 else "%d entries" % len(p["instances"])

    def entry(self, p):
        name, inst = p["name"], p["instances"]
        key, chip, sentence = self.status(p)
        desc, dhits = self.corrected(p, "description", _clean(p["description"]))
        unit_short, unit_long, state = unit_of(p)
        fixed_unit, uhits = self.corrected(p, "unit", p["unit"])
        if uhits:
            unit_short, unit_long = fixed_unit, fixed_unit
        links = self.links.get(name, [])
        peer = "wing." + name.split(".", 1)[1]
        shared = p["shared_from"] == "Wing" and peer in self.names
        noted = any(k[0] == name for k in self.by)
        no_source = not shown_sources(reachable_sources(p))
        attrs = list(dict.fromkeys(i["attribute"] for i in inst if i["attribute"] != name.split(".", 1)[1]))
        chips = ['<span class="atp-chip atp-%s">%s</span>' % (key, chip)]
        relation = {x["relation"] for x in links}
        if relation & {"weak", "care"}:
            chips.append('<span class="atp-chip atp-err">%s</span>' % ("weak point" if "weak" in relation else "needs care"))
        if "changed" in relation:
            chips.append('<span class="atp-chip atp-note">differs from legacy</span>')
        if noted:
            chips.append('<span class="atp-chip atp-note">text corrected</span>')
        short = _short(desc) if desc else (
            "Entry without a description: <code>%s</code> in the source code" % _esc(", ".join(attrs)) if attrs and len(attrs) == 1
            else "%d entries without a description" % len(inst) if attrs else "No description in the code")
        if desc:
            short = _esc(short)
            if shared and not dhits:
                short = "As <code>%s</code>: %s" % (_esc(peer), short)
        unit_cell = _esc(unit_short) if unit_short else "no unit stated"
        rows = []

        def row(title, content):
            rows.append("<dt>%s</dt><dd>%s</dd>" % (title, content))

        about = _blocks(desc, self.names) if desc else ""
        if not p["own_class"] and not dhits:
            about = "<p>%s</p>" % MISSING.capitalize()
        about += self.mark(dhits)
        if shared:
            about += '<p>This entry uses the code written for <a href="#%s"><code>%s</code></a>. Read “wing” as “%s”.</p>' % (
                _esc(peer), _esc(peer), _esc(COMPONENTS[p["component"]].lower()))
        row("Description", about)
        if attrs:
            row("Name in the source code", ", ".join("<code>%s</code>" % _esc(a) for a in attrs))
        models = ['<a href="model-%s.html">%s</a>' % (_esc(page), _esc(x["title"])) for page, x in self.models.items() if name in x["parameters"]]
        if models:
            row("Equation and source", "On the page %s, which describes the edition <code>legacy</code>%s" % (
                " and ".join(models), ". Here the equation is another one: see the next line" if "changed" in relation else ". This equation is the same"))
        if "changed" in relation:
            row("Differs from the edition <code>legacy</code>", "<ul>%s</ul>" % "".join(
                '<li><a href="%s">%s</a></li>' % (_esc(address(x["anchor"])), _esc(x["label"])) for x in links if x["relation"] == "changed"))
        if relation & {"weak", "care"}:
            row("Known limitations", "<ul>%s</ul>" % "".join(
                '<li>%s: <a href="%s">%s</a></li>' % (RELATIONS[x["relation"]], _esc(address(x["anchor"])), _esc(x["label"]))
                for x in links if x["relation"] != "changed"))
        row("Unit", '<span%s>%s</span>%s' % (' class="atp-none"' if state == "missing" and not uhits else "",
                                              _esc(unit_long), self.mark(uhits)))
        row("In the example", _esc(sentence))
        if len(inst) == 1:
            row("Value in the example", "<code>%s</code>" % _esc(inst[0]["value"]))
        else:
            row("Values in the example", "<ul>%s</ul>" % "".join("<li><code>%s</code>: <code>%s</code></li>" % (
                _esc(i["path"] + "/" + i["attribute"]), _esc(i["value"])) for i in inst))
        if p["default"] is not None:
            row("Default value", "<code>%s</code>" % _esc(p["default"]))
        row("How the program calculates it" if key in ("calc", "unused") else
            "Calculation in the code (not used in this example)", self.methods(p))
        if shown_sources(p["source"]):
            row("Source of the parameter", self.sources(p["source"]))
        wiki, whits = self.corrected(p, "wiki", " ".join(p["wiki"]))
        if wiki or whits:
            row("More about it", " ".join(_link_urls(w) for w in wiki.split()) + self.mark(whits))
        row("Discipline", _esc(DISCIPLINES.get(p["discipline"], p["discipline"])))
        row("Module", "<code>%s</code>" % _esc((PACKAGE if p["module"] not in (BASE, NEW_INPUTS) else "") + p["module"]))
        flags = " data-err" * bool(relation & {"weak", "care"}) + " data-changed" * ("changed" in relation) + " data-nosrc" * no_source
        return ('<details class="atp-p" id="%s" data-s="%s"%s><summary><span class="atp-name">%s</span>'
                '<span class="atp-val"><span class="atp-num">%s</span> <span class="atp-unit">%s</span></span>'
                '<span class="atp-desc">%s</span><span class="atp-chips">%s</span></summary><dl>%s</dl></details>') % (
            _esc(name), key, flags, _esc(name), _esc(self.value(p)), unit_cell, short, "".join(chips), "".join(rows))

    def tree(self, parent=None):
        out = []
        for c in self.cat["components"]:
            if c["parent"] != parent and not (parent is None and c["parent"] == "aircraft"):
                continue
            below = "" if parent is None and c["parent"] is None else self.tree(c["id"])
            out.append('<li><a href="#atp-c-%s">%s</a> <span class="atp-n">%d</span>%s%s</li>' % (
                c["id"], _esc(COMPONENTS[c["id"]]), c["names"],
                "" if c["used"] else ' <span class="atp-none">not used</span>', below))
        return "<ul>%s</ul>" % "".join(out) if out else ""

    def section(self, c):
        inst = "" if c["entries"] == c["names"] else " (%d entries in the program)" % c["entries"]
        unused = "" if c["used"] else " Not used in this example: it has no strut."
        return ('<section class="atp-c" aria-labelledby="atp-c-%s"><h2 id="atp-c-%s">%s</h2>'
                '<p class="atp-where"><code>%s</code>, %d parameter%s%s.%s</p>%s</section>') % (
            c["id"], c["id"], _esc(COMPONENTS[c["id"]]), "</code>, <code>".join(map(_esc, c["paths"])), c["names"],
            "" if c["names"] == 1 else "s", inst,
            unused, "".join(self.entry(p) for p in self.cat["parameters"] if p["component"] == c["id"]))

    def note_list(self):
        out = []
        for i, n in enumerate(self.notes, 1):
            rows = []
            for item in n["items"]:
                field = item.get("field", n.get("field"))
                what = {"description": "description", "unit": "unit", "wiki": "link"}.get(
                    field, "text of <code>%s</code>" % _esc(field.partition(":")[2]))
                shown = item["shown"].strip()

                def quote(text):                                 # with a full stop, but not two
                    text = text.replace("`", "")
                    return "<q>%s</q>%s" % (_esc(text), "" if text.endswith(".") else ".") if text else "nothing."
                rows.append('<li><a href="#%s"><code>%s</code></a>, %s. The code says: %s The page shows: %s</li>' % (
                    _esc(item["parameter"]), _esc(item["parameter"]), what, quote(_clean(item["code"])), quote(shown)))
            out.append('<li id="atp-note-%d"><p><strong>%s</strong> %s</p><ul>%s</ul><p>Evidence: %s</p></li>' % (
                i, _esc(n["title"]), _inline(n["why"], self.names), "".join(rows),
                "; ".join("<code>%s</code>: <code>%s</code>" % (_esc(e["at"]), _esc(e["code"])) for e in n["evidence"])))
        return ('<section class="atp-notes" aria-labelledby="atp-notes"><h2 id="atp-notes">Corrected texts</h2>'
                "<p>The program is not changed: only the text on this page is. Paths start at <code>%s</code>.</p>"
                "<ol>%s</ol></section>") % (PACKAGE.rstrip(".").replace(".", "/"), "".join(out))

    def counts(self):
        keys = [self.status(p)[0] for p in self.cat["parameters"]]
        return {"input": keys.count("input"), "fixed": keys.count("fixed"), "calc": keys.count("calc"), "start": keys.count("start"),
                "unused": keys.count("unused"), "err": sum(any(x["relation"] != "changed" for x in self.links.get(p["name"], ())) for p in self.cat["parameters"]),
                "changed": sum(any(x["relation"] == "changed" for x in self.links.get(p["name"], ())) for p in self.cat["parameters"]),
                "nosrc": sum(not shown_sources(reachable_sources(p)) for p in self.cat["parameters"])}

    def html(self):
        k = self.counts()

        def box(name, label, count):
            return ('<label><input type="checkbox" name="%s"> %s <span class="atp-n">%d</span></label>' % (name, label, count))

        controls = (
            '<form class="atp-controls" role="search" hidden><p><label for="atp-q">Search name, description or source</label>'
            '<input type="search" id="atp-q" autocomplete="off" spellcheck="false"></p>'
            '<fieldset><legend>In the example</legend>%s%s%s%s%s</fieldset><fieldset><legend>Only entries with</legend>%s%s%s</fieldset>'
            '<p class="atp-line"><span id="atp-count" role="status" aria-live="polite">%d parameters</span> '
            '<button type="button" data-do="open">Expand all shown</button> <button type="button" data-do="close">Collapse all</button> '
            '<button type="reset">Clear the filter</button></p></form>'
            '<p id="atp-empty" hidden>No parameter matches. Try a shorter word or clear the filter.</p>') % (
            box("input", "Input", k["input"]), box("calc", "Calculated", k["calc"]), box("fixed", "Fixed by the program", k["fixed"]),
            box("start", "Start value", k["start"]), box("unused", "Not used", k["unused"]), box("err", "Weak point or needs care", k["err"]),
            box("changed", "Difference to the edition legacy", k["changed"]),
            box("nosrc", "Source not stated", k["nosrc"]), self.cat["names"])
        return ('<div class="atp" data-total="%d"><p class="atp-intro">%d parameters in %d components. The values come from '
                "one run of the example aircraft with the edition <code>corrected</code>, at the converged design point. Texts, units and sources "
                "are those of the source code; a corrected text is marked and shows the original. Select a parameter to see its "
                "full record.</p>"
                '%s<nav class="atp-tree" aria-label="Components">%s<p><a href="#atp-notes">Corrected texts</a> '
                '<span class="atp-n">%d</span></p></nav>%s%s</div>\n') % (
            self.cat["names"], self.cat["names"], len(self.cat["components"]), controls,
            self.tree(), len(self.notes), "".join(self.section(c) for c in self.cat["components"]), self.note_list())


def render(catalogue, notes, issue_links, model_links):
    """The HTML fragment. All the data is in it, so it can be read without JavaScript; params.js only adds the filter."""
    check(catalogue, notes)
    check_links(catalogue, issue_links)
    check_model_links(catalogue, model_links)
    return _Page(catalogue, notes, issue_links, model_links).html()


def load(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), encoding="utf-8") as f:
        return json.load(f)


def dump(catalogue):
    return json.dumps(catalogue, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def main(argv):
    if argv[:1] == ["--child"]:
        return _child(*argv[1:])
    if len(argv) not in (3, 4):
        raise SystemExit(__doc__)
    cat = collect(argv[0], argv[1])
    page = render(cat, load("editorial_notes.json"), load("issue_links.json"), load("model_links.json"))
    for path, text in zip(argv[2:], (page, dump(cat))):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main(sys.argv[1:])
