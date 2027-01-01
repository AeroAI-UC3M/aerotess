"""Run orchestration: the original driver sequence (aerotess/core/__init__.py AeroTESS.__init__/run/calc/finish) minus every
CPACS/TiXI/TiGL/plot/mind-map step.

  1. input: parsed with the stdlib reader (DOCTYPE/ENTITY refused); a CPACS engine element or a non-empty
     /cpacs/vehicles/aircraft/model is refused (they need TiXI/TiGL); an *empty* model element is accepted (its only
     state effect is engine.thrustTOISA.cpacsImport(path), which is called);
  2. configuration: config.read_config (configuration.json, defaults, toolSettings);
  3. createAircraft, setFixed(config), toolspecific inputs (xmlinput.import_gui), postImportInit;
  4. design point: inputs, calcAuto(config), inits;
  5. finish(): realify; statuses.csv (state of the converged design point); then
     - with the export layer (needs the `cpacs` extra, i.e. lxml, and is on unless
       --no-cpacs3): the original export.cpacsExport (CPACS 2 intermediate in the working directory) and
       export.resultExport (aerotess.m, now with the export-created entries), check, report, payload range,
       then the original AeroTESS.setUIDs and AeroTESS.exportToolspecific (TiXI emulated) on the intermediate,
       exactly in the order of aerotess/core/__init__.py (finish, setUIDs, exportToolspecific); finally the CPACS
       3.5.1 transformation (aerotess.cpacs3) writes toolOutput_cpacs3.xml;
     - without it: aerotess.m by writers.write_m, check, report, payload range;
     payload range = Aircraft.calcPayloadRange (three original calcAuto runs) and PRpoints.csv, if extendedOutput
     or createPlots.
The working directory during the run is a fresh tempfile.mkdtemp() (the core's logger works on ./ReturnDirectory
relative to the working directory); the previous working directory is restored afterwards and the temporary directory
is removed. Before the removal the run's log handler and files are closed, the frames of an interrupted
calculation are released and the garbage collector runs; the removal is retried for about 3.6 s, and a folder still
left is named in the summary and in the command's message.
Outputs: --out must not exist or be an empty folder.
Every output and both logs are written into a staging folder next to --out (.<name>.aerotess-staging-<pid>-<random>,
same volume) and published at the end, after the last interrupt check: renamed to --out, or moved into the existing
empty folder. A run that is interrupted or fails before that removes the staging folder and leaves --out as it was
(parent folders it created are removed again). Non-converging (exit 3) and overflow (exit 4) runs publish their set
the same way. A staging folder left by a run that was killed is removed by the next run into the same --out.
Exit codes: 0 converged; 3 NotConvergingError (ResultOnError.m written); 4 OverflowError in calc; 2 refused input,
missing dependency or file-system error (InputError); 5 calculation or export error: any other
exception raised once the run log is open (from the creation of the model to the CPACS 3.5.1 transformation) and with
no interrupt counted. Nothing is published then; the private working directory is removed; the staging folder is kept
with only aerotess.log in it, whose last record is the exception with its traceback (the console shows one line and
no traceback). That staging folder is removed by the next run into the same --out, like the folder of a killed run.

Robustness: paths are made absolute before the working directory
changes, so relative paths, spaces and non-ASCII characters work; nothing is written outside --out and the temporary
directory; numpy and lxml are imported before the run (a missing or broken numpy is a clear error, a missing or broken
lxml gives the outputs without CPACS and a note); the output directory is checked for writability first; on Windows a warning
is recorded when an output or working path approaches the 260-character limit and long paths are not enabled; Python
warnings raised by the legacy calculation (e.g. numpy RuntimeWarnings in non-converging cases) are written to
aerotess_console.log instead of the console.

Ctrl-C: a SIGINT handler (cli.Interrupts; the command line installs it
when it starts, a direct caller's run installs its own) counts the interrupts. During the calculation it also raises
KeyboardInterrupt; set-up, cleanup and publication only count. An interrupt swallowed by a bare `except:` of the frozen
source no longer lets the run end normally: the runner checks before each output and before the publication, and
raises RunInterrupted (published False: nothing in --out). An interrupt during or after the publication is acted on
afterwards: RunInterrupted with published True (the outputs in --out are complete). The command line prints one line
and exits with status 130 in both cases.
"""
import gc
import hashlib
import importlib
import json
import logging
import os
import re
import secrets
import shutil
import sys
import tempfile
import threading
import time
import traceback
import warnings

from . import __version__, config as cfg, editions, messages, writers, xmlinput
from .cli import Interrupts as _Interrupts

OUTPUT_FILES = ("aerotess.m", "ResultOnError.m", "statuses.csv", "PRpoints.csv", "aerotess.log",
                "aerotess_console.log", "run_summary.json", "toolOutput_cpacs3.xml", "cpacs3_repairs.json",
                "toolOutput_cpacs2_intermediate.xml")
