"""Warnings of `aerotess run` for the user: inputs that had no effect, inputs that cannot converge, and results that need a second
look. They change no number and no exit status. The texts go to the error stream and to "warnings" in run_summary.json."""
import math

from . import xmlinput
from .names import spelling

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


def _component(lost, rec):
    """"component 'x'", with the right way to write it when aerotess.m or the program calls it like this."""
    right = spelling(rec["component"])
    return "component '%s'%s" % (shown(".".join(lost)), " (in the input file it is written %s)" % right if right else "")


def about_input(rec):
    """The warning for one input line, or None when all of it was used."""
    failed = [a for a in rec["actions"] if " failed: " in a]
    lost = _lost(rec)
    name = _name(rec)
    if not rec["name"]:
        return "an input of %s was not used: it has no name" % (shown(rec["component"]) or "the file")
    if rec["name"] in lost or any(a.endswith("AttributeError") for a in failed):       # not a parameter: it takes no value
        where = lost[:-1] if rec["name"] in lost else lost
        return "input %s was not used: there is no %s" % (name, _component(where, rec) if where else "parameter with this name")
    if lost:
        return "input %s: there is no %s; the value went to %s" % (name, _component(lost, rec), rec["target"])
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
        return "input %s: the status '%s' is unknown; the program knows fix, calc and init, and takes this value as not fixed" % (
            name, shown(rec["status"]))
    if not rec["actions"]:
        return "input %s has no value; it was not used" % name
    return None


def _wrong_component(rec):
    """The component that does not exist when the value still went to a parameter, else None."""
    lost = _lost(rec)
    if not rec["name"] or not lost or rec["name"] in lost or any(" failed: " in a for a in rec["actions"]):
        return None
    return ".".join(lost)


def about_inputs(records, edition="legacy"):
    """The warnings that can be given before the calculation starts. A tail area alone stops only the edition legacy from converging."""
    out, same = [], {}
    for r in records:
        w, lost = about_input(r), _wrong_component(r)
        if w and lost:                                      # one line for all inputs with the same wrong component
            same.setdefault(lost, []).append(r)
            if len(same[lost]) == 1:
                out.append((lost, w))
        elif w:
            out.append((None, w))
    out = [w if lost is None or len(same[lost]) == 1 else "%d inputs: there is no %s; their values went to %s" % (
        len(same[lost]), _component([lost], same[lost][0]), ", ".join(r["target"] for r in same[lost])) for lost, w in out]
    given = {}
    for r in records:
        if r["actions"] and r["name"] and r.get("final_status") is not None:
            given.setdefault(r["target"], []).append(r)
    for target, rs in given.items():
        if len(rs) > 1:
            out.append("input %s is given %d times: the last one counts (%s)" % (
                target, len(rs), ", ".join("%s %s" % (k, shown(rs[-1][k])) for k in ("value", "factor", "status") if rs[-1][k])))
    for r in given.get("engine.sfcCR", [])[-1:]:
        if r["final_status"] == "fix" and _finite(r["value"]) and not SFC_OF_JETS[0] <= float(r["value"]) <= SFC_OF_JETS[1]:
            out.append("input engine.sfcCR: %s kg/(N h) is not the cruise consumption of a jet engine (about 0.05 to 0.1): check the unit%s" % (
                shown(r["value"]), ". The calculation can take for ever" if 0. < float(r["value"]) < SFC_OF_JETS[0] else ""))
    fixed = {}
    for r in records:                                       # the last line for a parameter counts
        if r.get("final_status") is not None:
            fixed[r["target"]] = r["final_status"] == "fix"
    for tail, text in TAILS.items() if edition == "legacy" else ():
        if fixed.get(tail + ".refArea") and not fixed.get(tail + ".aspectRatio") and not fixed.get(tail + ".span"):
            out.append("%s.refArea is given without %s.aspectRatio: this design will not converge. Give the aspect ratio of the %s as well"
                       % (tail, tail, text))
    return out


def about_kept_values(aircraft, records, factor_counts=True):
    """The warnings for fixed values that a converged calculation did not keep (the last line for a parameter counts).
    factor_counts: a given value is multiplied by its factor once (edition legacy); the corrected edition takes it as it is."""
    out = []
    for r in {r["target"]: r for r in records if r.get("final_status") is not None}.values():
        if r["final_status"] != "fix" or not _finite(r["value"]):
            continue
        param = aircraft
        for step in r["resolved_trace"]:
            param = param if step.startswith("(") else getattr(param, step)
        given, now = float(r["value"]), dict.get(param, "value")
        if _finite(r["factor"]) and factor_counts:
            given *= float(r["factor"])
        elif _finite(r["factor"]) and float(r["factor"]) != 1.:
            out.append("input %s: the factor %s was not used: the value is given, and this edition takes it as it is" % (_name(r), shown(r["factor"])))
        if isinstance(now, (int, float)) and math.isfinite(now) and abs(now - given) > 1e-9 * max(abs(now), abs(given)):
            out.append("input %s: the calculation did not keep this value: %.6g became %.6g" % (_name(r), given, now))
    return out


MUST_BE_POSITIVE = (("aircraft", "mTOM"), ("aircraft", "oEM"), ("aircraft", "oIM"), ("fuel", "mFM"), ("wing", "refArea"), ("wing", "mWing"),
                    ("fuselage", "mFuselage"), ("engine", "thrustTOISA"), ("engine", "mEngine"), ("aircraft", "loDCR"), ("engine", "sfcCR"))
