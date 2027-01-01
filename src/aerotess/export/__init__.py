"""`aerotess export`: the aircraft of one run as files for CAD, mesh and aircraft design programs. Standard library only.

    aerotess export RESULTS [--to step,openvsp,stl,nastran,abaqus,gmsh] [--out DIR] [--size 0.5]
    r = aerotess.run("design.xml", "results"); r.export()                      the same from Python

Chain: view.load_geometry (the CPACS file as rings of points; the viewer uses the same function) -> shapes.py (closed solids and their
meshes, metres) -> formats/*.py (one module for each format) -> files.py (writes all files or none). A new format is one new module in formats/; see formats/__init__.py.
"""
import collections
import os
import sys

from ..view import CPACS_FILE, FAR, RESULT_FILE, ViewError, clean, missing_engines, read_results, round_fuselage, wing_offset
from . import files, formats, shapes
from .files import ExportError

DEFAULT_SIZE, SIZES = 0.5, (0.02, 100.0)                       # m: longest element along the span or the length
FOLDER = "export"
NOT_IN_THE_SHAPE = ("Not in the shape: pylons, fairings, control surfaces, the flow through the engine and the structure. It is a shape for early design: "
                    "one airfoil family for every wing, closed nacelles.")

Exported = collections.namedtuple("Exported", "folder files notes")


def find_results(results):
    """(path of the CPACS file, values of aerotess.m or None) from a folder of results or from a CPACS file."""
    results = os.path.abspath(os.fspath(results))
    folder = results if os.path.isdir(results) else os.path.dirname(results)
    if folder != results and not os.path.isfile(results):
        raise ExportError("%s: there is no such folder or file. Give the folder of the results of a run, or its CPACS file" % clean(results, 300))
    if folder != results and os.path.basename(results) != CPACS_FILE:
        return results, None                                   # a file with another name: nobody knows whether the other results belong to it
    try:
        return os.path.join(folder, CPACS_FILE), read_results(folder)[0]
    except ViewError:
        if folder != results:                                  # the file alone, without the other results
            return results, None
        raise


def choose(to):
    """The format modules for a text "step,gmsh", a list of names or None (all)."""
    known = formats.modules()
    wanted = [w.strip().lower() for w in to.split(",")] if isinstance(to, str) else list(known) if to is None else [str(w).strip().lower() for w in to]
    wrong = [w for w in wanted if w not in known]
    if wrong or not wanted:
        raise ExportError("there is no format '%s'; the formats are %s" % (clean(wrong[0], 40) if wrong else "", ", ".join(known)))
    return [known[n] for n in known if n in wanted]


def compare(aircraft, values):
    """What a user must know about this file: are all engines there, and is the wing where the calculation has it?"""
    if values is None:
        return ["This file stands alone: there is no %s next to it, or it does not have the name %s. So the number of engines, the fuselage and the place of the wing were not "
                "compared with the calculation." % (RESULT_FILE, CPACS_FILE)]
    offset = wing_offset(aircraft.parts, values)
    out = [text for text in (missing_engines(aircraft.parts, values), round_fuselage(aircraft.parts, values)) if text]
    if offset is not None and abs(offset) > FAR:
        out.append("The wing in this file stands %.2f m %s its place in the calculation. Files of version 0.3 and older and of the edition legacy have this fault; "
                   "a new run with the edition corrected puts the wing right." % (abs(offset), "behind" if offset > 0 else "ahead of"))
    return out


def make(results, to=None, size=DEFAULT_SIZE):
    """({file name: text}, [notes]) without writing anything."""
    chosen = choose(to)
    try:
        size = float(size)
    except (TypeError, ValueError):
        raise ExportError("the size of the elements is a number in metres, not %s" % clean(size, 40)) from None
    if not SIZES[0] <= size <= SIZES[1]:
        raise ExportError("the size of the elements is %g m; it must be between %g and %g m" % ((size,) + SIZES))
    try:
        path, values = find_results(results)
        aircraft = shapes.read(path)
    except ViewError as error:
        raise ExportError(str(error)) from None
    texts = {}
    for module in chosen:
        for name, text in module.files(aircraft, size).items():
            texts[name] = text
    return texts, [NOT_IN_THE_SHAPE] + compare(aircraft, values)


def export(results, to=None, out=None, size=DEFAULT_SIZE):
    """Write the files. Returns (folder, [paths], [notes]); ExportError with a sentence for the user if nothing can be written."""
    texts, notes = make(results, to, size)
    if out is not None and not os.fspath(out):
        raise ExportError("the name of the folder for the files is empty")
    if out is None:
        results = os.path.abspath(os.fspath(results))
        out = os.path.join(results if os.path.isdir(results) else os.path.dirname(results), FOLDER)
    out = os.path.abspath(os.fspath(out))
    return Exported(out, files.write(out, texts, [n for m in formats.modules().values() for n in m.ABOUT]), notes)


# ---------------------------------------------------------------------------------------------------------- command line
DESCRIPTION = "Write the aircraft of an AeroTESS run as files for CAD, mesh and aircraft design programs."
EPILOG = "exit status: 0 files written; 2 wrong use, missing results, a shape that is no closed solid, or a file in the way (nothing is written)"


def add_arguments(parser):
    parser.add_argument("results", metavar="RESULTS", help="folder of the results of a run, or its file %s (it is only read)" % CPACS_FILE)
    parser.add_argument("--to", metavar="FORMAT,...", default=None, help="formats to write: %s (default: all)" % ", ".join(formats.modules()))
    parser.add_argument("--out", metavar="DIR", default=None,
                        help="folder for the files (default: RESULTS/%s). An existing file is replaced only if this program wrote it and nobody changed it" % FOLDER)
    parser.add_argument("--size", metavar="METRES", default=DEFAULT_SIZE,
                        help="longest element of the meshes along the span and the length, m (default: %g); STEP and OpenVSP have no elements" % DEFAULT_SIZE)


def run(args):
    """The command after argument parsing; the exit status: 0 files written, 2 refused (nothing written)."""
    try:
        done = export(args.results, args.to, args.out, args.size)
    except ExportError as error:
        print("aerotess export: %s" % error, file=sys.stderr)
        return 2
    shown = args.out or os.path.join(args.results if os.path.isdir(args.results) else os.path.dirname(args.results), FOLDER)      # as the user wrote it
    about = {name: text for module in formats.modules().values() for name, text in module.ABOUT.items()}
    print("aerotess export: %d file%s written to %s" % (len(done.files), "" if len(done.files) == 1 else "s", shown))
    for path in done.files:
        name = os.path.basename(path)
        print("  %-20s %s" % (name, about[name]))
    for note in done.notes:
        print("aerotess export: %s" % note)
    return 0
