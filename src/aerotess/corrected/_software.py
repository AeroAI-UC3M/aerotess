"""Corrections of the software in the corrected edition of AeroTESS: functions that the changed lines of this package call.
Written by the AeroTESS project; not DLR code. The numbers D.. and R.. are those of the table in MODIFICATIONS.md."""
import ast


class ExportSkip(Exception):
    """Raised by an export correction (D28, D30) to skip one CPACS element; caught where the element's export is
    called, which logs the reason as a WARNING (the existing export handlers' message)."""


SKIPS = []             # every CPACS element skipped by an export correction in this process (one run): dicts with
                       # change, element, reason; the CLI writes them to diagnostics.json


def require(change, condition, message, element=None):
    """Export corrections: raise ExportSkip(message) when the correction is on and the condition does not hold; the
    skip is recorded in SKIPS."""
    if not condition:
        SKIPS.append({"change": change, "element": element, "reason": message})
        raise ExportSkip(message)


def wing_is_skipped(wing):
    """D28: True if the export of this wing component will be (or was) skipped by D28, independent of the
    order in which the components are exported. Mirrors KB/Wing/wing.py cpacsExport (the level of detail becomes
    WING_LOD.SBW when the strut is active, unless LoD is fixed: setValueCalc does not change a fixed parameter) and the
    test of D28 in createWing (STRUT on a component without yRoot). Dictionary reads only (no getValue)."""
    from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD
    lod = dict.get(wing.LoD, "value")
    if dict.get(wing.aircraft.strut.active, "value") and dict.get(wing.LoD, "status") != "fix":
        lod = WING_LOD.SBW
    return lod == WING_LOD.STRUT and not hasattr(wing, "yRoot")


def prune_dependents(cpacs_obj, log):
    """D28: after the whole aircraft has been exported (Lib/CPACS/Export/export.py cpacsExport), remove the installed
    engines (/cpacs/vehicles/aircraft/model/engines/engine) whose parentUID is a pylon skipped by D28: their
    position parameters create the element during the export, and CPACS 3.5.1 needs a resolvable parentUID. The
    engine definition (/cpacs/vehicles/engines/engine) is kept. Every removal is recorded in SKIPS and logged."""
    skipped = {s["element"] for s in SKIPS if s["change"] == "D28"}
    if "enginePylon" not in skipped:
        return
    for model in cpacs_obj.get_vehicles().get_aircraft().get_model():
        engines = model.get_engines()
        if engines is None:
            continue
        keep, drop = [], []
        for e in engines.get_engine():
            p = e.get_parentUID()
            (drop if p is not None and p.valueOf_ == "enginePylon" else keep).append(e)
        for e in drop:
            msg = ("the installed engine %s is attached to the skipped pylon enginePylon; the element is "
                   "skipped (the engine definition is kept)" % e.get_uID())
            SKIPS.append({"change": "D28", "element": "installed engine %s" % e.get_uID(), "reason": msg})
            log.warning("AeroTESS EXPORT: %s" % msg)
        engines.set_engine(keep)
        if not keep:
            model.set_engines(None)


def prune_after_setuids(cpacs_obj):
    """D28: AeroTESS.setUIDs (aerotess/corrected/__init__.py) re-creates /cpacs/vehicles/aircraft/model/engines/engine after the
    export; when prune_dependents removed the installed engine, the re-created element is removed again before the
    file is saved (no parentUID could be given to it)."""
    if not any(s["change"] == "D28" and str(s["element"]).startswith("installed engine") for s in SKIPS):
        return
    for model in cpacs_obj.get_vehicles().get_aircraft().get_model():
        model.set_engines(None)
    defs = cpacs_obj.get_vehicles().get_engines()
    defs = defs.get_engine() if defs is not None else []
    if len(defs) == 1 and not (defs[0].get_uID() or "").strip():
        # the uID that setUIDs links the installed engine to (engineUID 'engine'); without the installed engine nothing
        # else names the single engine definition, whose uID the export leaves empty
        defs[0].set_uID("engine")
        SKIPS.append({"change": "D28", "element": "engine definition", "reason": "uID 'engine' given to the "
                      "single engine definition (the uID setUIDs links the installed engine to), since the installed "
                      "engine was skipped"})


def tail_exported(tail):
    """D30: True if the tail's CPACS element carries the geometry and component segment its control surfaces need:
    createHTP / createVTP (Lib/CPACS/Export/HTP/htp.py, VTP/vtp.py) write it only for WING_LOD.SINGLE (WING_LOD.NONE
    exports nothing; any other level writes a header and a transformation only). Reads the parameter's stored value
    directly (no getValue: it records callers)."""
    from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD
    return dict.get(tail.LoD, "value") == WING_LOD.SINGLE


def tail_level_supported(tail):
    """D30: True if createHTP / createVTP handle the tail's level of detail (WING_LOD.NONE: nothing exported;
    WING_LOD.SINGLE: the trapezoid). Any other level would leave an element with a header and a transformation only."""
    from aerotess.corrected.Lib.CPACS.Export.enums import WING_LOD
    return dict.get(tail.LoD, "value") in (WING_LOD.NONE, WING_LOD.SINGLE)


def export_component(component, cpacs_obj):
    """D28/D30: the nested-component export call of Handler/Component.py, which skips a component whose export raised
    ExportSkip (a WARNING names it and the reason). Used only when D28 or D30 is on."""
    try:
        component.cpacsExport(cpacs_obj)
    except ExportSkip as e:
        component.log.warning('AeroTESS EXPORT: %s could not be created due to "%s"!' % (type(component).__name__, e))


_LITERAL_ERRORS = (ValueError, SyntaxError, TypeError, MemoryError, RecursionError)


def literal(text):
    """R11: literal-only replacement of eval() for text read from an input file. Python literals (numbers, strings,
    tuples, lists, dicts, sets, booleans, None) are returned as eval() would return them; anything else (names,
    expressions, calls, attribute access) is returned unchanged as text and never evaluated. Leading and trailing
    spaces and tabs are ignored, as eval() ignores them."""
    if not isinstance(text, str):
        return text
    try:
        return ast.literal_eval(text.strip(" \t"))
    except _LITERAL_ERRORS:
        return text