HINTS = {"fuel.mFM": ". The masses that are given leave no room for the fuel, or neither the range nor the fuel is given",
         "aircraft.oIM": ". The program has a law for two and for three cabin classes; for others give aircraft.oIM"}
SFC_OF_JETS = (0.02, 0.2)                                    # kg/(N h); wide, for the unit only (1 lb/(lbf h) = 0.102 kg/(N h))
LONG_RANGE = 8.e6                                           # m
LONGEST_RUNWAY = 1.e4                                       # m; above every paved runway in service (about 5.5 km)


def refused_input(records):
    """Edition corrected: why a value of one of its inputs cannot be used, or None. The edition itself checks the sign and that a
    value is there, but it reads a value that is not a number as zero."""
    last = {r["target"]: r for r in records if r.get("final_status") is not None}
    for target, positive in (("engine.bypassRatio", False), ("fuel.fContingency", False), ("fuselage.height", True), ("fuselage.width", True),
                             ("flap.deltaTO", False), ("flap.deltaL", False)):
        r = last.get(target)
        if r and r["final_status"] == "fix" and any(a.startswith("setValueFix") for a in r["actions"]) and not (
                _finite(r["value"]) and (float(r["value"]) > 0. or not positive)):
            return "%s is %s. Give a %snumber" % (_name(r), shown(r["value"]), "positive " if positive else "finite ")
    return None


def missing_inputs(aircraft):
    """The line for an input that every design needs and that this one does not have (edition legacy; the corrected edition refuses it)."""
    if aircraft.engine.bypassRatio.getStatus() == "fix":
        return []
    return ["engine.bypassRatio is not given with the status fix: the program takes 4.0, or a value from the engine diameter with a relation that does "
            "not hold. Give the bypass ratio of the engine"]


def assumed_classes(aircraft):
    """The line for a design of long range without a number of cabin classes (edition legacy; the corrected edition has its own)."""
    reach = dict.get(aircraft.desRange, "value")
    if aircraft.fuselage.nClasses.getStatus() == "fix" or not _finite(reach) or float(reach) <= LONG_RANGE:
        return []
    return ["cabin: two cabin classes assumed, because fuselage.nClasses is not given; the design range is %.0f km" % (float(reach) / 1000.)]


def about_edition(edition, aircraft):
    """What the corrected edition says about a converged design: values outside the range of the relations it uses."""
    if edition.name != "corrected":
        return assumed_classes(aircraft)
    physics = edition.module("_physics")
    out = []
    if aircraft.fuel.mFuelTO.getStatus() != "fix":
        out += physics.sfc_takeoff_range(dict.get(aircraft.engine.bypassRatio, "value"), dict.get(aircraft.engine.thrustTOISA, "value"))
    return out + physics.range_messages(aircraft)


def wing_without_cpacs(aircraft):
    """The line for a wing whose export the original program did not finish (levels 2 and 4 of wing.LoD), else None."""
    level = dict.get(aircraft.wing.LoD, "value")
    if level not in (2, 4):
        return None
    return ("no CPACS file was written: the export of the wing shape wing.LoD = %d is not complete (profiles are missing). Every other output "
            "is complete; for a CPACS file use wing.LoD = 1" % level)


def about_diagram(data, mission_fuel):
    """The line for a payload-range diagram that is cut to the tanks, or None. data: what calcPayloadRange returned; mission_fuel: that of
    the design. If the take-off mass leaves more room for fuel than the tanks have, the calculation of the diagram takes full tanks for its
    points A, B and C. A then lies before the design range, and B gets the mass that is left as payload."""
    payload, tanks = data["payload"], data["maxFuel"]
    if not (_finite(mission_fuel) and _finite(tanks) and float(mission_fuel) > float(tanks) and payload[2] > payload[1]):
        return None
    return ("the payload-range diagram is cut to the tanks: its points A, B and C hold the %.0f kg of fuel that fit in the tanks, not the "
            "mission fuel. They do not belong to this design (point B has %.0f kg of payload, the design %.0f kg)"
            % (tanks, payload[2], payload[1]))


def about_results(aircraft):
    """The warnings about a converged design: results that no aircraft can have, and fuel that does not fit in the tanks."""
    out = []
    slow = dict.get(aircraft.machCR, "value") == 0.
    for component, name in MUST_BE_POSITIVE:
        param = getattr(aircraft if component == "aircraft" else getattr(aircraft, component), name)
        value = dict.get(param, "value")
        if isinstance(value, complex):
            value = value.real
        if not isinstance(value, (int, float)):
            continue
        if param.getStatus() != "fix" and not (_finite(value) and float(value) > 0.):
            key = component + "." + name
            unit = dict.get(param, "unit")
            hint = ". The cruise Mach number is 0: give aircraft.machCR and aircraft.altCR" if slow and key not in HINTS else HINTS.get(key, "")
            out.append("this result is not possible: %s = %.6g%s%s" % (key, float(value), " " + unit if unit else "", hint))
    distance = dict.get(aircraft.sTOFLISA, "value")
    if isinstance(distance, (int, float)) and math.isfinite(distance) and distance > LONGEST_RUNWAY:
        out.append("this result is not possible: aircraft.sTOFLISA = %.0f m, a take-off distance that no runway has" % distance)
    try:
        need, room = (float(p.getValue()) for p in (aircraft.fuel.mFM, aircraft.fuel.mFuelMAX))
    except (AttributeError, TypeError, ValueError):
        return out
    if math.isfinite(need) and math.isfinite(room) and need > room:
        out.append("the mission fuel does not fit in the tanks: fuel.mFM = %.0f kg, fuel.mFuelMAX = %.0f kg" % (need, room))
    return out
