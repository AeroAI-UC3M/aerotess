"""Warnings of `aerotess run` for the user (0.2): inputs that had no effect, inputs that cannot converge, and results that need a second
look. They change no number and no exit status. The texts go to the error stream and to "warnings" in run_summary.json."""
import math

from . import xmlinput

KNOWN_STATUS = ("fix", "calc", "init")
TAILS = {"htp": "horizontal tail", "vtp": "vertical tail"}


def shown(text, limit=60):
    """Text of the input on one line of a terminal."""
    text = "".join(c if c.isprintable() else " " for c in str(text)).strip()
    return text if len(text) <= limit else text[:limit - 3] + "..."


def _name(rec):
    return shown(".".join(x for x in (rec["component"], rec["name"]) if x)) or "(no name)"


def _finite(text):
    try:
        return math.isfinite(float(text))
    except (TypeError, ValueError):
        return False


def about_file(root):
    """The warnings for a file whose inputs the reader does not find: no block, a block with another name, lines at another place."""
    kind, names = xmlinput.lost_inputs(root)
    block = xmlinput.BLOCK.split("/")[-1]
    if kind == "no block":
        return ["the input file has no block <cpacs><toolspecific><%s>: no input was read" % block]
    if kind == "other block":
        return ["the input file has no block <%s>: no input was read. Its block <%s> has another name: capital and small letters matter"
                % (block, shown(names[0]))]
    if kind == "second toolspecific":
        return ["the block <%s> is not in the first <toolspecific> of the input file: no input was read" % names[0]]
    if kind == "empty":
        return ["the block <%s> of the input file has no values: no input was read" % names[0]]
    out = []
    for component, name, unnamed in names:
        out.append("input %s was not used: %s" % (_name({"component": component, "name": name}), (
            "the program stops reading at a component without a name" if unnamed else
            "it is not a <parameter> in <components><component><disciplines><discipline><parameters>")))
    return out


def _lost(rec):
    """The parts of the name that do not exist (the reader stays on the object it had reached)."""
    lost = [t[1:-len(" not found; stays)")] for t in rec["resolved_trace"] if t.startswith("(") and t.endswith(" not found; stays)")]
    if rec["path"].split(".")[0] == "aircraft" and lost and lost[0] == "aircraft":
        lost = lost[1:]                                     # the aircraft is the object where every name starts
    return lost


def about_input(rec):
    """The warning for one input line, or None when all of it was used."""
    failed = [a for a in rec["actions"] if " failed: " in a]
    lost = _lost(rec)
    name = _name(rec)
    if not rec["name"]:
        return "an input of %s was not used: it has no name" % (shown(rec["component"]) or "the file")
    if rec["name"] in lost or any(a.endswith("AttributeError") for a in failed):       # not a parameter: it takes no value
        where = lost[:-1] if rec["name"] in lost else lost
        return "input %s was not used: there is no %s" % (name, "component '%s'" % shown(".".join(where)) if where else "parameter with this name")
    if lost:
        return "input %s: there is no component '%s'; the value went to %s" % (name, shown(".".join(lost)), rec["target"])
    parts = []
    for a in failed:
        what, why = a.split(" failed: ")
        if what in ("value", "factor"):
            parts.append("the %s '%s' %s" % (what, shown(rec[what]), "is not a number" if why == "ValueError" else "cannot be applied"))
    if parts:
        return "input %s: %s; it was not used" % (name, " and ".join(parts))
    for what in ("value", "factor"):
        if rec[what] and not _finite(rec[what]):
            return "input %s: the %s '%s' is not a finite number" % (name, what, shown(rec[what]))
    if rec["status"] and rec["status"] not in KNOWN_STATUS:
        return "input %s: the status '%s' is unknown; the program knows fix and calc, and takes this value as not fixed" % (
            name, shown(rec["status"]))
    if not rec["actions"]:
        return "input %s has no value; it was not used" % name
    return None


def about_inputs(records):
    """The warnings that can be given before the calculation starts."""
    out = [w for w in map(about_input, records) if w]
    fixed = {}
    for r in records:                                       # the last line for a parameter counts
        if r.get("final_status") is not None:
            fixed[r["target"]] = r["final_status"] == "fix"
    for tail, text in TAILS.items():
        if fixed.get(tail + ".refArea") and not fixed.get(tail + ".aspectRatio") and not fixed.get(tail + ".span"):
            out.append("%s.refArea is given without %s.aspectRatio: this design will not converge. Give the aspect ratio of the %s as well"
                       % (tail, tail, text))
    return out


def about_kept_values(aircraft, records):
    """The warnings for fixed values that a converged calculation did not keep (the last line for a parameter counts)."""
    out = []
    for r in {r["target"]: r for r in records if r.get("final_status") is not None}.values():
        if r["final_status"] != "fix" or not _finite(r["value"]):
            continue
        param = aircraft
        for step in r["resolved_trace"]:
            param = param if step.startswith("(") else getattr(param, step)
        given, now = float(r["value"]), dict.get(param, "value")
        if _finite(r["factor"]):                                          # a fixed value is multiplied by its factor once
            given *= float(r["factor"])
        if isinstance(now, (int, float)) and math.isfinite(now) and abs(now - given) > 1e-9 * max(abs(now), abs(given)):
            out.append("input %s: the calculation did not keep this value: %.6g became %.6g" % (_name(r), given, now))
    return out


def about_results(aircraft):
    """The warnings about a converged design."""
    try:
        need, room = (float(p.getValue()) for p in (aircraft.fuel.mFM, aircraft.fuel.mFuelMAX))
    except (AttributeError, TypeError, ValueError):
        return []
    if math.isfinite(need) and math.isfinite(room) and need > room:
        return ["the mission fuel does not fit in the tanks: fuel.mFM = %.0f kg, fuel.mFuelMAX = %.0f kg" % (need, room)]
    return []
