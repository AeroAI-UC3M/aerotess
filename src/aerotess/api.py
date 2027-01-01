"""The Python interface: run designs from a script and read their results. Standard library only.

    import aerotess
    r = aerotess.run("design.xml", "results")
    print(r["aircraft.mTOM"], r.warnings)

    base = aerotess.read_input("design.xml")
    study = aerotess.run_many({"AR %d" % a: base.changed({"wing.aspectRatio": a}) for a in (9, 10, 11)}, "study")
    for name, r in study.items():
        print(name, r["aircraft.mTOM"] if r.converged else r.message)

Every design runs in a process of its own with the command `python -m aerotess run`, so a script gets the same files and the same
numbers as the command line, and a design that fails does not stop the others.

Files: a design that is a Design, and every design of run_many, leaves its input next to its results: STUDY/NAME.input.xml and the
folder STUDY/NAME. The two belong together (pairs.py). A design that ran before with the same input, version and edition is read, not run
again. If one of them has changed, run_many replaces the old pair as soon as the new results are complete, but only a pair: a folder
without its input file, or with a file that AeroTESS did not write, is left alone and the design is refused. run replaces nothing.
"""
import concurrent.futures
import copy
import json
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import xml.etree.ElementTree as ET
from xml.parsers import expat

from . import __version__, cli, config, editions, names, pairs, runner, xmlinput
from .names import UnknownName
from .pairs import INPUT_END, SUMMARY_FILE