CPACS2_INTERMEDIATE = "toolOutput.xml"                                # default cpacsOutput of the core, in the cwd
CPACS2_OUT = "toolOutput_cpacs2_intermediate.xml"                     # only with write_cpacs2 (verification)
ENTRY_TEMPLATE = "AircraftTypes.%s.Aircraft.aircraft"       # in the package of the edition; aerotess/core/__init__.py:73
AIRCRAFT_TYPE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
OFFPATH_PREFIXES = ("aerotess.core.Lib", "aerotess.corrected.Lib", "matplotlib", "pylab", "mpl_toolkits", "scipy", "networkx", "lxml")
EXIT_CONVERGED, EXIT_USAGE, EXIT_NOT_CONVERGING, EXIT_OVERFLOW = 0, 2, 3, 4
EXIT_CALC_ERROR = 5                 # calculation or export error; nothing published
WINDOWS_MAX_PATH = 260              # MAX_PATH, including the terminating NUL
LONG_PATH_MARGIN = 20               # warn when a path is within this many characters of the limit
LONGEST_WORKDIR_FILE = os.path.join("ReturnDirectory", "aerotess.log")   # deepest name used in the working directory
STAGING_TAG = ".aerotess-staging-"  # staging folder next to --out: .<name>.aerotess-staging-<process id>-<random>
RETRY_DELAYS = (0.05, 0.1, 0.2, 0.4, 0.8, 1.0, 1.0)   # seconds between removal attempts:
                                                      # 3.55 s in all


class InputError(Exception):
    """Refused input or setup error (exit 2)."""