RESULT_FILE, STATUS_FILE, RANGE_FILE, CPACS_FILE = "aerotess.m", "statuses.csv", "PRpoints.csv", "toolOutput_cpacs3.xml"
VALUE = re.compile(r"^([\w.]+)=(.*);\s*$")
OUTCOMES = {0: "converged", 2: "refused", 3: "did not converge", 4: "overflow", 5: "error"}
STOPPED = (runner.EXIT_CONVERGED, runner.EXIT_NOT_CONVERGING, runner.EXIT_OVERFLOW)          # the run has written its results
RESERVED = re.compile(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", re.I)                       # Windows: names of devices
CONTROL_C_EXIT = 0xC000013A                                                                  # Windows: a process that Ctrl-C has ended


# ------------------------------------------------------------------------------------------------------------------ results
class Results(object):
    """One design that has run. r["wing.span"] is a value of aerotess.m, in the units of the list of outputs.
    Results("folder") opens the results of an earlier run, also of one made on the command line. The values are read at once: they stay those of
    this run if the folder gets other results later."""

    def __init__(self, folder, status=None, message="", repeated=False):
        self.folder = os.path.abspath(os.fspath(folder))
        self.repeated = repeated                                         # read from an earlier run of the same design
        self.summary, data = {}, pairs.read(self.path(SUMMARY_FILE)) if status is None or status in STOPPED else None     # a refused design has no results here
        if status is None and data is None:
            raise FileNotFoundError("%s: no results of AeroTESS in this folder (there is no %s)" % (self.folder, SUMMARY_FILE))
        try:
            self.summary = json.loads(data or b"{}")
        except ValueError:
            if status is None:
                raise ValueError("%s is damaged; run the design again" % self.path(SUMMARY_FILE)) from None
        self.status = self.summary.get("exit_code", 5) if status is None else status
        self.message = message or ("" if self.status == 0 else cli.outcome_text(self.summary) if self.summary else "")
        self.outcome = OUTCOMES.get(self.status, "error")
        self._mark, self.values = data, self._read() if self.converged else {}

    converged = property(lambda self: self.status == 0)
    warnings = property(lambda self: list(self.summary.get("warnings", [])))
    edition = property(lambda self: self.summary.get("edition"))

    def path(self, name):
        """The path of a file in the folder of the results."""
        return os.path.join(self.folder, name)

    def _read(self):
        """All values of aerotess.m by name."""
        data, values = pairs.read(self.path(RESULT_FILE)), {}
        if data is None:
            raise FileNotFoundError("%s: the results are not complete (there is no %s); run the design again" % (self.folder, RESULT_FILE))
        for line in data.decode("utf-8", "replace").splitlines():
            m = VALUE.match(line)
            if m:
                try:
                    values[m[1]] = float(m[2])
                except ValueError:
                    values[m[1]] = m[2].strip("'")
        return values

    def _still_here(self):
        """The folder still holds this run; RuntimeError if not."""
        if pairs.read(self.path(SUMMARY_FILE)) != self._mark:
            raise RuntimeError("%s does not hold this design any more: another run has replaced it" % self.folder)

    @property
    def cpacs(self):
        """The path of the CPACS file, None if the design has none."""
        if not self.converged:
            return None
        self._still_here()
        p = self.path(CPACS_FILE)
        return p if os.path.exists(p) else None

    def __getitem__(self, name):
        if not self.converged:
            raise UnknownName("%s: this design has no results (%s): %s" % (name, self.outcome, self.message))
        if name not in self.values:
            raise UnknownName("%s: there is no result with this name%s All names are in %s" % (name, names.similar(name, self.values), self.path(RESULT_FILE)))
        return self.values[name]

    def get(self, name, default=None):
        return self.values.get(name, default)

    def __contains__(self, name):
        return name in self.values

    def export(self, to=None, out=None, size=0.5):
        """Write files for other programs, as `aerotess export`: r.export("step,gmsh"). Returns (folder, files, notes); the notes say what a
        user must know about the shape. ExportError, a ValueError, says why nothing was written."""
        from . import export
        if not self.converged:
            raise export.ExportError("this design has no results (%s): %s" % (self.outcome, self.message))
        try:
            self._still_here()
        except RuntimeError as e:
            raise export.ExportError(str(e)) from None
        return export.export(self.folder, to, out, size)

    def __repr__(self):
        return "<aerotess.Results %s: %s>" % (self.folder, self.outcome)


# ------------------------------------------------------------------------------------------------------------------- inputs
def _child(node, path):
    """The element at `path` below node; what is missing is made."""
    for tag in path.split("/"):
        found = node.find(tag)
        node = ET.SubElement(node, tag) if found is None else found
    return node


def _text(node, tag):
    return (node.findtext(tag) or "").strip()


class Design(object):
    """An input file in memory. d["wing.aspectRatio"] is the text of an input; changed() makes a new design, this one stays as it is."""

    def __init__(self, path):
        self.path = os.path.abspath(os.fspath(path))
        with open(self.path, "rb") as f:
            self.data = f.read()                                         # the bytes that run
        self.config = config.default_config_path(self.path)              # configuration.json of the input, as on the command line
        try:
            root = xmlinput.parse(self.path)                             # refuses DOCTYPE and ENTITY
        except expat.ExpatError as e:
            raise ValueError("%s is no input file of AeroTESS: it cannot be read as XML (%s)" % (self.path, e)) from None
        self.block = xmlinput.input_block(root)
        self._tree = None
        if self.tree.getroot().find("toolspecific/%s" % self.block.rpartition("/")[2]) is None:
            raise ValueError("%s is no input file of AeroTESS: it has no block toolspecific/%s" % (self.path, self.block.rpartition("/")[2]))

    @property
    def tree(self):
        if self._tree is None:
            self._tree = ET.ElementTree(ET.fromstring(self.data, ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))))
        return self._tree

    def _components(self):
        """The components that the program reads: it stops at the first one without a name."""
        out, top = [], self.tree.getroot().find("toolspecific/%s/components" % self.block.rpartition("/")[2])
        for c in top.findall("component") if top is not None else []:
            if not _text(c, "name"):
                break
            out.append(c)
        return out

    def _parameters(self):
        """(component as written, parameter as written, (component, parameter) of the table or None, element, its parent)."""
        for component in self._components():
            where = _text(component, "name")
            for parent in component.findall("disciplines/discipline/parameters"):
                for p in parent.findall("parameter"):
                    yield where, _text(p, "name"), names.reached(where, _text(p, "name")), p, parent

    def inputs(self):
        """{name: text} of every input of the file, in its order."""
        return {"%s.%s" % (c, n): _text(p, "value") for c, n, _, p, _ in self._parameters()}

    def __getitem__(self, name):
        target = names.find_input(name)
        hits = [p for _, _, reached, p, _ in self._parameters() if reached == target]
        if not hits:
            raise UnknownName("%s: the input file does not give this input%s" % (name, self._out_of_reach(name)))
        return _text(hits[-1], "value")                                  # the last line for an input counts

    def _out_of_reach(self, name):
        """The end of the message when the file has the name, but in a component that is written in a way that the program does not read."""
        for component, parameter, reached, _, _ in self._parameters():
            right = names.spelling(component)
            if reached is None and ("%s.%s" % (component, parameter)).lower() == name.strip().lower():
                if right and right != component:
                    return ". It names it in a component %s, which the program does not read: it is written %s" % (component, right)
                return ". It has %s.%s, which the program does not read: it is written %s" % (component, parameter, ".".join(names.find_input(name)).lstrip("."))
        return ""

    def __contains__(self, name):
        target = names.find_input(name)
        return any(reached == target for _, _, reached, _, _ in self._parameters())

    def changed(self, values):
        """A copy with these inputs, {"wing.aspectRatio": 12.0}. None takes an input out, so that the program calculates it."""
        new = copy.copy(self)
        new._tree = copy.deepcopy(self.tree)
        for name, value in dict(values).items():
            new._set(name, value)
        new.data = ET.tostring(new._tree.getroot(), encoding="UTF-8", xml_declaration=True)
        return new

    def _set(self, name, value):
        target = names.find_input(name)
        hits = [(p, parent) for _, _, reached, p, parent in self._parameters() if reached == target]
        if value is None:
            for p, parent in hits:
                parent.remove(p)
            return
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError("%s: a number is needed, not %r" % (name, value)) from None
        if not math.isfinite(number):
            raise ValueError("%s: a finite number is needed, not %r" % (name, value))
        if not hits:
            hits = [(self._new_parameter(*target), None)]
        for p, _ in hits:
            _child(p, "value").text = repr(number)
            if _text(p, "status") not in ("", "fix"):                    # "calc" or "init" would let the program change the value
                p.find("status").text = "fix"
            for factor in p.findall("factor"):                           # the value is the value: no factor on it
                p.remove(factor)

    def _new_parameter(self, component, name):
        """A new <parameter> in the component of this name; a component that the file does not have is made, before the first one without a name."""
        have = self._components()
        for c in have:
            if names.reached(_text(c, "name"), name) == (component, name):
                break
        else:
            top = _child(self.tree.getroot(), "toolspecific/%s/components" % self.block.rpartition("/")[2])
            c = ET.Element("component")
            top.insert(list(top).index(have[-1]) + 1 if have else 0, c)
            ET.SubElement(c, "name").text = component
        p = ET.SubElement(_child(c, "disciplines/discipline/parameters"), "parameter")
        ET.SubElement(p, "name").text = name
        return p

    def write(self, path):
        """Write the input file."""
        with open(path, "wb") as f:
            f.write(self.data)

    def __repr__(self):
        return "<aerotess.Design from %s: %d inputs>" % (self.path, len(self.inputs()))


def read_input(path):
    """An input file as a Design."""
    return Design(path)


# -------------------------------------------------------------------------------------------------------------- processes
class _Crew(object):
    """The processes of one call: their temporary folder, and how to stop them. Threads start them and wait for them; stop() belongs to the
    main thread."""

    def __init__(self):
        self.lock, self.running, self.stopped = threading.Lock(), {}, False
        self.folder = tempfile.mkdtemp(prefix=runner.WORKDIR_PREFIX % os.getpid())
        self.count = 0
        self.environment = dict(os.environ, TMPDIR=self.folder, TEMP=self.folder, TMP=self.folder, PYTHONIOENCODING="utf-8")
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))       # the package that this script uses
        if not any(os.path.basename(here).lower() == n for n in ("site-packages", "dist-packages")):
            self.environment["PYTHONPATH"] = os.pathsep.join([here] + [p for p in (os.environ.get("PYTHONPATH"),) if p])
        if sys.dont_write_bytecode:
            self.environment["PYTHONDONTWRITEBYTECODE"] = "1"

    def new_file(self, name):
        with self.lock:
            self.count += 1
            return os.path.join(self.folder, "%d_%s" % (self.count, name))

    def run(self, arguments, out):
        """(exit status, error lines) of `python -m aerotess run arguments --out out`; KeyboardInterrupt if the study was stopped."""
        log = self.new_file("messages.txt")
        with open(log, "wb") as f:
            with self.lock:
                if self.stopped:
                    raise KeyboardInterrupt
                p = subprocess.Popen([sys.executable, "-P", "-m", "aerotess", "run"] + arguments + ["--out", out, "--quiet"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=f, env=self.environment, creationflags=_no_window())
                self.running[p] = out
        while True:                                                      # a wait without an end cannot be interrupted on Windows
            try:
                status = p.wait(.2)
                break
            except subprocess.TimeoutExpired:
                continue
        with self.lock:
            self.running.pop(p, None)
        if self.stopped or status in (cli.EXIT_INTERRUPTED, -signal.SIGINT, CONTROL_C_EXIT):
            raise KeyboardInterrupt
        with open(log, encoding="utf-8", errors="replace") as f:
            return status, [line.strip() for line in f if line.strip()]

    def stop(self, patience=8.):
        """No new process; the running ones are interrupted, as with Ctrl-C, and remove their own folders. Who does not end in time is killed,
        and its folder next to the results is removed here."""
        with self.lock:
            self.stopped = True
            left = dict(self.running)
        for wait in (patience, 0.):
            try:
                for p in left if os.name != "nt" and wait else ():       # Windows: the console has told them; without a console nobody can
                    if p.poll() is None:
                        p.send_signal(signal.SIGINT)
                limit = min(wait, 2.) if os.name == "nt" else wait
                over, again = threading.Event(), 1.
                while limit > 0. and any(p.poll() is None for p in left):
                    over.wait(.05)
                    limit, again = limit - .05, again - .05
                    if again <= 0. and os.name != "nt":                  # the calculation can swallow an interrupt: tell it again
                        again = 1.
                        for p in left:
                            if p.poll() is None:
                                p.send_signal(signal.SIGINT)
                break
            except KeyboardInterrupt:                                    # a second Ctrl-C: no more patience
                continue
        for p, out in left.items():
            if p.poll() is None:
                p.kill()
                p.wait()
                _clear(out)

    def close(self):
        runner.remove_workdir(self.folder)


def _clear(out):
    """Remove the hidden folder of a process that was killed. On Windows python.exe of an environment only starts the real process, which ends a moment after it."""
    for wait in runner.retry_delays():
        if not runner.remove_stale_staging(out)[1]:
            return
        time.sleep(wait)
    runner.remove_stale_staging(out)


def _no_window():
    """Windows: no console window for each design if the script itself has none (Spyder, a notebook)."""
    if os.name != "nt":
        return 0
    import ctypes
    return 0 if ctypes.windll.kernel32.GetConsoleWindow() else subprocess.CREATE_NO_WINDOW


# ------------------------------------------------------------------------------------------------------------------- designs
def _settings(data_path, config_path, edition):
    """What the configuration does, as run_summary.json has it; None if it cannot be read (the run will say why)."""
    try:
        read, _, _ = config.read_config(xmlinput.parse(data_path), config_path, edition.package)
        return {k: read[k] for k in config.READ_KEYS if k in read}
    except Exception:                                                    # refused by the run, with a message
        return None


def _finished(folder, data, settings, edition):
    """The Results of an earlier run of exactly this design in this folder, else None."""
    try:
        r = Results(folder)
    except (OSError, ValueError):
        return None
    s = r.summary
    if (s.get("input_sha256"), s.get("aerotess"), s.get("source_digest"), s.get("config")) != (pairs.sha(data), __version__, edition.digest, settings) or r.status not in STOPPED:
        return None
    complete = [RESULT_FILE, STATUS_FILE] if r.converged else [s["result_on_error_file"]] if s.get("result_on_error_file") else []
    if isinstance(s.get("payload_range"), dict) and "range" in s["payload_range"]:
        complete.append(RANGE_FILE)
    if (s.get("cpacs3") or {}).get("written"):
        complete.append(CPACS_FILE)
    if not all(os.path.exists(r.path(n)) for n in complete) or r.converged and (pairs.read(r.path(RESULT_FILE)) or b"").count(b"\n") < s.get("m_lines", 0):
        return None                                                      # a file is missing or cut
    r.repeated = True
    return r


def _refused(folder, text):
    return Results(folder, runner.EXIT_USAGE, text)


def _one(crew, design, folder, edition, replace):
    """Run one design, or read its earlier results. Whatever goes wrong with it is in the Results; only an interrupt is raised."""
    try:
        path = None
        if isinstance(design, Design):
            data, config_path = design.data, design.config
        elif not isinstance(design, (str, os.PathLike)):
            return _refused(folder, "a design is the path of an input file or a Design (aerotess.read_input), not %s" % type(design).__name__)
        else:
            path = os.path.abspath(os.fspath(design))
            if not os.path.isfile(path):
                return _refused(folder, "input file not found: %s" % path)
            data, config_path = pairs.read(path), config.default_config_path(path)
            if data is None:
                return _refused(folder, "the input file cannot be read: %s" % path)
        with pairs.Place(folder) as place:
            return _in_place(crew, place, None if replace else path, data, config_path, edition, replace)
    except pairs.Taken as e:
        return _refused(folder, str(e))
    except OSError as e:
        return _refused(folder, "%s: %s" % (e.filename or folder, e.strerror or e))


def _in_place(crew, place, path, data, config_path, edition, replace):
    """path: the input file of the user if it runs itself; None if the input goes next to the results."""
    folder, source = place.folder, path or crew.new_file("input.xml")
    if not path:
        with open(source, "wb") as f:
            f.write(data)
    done = _finished(folder, data, _settings(source, config_path, edition), edition)
    if done:
        return done
    problem = place.problem(replace)
    if problem:
        return _refused(folder, problem)
    if not path:
        source = place.pair
        if config_path is None and config.default_config_path(source):   # a configuration.json that belongs to something else
            config_path = crew.new_file("configuration.json")
            with open(config_path, "w", encoding="utf-8") as f:
                f.write("{}\n")
    try:
        if not path:
            place.begin(data)
        status, lines = crew.run([source, "--edition", edition.name] + (["--config", config_path] if config_path else []), folder)
    finally:
        if not path:                                                     # no results: no input next to them, and the old results come back
            place.settle(pairs.sha(data))
    text = lines[-1].split("aerotess: ", 1)[-1] if lines else ""
    if status not in OUTCOMES or status not in STOPPED and not text:
        text = "the process of this design ended without results (status %d)%s" % (status, ": " + text if text else "")
    r = Results(folder, status, "" if status in STOPPED else text)
    if status in STOPPED and (r.summary.get("aerotess"), r.summary.get("source_digest")) != (__version__, edition.digest):
        raise RuntimeError("%s ran another AeroTESS (%s) than this script imports (%s, %s); check PYTHONPATH" % (
            sys.executable, r.summary.get("aerotess"), __version__, os.path.dirname(os.path.abspath(__file__))))
    return r


def _edition(name):
    if name is not None and name not in editions.EDITIONS:
        raise ValueError("there is no edition %r; the editions are %s" % (name, " and ".join(sorted(editions.EDITIONS))))
    return editions.get(name)


def _run_all(work, jobs):
    """work: {key: (design, folder, edition, replace)}. The threads only wait for the processes."""
    crew = _Crew()
    pool = concurrent.futures.ThreadPoolExecutor(jobs)
    try:
        futures = {}
        for key, args in work.items():
            futures[key] = pool.submit(_one, crew, *args)
        todo = set(futures.values())
        while todo:                                                      # with an end: on Windows only such a wait can be interrupted
            done, todo = concurrent.futures.wait(todo, .2, concurrent.futures.FIRST_EXCEPTION)
            for f in done:
                f.result()                                               # an interrupt of a process stops the study
        return {k: f.result() for k, f in futures.items()}
    except BaseException:
        crew.stop()
        raise
    finally:
        try:
            pool.shutdown(cancel_futures=True)
        finally:
            crew.close()


def run(design, folder, edition=None):
    """Run a design (the path of an input file, or a Design) and return its Results. `folder` must not exist or be empty, as for the
    command; if it holds the results of the same input, version and edition, they are read and nothing runs. Nothing is ever replaced."""
    e = _edition(edition)
    return _run_all({0: (design, os.path.abspath(os.fspath(folder)), e, False)}, 1)[0]


def _folder_names(keys):
    """{key: name of its folder}; ValueError for a name that is no folder name on every system."""
    out, seen = {}, {}
    for key in keys:
        name = str(key) if isinstance(key, (int, float)) and not isinstance(key, bool) else key
        if not isinstance(name, str):
            raise TypeError("the name of a design is a text or a number, not %r" % (key,))
        name = unicodedata.normalize("NFC", name)
        if not re.fullmatch(r"[\w .,+()=-]+", name) or name.strip(" .") != name or RESERVED.fullmatch(name) or len(name) > 100:
            raise ValueError("the name of a design becomes a folder: use letters, digits, spaces and . , _ + - = ( ) only, no "
                             "space or point at the ends, at most 100 characters, and no name that Windows keeps for itself (CON, NUL): %r" % name)
        same = name.casefold()
        for other in (same, same + INPUT_END, same[:-len(INPUT_END)] if same.endswith(INPUT_END) else None):
            if other in seen:
                raise ValueError("two designs would have the same folder: %r and %r" % (seen[other], key))
        seen[same], out[key] = key, name
    return out


def run_many(designs, folder, jobs=None, edition=None):
    """Run several designs, `jobs` at the same time (default: the number of processors). `designs`: {name: path or Design}.
    Returns {name: Results} in the same order; look at `converged`. A design that ran before in this folder with the same input, version
    and edition is read and not run again; if one of them has changed, the new results replace the old ones as soon as they are complete.
    Ctrl-C stops all of them; what has finished stays and is read the next time."""
    if not hasattr(designs, "keys"):
        raise TypeError("designs is a dictionary, {name: path or Design}, not %s" % type(designs).__name__)
    if jobs is not None and (isinstance(jobs, bool) or not isinstance(jobs, int) or jobs < 1):
        raise ValueError("jobs is the number of designs that run at the same time, 1 or more, not %r" % (jobs,))
    e, folder = _edition(edition), os.path.abspath(os.fspath(folder))
    work = {key: (designs[key], os.path.join(folder, name), e, True) for key, name in _folder_names(designs).items()}
    if not work:
        return {}
    os.makedirs(folder, exist_ok=True)
    return _run_all(work, min(jobs or getattr(os, "process_cpu_count", os.cpu_count)() or 1, len(work)))