def sha256_file(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def export_available():
    """(True, '') if the CPACS export layer can run (lxml importable), else (False, reason). lxml is a normal
    dependency; it is imported here, so that a missing package and a broken binary (e.g. a wheel for
    another architecture: ImportError/OSError) both give the graceful fallback. scipy is not needed: the core
    evaluates the export's interp1d as SciPy 1.1.0 did, with numpy (rule EXPN-03)."""
    try:
        import lxml.etree  # noqa: F401
    except (ImportError, OSError) as e:
        return False, ("CPACS output needs lxml, which cannot be imported (%s: %s); repair the installation with: "
                       "python -m pip install --force-reinstall lxml" % (type(e).__name__, e))
    return True, ""


def interrupted_chain(e):
    """True when a KeyboardInterrupt is in the exception's chain (numpy turns an interrupt inside its C
    extension's import into an ImportError)."""
    seen = set()
    while e is not None and id(e) not in seen:
        if isinstance(e, KeyboardInterrupt):
            return True
        seen.add(id(e))
        e = e.__cause__ or e.__context__
    return False


def require_numpy(interrupts=None):
    """Import numpy before anything runs; InputError with a repair command if it is missing or broken. An
    import that failed because of a Ctrl-C (a KeyboardInterrupt in its exception chain, or an interrupt already
    counted) is reported as an interrupt (KeyboardInterrupt), not as a broken installation."""
    try:
        import numpy
    except (ImportError, OSError) as e:
        if interrupted_chain(e) or (interrupts is not None and interrupts.count):
            raise KeyboardInterrupt from e
        raise InputError("numpy cannot be imported (%s: %s); repair the installation with: python -m pip install "
                         "--force-reinstall numpy" % (type(e).__name__, e))
    return numpy.__version__


def long_paths_enabled():
    """Windows: True when the LongPathsEnabled policy is set (Python then accepts paths beyond MAX_PATH)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\FileSystem") as k:
            return bool(winreg.QueryValueEx(k, "LongPathsEnabled")[0])
    except (ImportError, OSError):
        return False


def path_length_warnings(out, workdir, is_windows=None, long_paths=None):
    """Warnings for output and working paths near the Windows MAX_PATH limit (empty elsewhere or when long paths are
    enabled). The deepest paths are <out>/<longest output name> and <workdir>/ReturnDirectory/aerotess.log."""
    is_windows = (os.name == "nt") if is_windows is None else is_windows
    if not is_windows:
        return []
    if long_paths is None:
        long_paths = long_paths_enabled()
    if long_paths:
        return []
    out_file = os.path.join(out, max(OUTPUT_FILES, key=len))
    work_file = os.path.join(workdir, LONGEST_WORKDIR_FILE, CPACS2_INTERMEDIATE)
    warns = []
    for label, p in (("output", out_file), ("temporary working", work_file)):
        if len(p) >= WINDOWS_MAX_PATH - LONG_PATH_MARGIN:
            warns.append("%s path is %d characters long, close to the Windows limit of %d (%s); use a shorter folder "
                         "or enable long paths" % (label, len(p), WINDOWS_MAX_PATH - 1, p))
    return warns


def check_output_dir(out):
    """--out must not exist or be an empty folder: the outputs are published into it as a whole
    when the run has finished. An existing folder is checked for writability (a probe file is created and removed).
    Returns True when it exists."""
    if os.path.lexists(out) and not os.path.isdir(out):
        raise InputError("output path exists and is not a directory: %s" % out)
    if not os.path.isdir(out):
        return False
    try:
        names = sorted(os.listdir(out))
    except OSError as e:
        raise InputError("cannot read the output directory %s (%s)" % (out, e.strerror or e))
    if names:
        raise InputError("refusing to overwrite or add to %s: the output folder is not empty (it contains %s); choose "
                         "a new or empty folder" % (out, ", ".join(names[:5]) + (", ..." if len(names) > 5 else "")))
    try:
        fd, probe = tempfile.mkstemp(prefix=".aerotess_write_test_", dir=out)
        os.close(fd)
        os.remove(probe)
    except OSError as e:
        raise InputError("cannot write to the output directory %s (%s); choose a folder where you can create files"
                         % (out, e.strerror or e))
    return True


def staging_pattern(name):
    """Names of the staging folders of runs into <parent>/<name>: .<name>.aerotess-staging-<process id>-<random>."""
    return re.compile(r"^\.%s%s(\d+)-[0-9a-f]+$" % (re.escape(name), re.escape(STAGING_TAG)))


def process_exists(pid):
    """True if a process with this id runs on this computer, or if that cannot be ruled out."""
    if pid == os.getpid():
        return False                  # this run has no staging folder yet: one with its id is from an earlier process
    if os.name == "nt":
        return _windows_process_exists(pid)
    try:
        os.kill(pid, 0)               # POSIX: signal 0 only checks that the process exists
    except ProcessLookupError:
        return False
    except OSError:                   # e.g. PermissionError: it exists and belongs to another user
        return True
    return True


def _windows_process_exists(pid):
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.OpenProcess.restype = wintypes.HANDLE
    k.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    k.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    k.CloseHandle.argtypes = (wintypes.HANDLE,)
    h = k.OpenProcess(0x1000, False, pid)                         # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ctypes.get_last_error() != 87                       # ERROR_INVALID_PARAMETER: no such process
    try:
        code = wintypes.DWORD()
        return not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value == 259     # STILL_ACTIVE
    finally:
        k.CloseHandle(h)


def is_link(path):
    """A symbolic link or, on Windows, a junction: a second name of a folder that belongs to somebody else."""
    return os.path.islink(path) or os.path.isjunction(path)


def remove_stale_staging(out):
    """Staging folders left next to --out by an earlier run that could not clean up (killed with SIGKILL or the Task
    Manager, a power loss): removed when the process that created it no longer runs, else left in place. Nothing else
    is touched. Returns (removed, kept) lists of paths."""
    parent, name = os.path.split(out)
    pattern = staging_pattern(name)
    removed, kept = [], []
    try:
        names = sorted(os.listdir(parent))
    except OSError:
        return removed, kept
    for n in names:
        m = pattern.match(n)
        p = os.path.join(parent, n)
        if not m or is_link(p) or not os.path.isdir(p):
            continue
        if not process_exists(int(m.group(1))) and remove_workdir(p):
            removed.append(p)
        else:
            kept.append(p)
    return removed, kept


WORKDIR_PREFIX = "aerotess_run_%d_"   # the private working folder names its process id
WORKDIR_RE = re.compile(r"^aerotess_run_(\d+)_")


def remove_stale_workdirs(tmpdir=None):
    """EMPTY private working folders aerotess_run_<pid>_* in the temporary directory whose process
    no longer runs (left by a run killed with SIGKILL) are removed; a folder that is not empty, a symbolic link or a junction, a
    folder of a running process and a folder without a process id in its name are left alone.
    Never raises. Returns the removed paths."""
    tmpdir = tmpdir or tempfile.gettempdir()
    removed = []
    try:
        names = sorted(os.listdir(tmpdir))
    except OSError:
        return removed
    for n in names:
        m = WORKDIR_RE.match(n)
        p = os.path.join(tmpdir, n)
        try:
            if not m or is_link(p) or not os.path.isdir(p) or os.listdir(p):
                continue
            if not process_exists(int(m.group(1))):
                os.rmdir(p)
                removed.append(p)
        except OSError:
            continue
    return removed


def make_staging(out):
    """Create the staging folder next to --out (same parent, so the same volume: publication is a rename; a private
    temporary folder may be on another volume, where os.replace is a copy). Missing parent folders are created, and
    removed again by remove_created if the run publishes nothing. The folder gets the default mode (0o777 minus the
    umask), as os.makedirs(--out) gave it before. Returns (staging path, created parent folders, outermost first)."""
    parent, name = os.path.split(out)
    missing = []
    p = parent
    while not os.path.isdir(p):
        missing.append(p)
        if os.path.dirname(p) == p:
            break
        p = os.path.dirname(p)
    created = []
    try:
        for d in reversed(missing):
            try:
                os.mkdir(d)
            except FileExistsError:
                continue
            created.append(d)
        for _ in range(100):
            path = os.path.join(parent, ".%s%s%d-%s" % (name, STAGING_TAG, os.getpid(), secrets.token_hex(4)))
            try:
                os.mkdir(path)
            except FileExistsError:
                continue
            return path, created
        raise FileExistsError("no free staging folder name next to %s" % out)
    except OSError:
        remove_created(created)
        raise


def remove_created(created):
    """Remove the parent folders make_staging created (innermost first), if they are empty."""
    for d in reversed(created):
        try:
            os.rmdir(d)
        except OSError:
            break


def retry_delays(attempts=None, delay=None):
    """The waits between attempts: RETRY_DELAYS (back-off, about 3.6 s in all), or `delay` seconds each; `attempts`
    limits the number of attempts."""
    delays = list(RETRY_DELAYS) if delay is None else [delay] * len(RETRY_DELAYS)
    if attempts is not None:
        delays = (delays + delays[-1:] * attempts)[:max(attempts - 1, 0)]
    return delays


def remove_workdir(path, attempts=None, delay=None, rmtree=None):
    """Remove a folder of the run: the temporary working directory, or a staging folder that is not published. A file
    in it may still be open for a moment on Windows (a virus scanner; the run's own files are closed before this is
    called): between attempts the garbage collector runs and the wait grows, about 3.6 s in
    all. Returns True when it is gone."""
    rmtree = rmtree or shutil.rmtree
    delays = retry_delays(attempts, delay)
    for i in range(len(delays) + 1):
        try:
            rmtree(path)
        except FileNotFoundError:
            return True
        except OSError:
            pass
        if not os.path.lexists(path):
            return True
        if i < len(delays):
            gc.collect()
            time.sleep(delays[i])
    return not os.path.lexists(path)


def _retry(action):
    """action() with the waits of RETRY_DELAYS after a PermissionError (Windows: a file in use for a moment)."""
    for wait in retry_delays() + [None]:
        try:
            return action()
        except PermissionError:
            if wait is None:
                raise
            gc.collect()
            time.sleep(wait)


def publish(staging, out):
    """Make the staged outputs the contents of --out. When --out does not exist, the staging
    folder is renamed to it (one atomic step). When it exists (empty), the files are moved into it one by one with
    os.replace on the same volume, run_summary.json last, so that the folder itself is kept (its permissions; a terminal
    or file browser may have it open, and Windows cannot remove a folder in use); if a move fails, the files already
    moved are moved back. Returns how the outputs were published."""
    if not os.path.isdir(out):
        try:
            _retry(lambda: os.rename(staging, out))
            return "renamed"
        except OSError:
            if not os.path.isdir(out):
                raise                                     # else --out was created meanwhile: moved into it below
    if os.listdir(out):
        raise OSError("the output folder %s is no longer empty; the outputs were not published" % out)
    names = sorted(os.listdir(staging), key=lambda n: (n == "run_summary.json", n))
    moved = []
    try:
        for n in names:
            _retry(lambda: os.replace(os.path.join(staging, n), os.path.join(out, n)))
            moved.append(n)
    except OSError:
        for n in reversed(moved):
            try:
                os.replace(os.path.join(out, n), os.path.join(staging, n))
            except OSError:
                pass
        raise
    try:
        os.rmdir(staging)
    except OSError:
        pass                                              # empty; removed by the next run into --out
    return "moved into the existing empty folder"


class RunError(Exception):
    """An exception of the calculation or the export (exit 5). kind: the exception's type name;
    text: its message (first line, at most 200 characters; may be empty); log_path: the kept run log, or None when it
    could not be kept; left: folders of the run that could not be removed."""

    def __init__(self, kind, text, log_path, left=()):
        Exception.__init__(self, kind)
        self.kind, self.text, self.log_path, self.left = kind, text, log_path, list(left)

    def line(self):
        what = "%s: %s" % (self.kind, self.text) if self.text else self.kind
        where = ("run log: %s" % self.log_path) if self.log_path else "the run log could not be kept"
        return "calculation or export error (%s); nothing published; %s" % (what, where)


def _calc_error(failure):
    """The record of an exception: type name, first message line (at most 200 characters), formatted traceback.
    Called before release_frames clears the frames."""
    text = str(failure).strip().splitlines()[0] if str(failure).strip() else ""
    if len(text) > 200:
        text = text[:197] + "..."
    return {"kind": type(failure).__name__, "text": text,
            "traceback": "".join(traceback.format_exception(type(failure), failure, failure.__traceback__))}


def _keep_run_log(staging):
    """Remove every staged entry except aerotess.log (retried as the other removals). True if only the log is left."""
    for n in os.listdir(staging):
        if n == "aerotess.log":
            continue
        p = os.path.join(staging, n)
        if os.path.isdir(p) and not is_link(p):
            if not remove_workdir(p):
                return False
        else:
            _retry(lambda: os.remove(p))
    return os.listdir(staging) == ["aerotess.log"]


class RunInterrupted(KeyboardInterrupt):
    """Ctrl-C during `aerotess run`. published: the complete outputs were in --out before the interrupt was
    acted on (it came during or after the publication); left: folders of the run that could not be removed."""

    def __init__(self, published=False, left=()):
        KeyboardInterrupt.__init__(self)
        self.published = published
        self.left = list(left)


# Characters of aerotess.log. An iteration writes about 10 000, a design that converges needs 400 to 800 iterations, and the default stops
# at 1 000: the log of a design is complete. A point of the payload-range diagram needs 6 to 8 iterations.
LOG_LIMIT = 20000000                # for the design
LOG_LIMIT_POINT = 5000000           # for each of the three points of the payload-range diagram
LOG_START = "AeroTESS CALCAuto"     # the core writes these lines at the start, in every iteration and at the end of a calculation
LOG_ITERATION = "AeroTESS CALC: Iteration"
LOG_KEPT = (LOG_START, LOG_ITERATION)
PROGRESS_EVERY = 20.                # seconds


class _RunLog(logging.FileHandler):
    """aerotess.log of one run. Records after close() are dropped: a closed FileHandler reopens its file on the next
    record, and the core's loggers keep their handlers.

    The log of one calculation (the design, or a point of the payload-range diagram) has a limit: a diagram that does not converge
    would write about 100 MB. After the limit only iterations, warnings and errors are written, until the calculation ends."""
    done = False
    written = runs = 0
    full = False
    iteration = ""

    def format(self, record):
        text = logging.FileHandler.format(self, record)
        self.written += len(text) + 1
        return text

    def note(self, record):
        """The start of a calculation, its end, or one of its iterations."""
        if record.msg == LOG_START:
            self.written, self.full, self.runs, self.iteration = 0, False, self.runs + 1, ""
        elif record.msg.startswith(LOG_START):
            self.written, self.full = 0, False
        elif record.msg.startswith(LOG_ITERATION):
            self.iteration = ", " + record.getMessage().split(": ")[-1].lower()

    def where(self):
        """Where a long calculation is, for the user."""
        return ("the design" if self.runs < 2 else "point %d of 3 of the payload-range diagram" % (self.runs - 1)) + self.iteration

    def close(self):
        self.done = True
        logging.FileHandler.close(self)

    def emit(self, record):
        if self.done:
            return
        if isinstance(record.msg, str) and record.msg.startswith(LOG_KEPT):
            self.note(record)
        elif self.full and record.levelno < logging.WARNING:
            return
        logging.FileHandler.emit(self, record)
        limit = LOG_LIMIT if self.runs < 2 else LOG_LIMIT_POINT
        if self.written > limit and not self.full:
            self.full = True
            logging.FileHandler.emit(self, logging.makeLogRecord({
                "name": "aerotess", "levelno": logging.WARNING, "levelname": "WARNING",
                "msg": "aerotess: the log of this calculation has reached %d MB; from here on only iterations, warnings and errors are written"
                       % (limit // 1000000)}))


class _Progress(threading.Thread):
    """A line every PROGRESS_EVERY seconds that says where the calculation is. It has its own clock, because one iteration can take for ever
    (a very small consumption: the program flies in steps of 1 km until the fuel is used). It only reads the log handler."""

    def __init__(self, log, progress):
        threading.Thread.__init__(self, name="aerotess-progress", daemon=True)
        self.log, self.progress, self.over = log, progress, threading.Event()

    def run(self):
        while not self.over.wait(PROGRESS_EVERY) and not self.log.done:
            try:
                self.progress("still calculating: " + self.log.where())
            except (OSError, ValueError):                                      # nobody reads the output any more
                return


def release_frames(exc):
    """Drop the local variables of the frames of an exception and of its context. An
    interrupted frame of the frozen source can hold an open file (export.cpacsExport writes the CPACS 2 intermediate
    with outfile = open(path, 'w') ... outfile.close()); the traceback keeps the frame, and with it the file, until the
    exception is gone, and Windows cannot delete an open file."""
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        traceback.clear_frames(exc.__traceback__)
        exc = exc.__context__ or exc.__cause__


class _Driver(object):
    """The two attributes of the class AeroTESS of an edition that setUIDs and exportToolspecific read."""

    def __init__(self, aircraft, cpacs_out):
        self.aircraft = aircraft
        self.cpacsOut = cpacs_out


def payload_range_failure(e):
    """The record of a payload-range diagram that failed after the design had converged (0.2): type name and first line."""
    r = _calc_error(e)
    r["line"] = ("the payload-range diagram failed (%s); the design is complete and was written, without PRpoints.csv; "
                 "details in aerotess.log" % (r["kind"] + (": " + r["text"] if r["text"] else "")))
    return r


def run(input_path, out_dir, config_path=None, cpacs3=None, write_cpacs2=False, interrupts=None, tell=None, edition=None, progress=None):
    """Run one design case with one edition of the calculation (editions.py; None: the default one). Returns (exit code,
    summary dict). Raises InputError for refused input and RunInterrupted
    (a KeyboardInterrupt) for Ctrl-C.

    cpacs3: None = run the export layer and write toolOutput_cpacs3.xml when the `cpacs` extra is installed;
    True = require it (InputError if missing); False = no export layer, no CPACS output.
    write_cpacs2: also copy the CPACS 2 intermediate to --out (internal verification).
    interrupts: the command line's cli.Interrupts (installed from its start); None = the run installs its own from just
    before the staging folder is created and restores the previous handler at the end (direct callers, tests).
    tell: called with each warning about the input before the calculation starts; summary["warnings"] holds every warning.
    progress: called now and then with one line during a long calculation."""
    t0 = time.time()
    ed = editions.get(edition)
    inp = os.path.abspath(input_path)
    out = os.path.abspath(out_dir)
    if not os.path.isfile(inp):
        raise InputError("input file not found: %s" % input_path)
    if config_path is not None and not os.path.isfile(config_path):
        raise InputError("configuration file not found: %s" % config_path)
    numpy_version = require_numpy(interrupts)
    try:
        root = xmlinput.parse(inp)                    # refuses DOCTYPE/ENTITY before anything runs
    except xmlinput.UnsafeXML as e:
        raise InputError(str(e))
    except OSError as e:                              # e.g. permission denied, file locked by another program
        raise InputError("cannot read the input file %s (%s)" % (input_path, e.strerror or e))
    except Exception as e:                            # expat.ExpatError and friends
        raise InputError("input is not well-formed XML: %s" % e)
    try:
        note = xmlinput.old_block_note(root)          # a file of 0.1 is read, with one line that gives the new name
    except xmlinput.TwoBlocks as e:
        raise InputError(str(e))
    summary = {"label": "AeroTESS %s, edition %s" % (__version__, ed.name), "aerotess": __version__, "edition": ed.name, "source_digest": ed.digest,
        "python": sys.version.split()[0], "input": inp, "input_sha256": sha256_file(inp)}
    if xmlinput.find(root, "/cpacs/vehicles/engines/engine") is not None:
        raise InputError("input has /cpacs/vehicles/engines/engine: engine.cpacsImport needs TiXI (not supported)")
    model = xmlinput.find(root, "/cpacs/vehicles/aircraft/model")
    if model is not None and (model.children or "".join(model.text).strip()):
        raise InputError("input has a non-empty /cpacs/vehicles/aircraft/model: importCPACS needs TiXI/TiGL "
                         "(not supported)")
    if config_path is None:
        config_path = cfg.default_config_path(inp)
    try:
        config, used, about_settings = cfg.read_config(root, config_path, ed.package)
    except (ValueError, OSError) as e:
        raise InputError("configuration: %s" % e)
    if not AIRCRAFT_TYPE.match(str(config.get("aircraftType", ""))):
        raise InputError("configuration: invalid aircraftType %r" % config.get("aircraftType"))
    roe = config.get("resultOnErrorFile")
    if not isinstance(roe, str) or roe in ("", ".", "..") or os.path.basename(roe) != roe or "\\" in roe:
        raise InputError("configuration: resultOnErrorFile must be a plain file name (got %r)" % (roe,))
    if roe.lower() in [n.lower() for n in OUTPUT_FILES + (CPACS2_OUT,) if n != "ResultOnError.m"]:
        raise InputError("configuration: resultOnErrorFile is %r, the name of another output file; choose another name" % roe)
    summary["config_file"] = used
    summary["config"] = {k: config[k] for k in cfg.READ_KEYS if k in config}
    summary["notes"] = [note] if note else []
    available, reason = export_available()
    if cpacs3 and not available:
        raise InputError(reason)
    export = available if cpacs3 is None else bool(cpacs3)
    summary["export_layer"] = export
    if not export:
        summary["cpacs3"] = {"written": False, "reason": reason if cpacs3 is None else "disabled (--no-cpacs3)"}
    check_output_dir(out)                             # absent or an empty folder; writable

    own = interrupts is None
    if own:                                           # Ctrl-C is never swallowed
        interrupts = _Interrupts()
        interrupts.install()
    prev_cwd = os.getcwd()
    staging = cwd = None
    stale_wd = []
    created, left = [], []
    published = False
    removed = None
    fh = console = stream = None
    saved = {}
    shown = []
    saved_showwarning = warnings.showwarning
    failure = None
    try:
        interrupts.check()                            # an interrupt so far: nothing is created
        stale, kept = remove_stale_staging(out)
        try:
            staging, created = make_staging(out)
        except OSError as e:
            raise InputError("cannot write to the output directory %s (%s); choose a folder where you can create "
                             "files" % (out, e.strerror or e))
        try:
            stale_wd = remove_stale_workdirs()
            cwd = tempfile.mkdtemp(prefix=WORKDIR_PREFIX % os.getpid())
        except OSError as e:
            raise InputError("cannot create a temporary working directory in %s (%s); set TEMP/TMPDIR to a writable "
                             "folder" % (tempfile.gettempdir(), e.strerror or e))
        summary["warnings"] = path_length_warnings(staging, cwd)
        os.chdir(cwd)
        summary["cwd"] = cwd
        interrupts.arm()
        # The two known compile-time SyntaxWarnings of the legacy source are not shown to users: `is` with a str
        # literal in Handler/Parameter.py. Only SyntaxWarnings from files of the
        # packages of the calculation.
        warnings.filterwarnings("ignore", category=SyntaxWarning, module=r".*[\\/]aerotess[\\/](core|corrected)[\\/].*")
        summary["numpy"] = numpy_version
        try:
            mod = ed.module(ENTRY_TEMPLATE % config["aircraftType"])
        except ImportError as e:
            raise InputError("configuration: aircraftType %r not available (%s)" % (config["aircraftType"], e))
        NotConvergingError = ed.module("Handler.Exceptions").NotConvergingError
        zeroLogger = ed.module("Lib.Log.log").zeroLogger
        os.mkdir("ReturnDirectory")
        fh = _RunLog(os.path.join(staging, "aerotess.log"), encoding="utf-8")
        fh.setFormatter(logging.Formatter('%(asctime)s %(levelname)-8s %(message)s'))
        fh.setLevel(logging.DEBUG)
        fh.emit(logging.makeLogRecord({"name": "aerotess", "levelno": logging.INFO, "levelname": "INFO",
                                       "msg": "%s, source digest %s" % (summary["label"], ed.digest)}))
        if progress is not None:
            saved["progress"] = _Progress(fh, progress)
            saved["progress"].start()
        saved["logger"] = zeroLogger
        saved["file_handle"] = zeroLogger._FileHandle
        zeroLogger._FileHandle = fh
        console = open(os.path.join(staging, "aerotess_console.log"), "w", encoding="utf-8")
        console.write(summary["label"] + "\n")
        if zeroLogger._StreamHandle is not None:
            stream = zeroLogger._StreamHandle
            saved["stream"] = stream.setStream(console)

        def to_console_log(message, category, filename, lineno, file=None, line=None):
            # Python warnings of the calculation go to aerotess_console.log (the warning filters are unchanged)
            shown.append(1)
            console.write(warnings.formatwarning(message, category, filename, lineno, line))
        warnings.showwarning = to_console_log

        aircraft = mod.Aircraft()                                         # createAircraft
        aircraft.setFixed(config)
        records = xmlinput.import_gui(aircraft, inp)
        summary["toolspecific_parameters"] = len(records)
        # what each input line reached and what was applied (an unresolved name is not an error in the original
        # importer: it stays on the last object found, and the failed action is only recorded here)
        summary["toolspecific_inputs"] = [{k: r[k] for k in ("component", "name", "value", "status", "target",
                                                              "actions")} for r in records]
        for text in about_settings + messages.about_file(root) + messages.about_inputs(records, ed.name) + (
                messages.missing_inputs(aircraft) if ed.name == "legacy" else []):
            summary["warnings"].append(text)
            if tell is not None:
                tell(text)
        problem = messages.refused_input(records) if ed.name != "legacy" else None
        if problem:
            raise InputError(problem)
        problem = messages.wing_without_cpacs(aircraft) if cpacs3 else None
        if problem:                                                       # asked for with --cpacs3, and this edition cannot write it
            raise InputError("--cpacs3: " + problem.replace("was written", "can be written").replace("Every other output is complete; f", "F"))
        if model is not None:                                             # empty model element
            aircraft.engine.thrustTOISA.cpacsImport(inp)
            summary["empty_model_element"] = "importCPACS bypassed; engine.thrustTOISA.cpacsImport(path) called"
        aircraft.postImportInit(inp)

        code = EXIT_CONVERGED
        try:
            aircraft.inputs()
            aircraft.calcAuto(deviationAmplitude=config["deviationAmplitude"], debug=config["debug"],
                              maxIterations=config["maxIterations"], update=config["updateOnTheFly"])
            aircraft.inits()
            summary["outcome"] = "converged"
        except ed.refused() as e:                                         # an input that this edition does not accept
            raise InputError(str(e))
        except NotConvergingError as e:
            summary["warnings"] += ["the design does not converge: " + a for a in e.args if isinstance(a, str)]
            interrupts.check()
            summary["outcome"] = "NotConvergingError"
            n, anomalies = writers.write_m(aircraft, os.path.join(staging, config["resultOnErrorFile"]))
            if ed.name != "legacy":
                writers.add_edition(os.path.join(staging, config["resultOnErrorFile"]), ed.name)
            summary["result_on_error_file"] = config["resultOnErrorFile"]
            code = EXIT_NOT_CONVERGING
        except OverflowError as e:
            summary["outcome"] = "OverflowError: %s" % e
            code = EXIT_OVERFLOW
        # an interrupt swallowed by a bare `except:` of the frozen source stops the run here, before any final output
        interrupts.check()
        if code == EXIT_CONVERGED:
            aircraft.realify()                                            # finish(): realify
            interrupts.check()
            writers.write_statuses(aircraft, os.path.join(staging, "statuses.csv"))
            cpacs2 = os.path.join(cwd, CPACS2_INTERMEDIATE)
            if export:
                exportLib = ed.module("Lib.CPACS.Export.export")
                exportLib.cpacsExport(aircraft, cpacs2)                   # finish(): CPACS 2 export
                interrupts.check()
                exportLib.resultExport(aircraft, os.path.join(staging, "aerotess.m"), componentWise=True)
                summary["m_lines"] = writers.count_lines(os.path.join(staging, "aerotess.m"))
            else:
                n, anomalies = writers.write_m(aircraft, os.path.join(staging, "aerotess.m"))
                summary["m_lines"] = n
                summary["m_value_type_anomalies"] = anomalies
            if ed.name != "legacy":
                writers.add_edition(os.path.join(staging, "aerotess.m"), ed.name)
            interrupts.check()
            aircraft.check()
            aircraft.report()
            summary["warnings"] += (messages.about_kept_values(aircraft, records, ed.name == "legacy") + messages.about_edition(ed, aircraft)
                                    + messages.about_results(aircraft))
            if config["extendedOutput"] or config["createPlots"]:
                design = [(p, dict.__getitem__(p, "value"), dict.__getitem__(p, "status"))
                          for p in aircraft.getParameters(True) if hasattr(p, "resultExport")]
                points = os.path.join(staging, "PRpoints.csv")
                mission_fuel = dict.get(aircraft.fuel.mFM, "value")       # the diagram changes it
                try:
                    data = aircraft.calcPayloadRange()                    # createPlots -> calcPayloadRange
                    interrupts.check()
                    writers.write_prpoints(data, points)
                    summary["payload_range"] = {k: data[k] for k in ("range", "payload", "fuel", "takeoffMass",
                                                                       "landingMass", "designRange", "maxRange")}
                    problem = messages.about_diagram(data, mission_fuel)
                    if problem:
                        summary["warnings"].append(problem)
                except OSError:                                           # the file system, not the calculation
                    raise
                except Exception as e:                                    # the design is complete: only the diagram fails
                    interrupts.check()                                    # an interrupt stays an interrupt
                    if os.path.exists(points):
                        os.remove(points)
                    for p, value, status in design:                       # the state before the diagram: the rest of the
                        dict.__setitem__(p, "value", value)               # export is that of a run without it
                        dict.__setitem__(p, "status", status)
                    problem = payload_range_failure(e)
                    summary["payload_range"] = {"failed": problem["kind"], "message": problem["text"]}
                    summary["warnings"].append(problem["line"])
                    fh.handle(logging.makeLogRecord({"name": "aerotess", "levelno": logging.ERROR, "levelname": "ERROR",
                                                     "msg": "aerotess: the payload-range diagram failed\n"
                                                            + problem["traceback"].rstrip()}))
            else:
                summary["payload_range"] = "not computed (extendedOutput and createPlots are false)"
            if export:
                driver = _Driver(aircraft, cpacs2)
                ed.module().AeroTESS.setUIDs(driver)                           # aerotess/core/__init__.py:195-196
                ed.module().AeroTESS.exportToolspecific(driver)
                interrupts.check()
                summary["cpacs2_intermediate_sha256"] = sha256_file(cpacs2)
                if write_cpacs2:
                    shutil.copyfile(cpacs2, os.path.join(staging, CPACS2_OUT))
                problem = messages.wing_without_cpacs(aircraft)
                if problem:                                               # no file instead of one that is not valid
                    summary["cpacs3"] = {"written": False, "reason": problem}
                    summary["warnings"].append(problem)
                else:
                    from . import cpacs3 as cpacs3mod
                    summary["cpacs3"] = cpacs3mod.write(cpacs2, os.path.join(staging, "toolOutput_cpacs3.xml"),
                                                        os.path.join(staging, "cpacs3_repairs.json"), summary,
                                                        check=interrupts.check)
        interrupts.check()
        interrupts.hold()             # from here Ctrl-C is counted only; cleanup and publication complete
        warnings.showwarning = saved_showwarning
        _release_logs(fh, console, stream, saved)
        summary["calcAuto_iteration_lines"] = writers.iteration_runs(os.path.join(staging, "aerotess.log"))
        summary["offpath_modules_loaded"] = sorted(m for m in sys.modules if any(
            m == p or m.startswith(p + ".") for p in OFFPATH_PREFIXES))
        summary["python_warnings"] = len(shown)
        summary["exit_code"] = code
        os.chdir(prev_cwd)
        gc.collect()
        removed = remove_workdir(cwd)
        summary["workdir_removed"] = removed
        if not removed:
            left.append(cwd)
            summary["workdir_left"] = cwd
        if stale or kept:
            summary["staging_leftovers"] = {"removed": stale, "kept_in_use": kept}
        if stale_wd:                                  # only when an empty folder of a dead run was found
            summary["stale_workdirs_removed"] = stale_wd
        summary["seconds"] = round(time.time() - t0, 2)
        interrupts.check()
        with open(os.path.join(staging, "run_summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=1, default=repr)
            f.write("\n")
        interrupts.check()            # the last check: an interrupt before here publishes nothing
        summary["published"] = publish(staging, out)
        published = True
    except BaseException as e:
        failure = e
    # cleanup, always, with Ctrl-C counted only
    interrupts.hold()
    calc_error = None                 # decided after hold() and only without a counted interrupt
    if (failure is not None and fh is not None and staging is not None and not published
            and isinstance(failure, Exception) and not isinstance(failure, (InputError, OSError))
            and not interrupts.count):
        calc_error = _calc_error(failure)
        fh.handle(logging.makeLogRecord({"name": "aerotess", "levelno": logging.ERROR, "levelname": "ERROR",
                                         "msg": "aerotess: uncaught %s during the calculation or export; nothing "
                                                "published (exit %d)\n%s" % (calc_error["kind"], EXIT_CALC_ERROR,
                                                                              calc_error["traceback"].rstrip())}))
        fh.flush()
    warnings.showwarning = saved_showwarning
    _release_logs(fh, console, stream, saved)
    try:
        os.chdir(prev_cwd)
    except OSError:
        pass
    if failure is not None:
        release_frames(failure)
    gc.collect()
    if cwd is not None and removed is None and not remove_workdir(cwd):
        left.append(cwd)
    kept_log = None
    if staging is not None and not published and calc_error is not None and not interrupts.count:
        try:
            if _keep_run_log(staging):
                kept_log = os.path.join(staging, "aerotess.log")
        except OSError:
            kept_log = None
    if staging is not None and not published and kept_log is None:
        if not remove_workdir(staging):
            left.append(staging)
        remove_created(created)
    if own:
        interrupts.restore()
    if failure is not None:
        if isinstance(failure, KeyboardInterrupt) or interrupts.count:   # an error after an interrupt: interrupted
            if kept_log is not None:                  # an interrupt during the cleanup: nothing is kept
                if not remove_workdir(staging):
                    left.append(staging)
                remove_created(created)
            raise RunInterrupted(False, left) from None
        if calc_error is not None:                    # exit 5, one line, no traceback
            raise RunError(calc_error["kind"], calc_error["text"], kept_log, left) from None
        if left and isinstance(failure, (InputError, OSError)):
            failure.left = left
        raise failure
    if interrupts.count:              # during or after the publication: the outputs are complete
        raise RunInterrupted(True, left)
    return code, summary


def _release_logs(fh, console, stream, saved):
    """Close the run's aerotess.log handler and aerotess_console.log and give the core's console handler and
    zeroLogger._FileHandle their previous values (idempotent)."""
    if "progress" in saved:
        saved.pop("progress").over.set()
    if stream is not None and "stream" in saved:
        stream.setStream(saved.pop("stream"))
    if "file_handle" in saved:
        saved.pop("logger")._FileHandle = saved.pop("file_handle")
    if console is not None:
        console.close()
    if fh is not None:
        fh.close()
