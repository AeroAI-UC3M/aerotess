"""Command line: `aerotess run INPUT.xml --out DIR [--edition legacy|corrected] [--config FILE] [--cpacs3 | --no-cpacs3] [--quiet]`,
`aerotess selftest [--edition legacy|corrected|all] [--cases ID,...] [--tier 1|2|auto] [--keep DIR] [--quiet]`,
`aerotess view RESULTS_DIR [--out FILE.html] [--title TEXT] [--note TEXT] [--no-open]`,
`aerotess export RESULTS [--to FORMAT,...] [--out DIR] [--size METRES]` and `aerotess --version`.
If the `aerotess` command is not found (on Windows the Python Scripts folder is often not on PATH), the same commands
run as `python -m aerotess ...` or, on Windows, `py -m aerotess ...`.

CPACS output: by default the export layer runs and toolOutput_cpacs3.xml is written; lxml is a
normal dependency. If lxml cannot be imported, a note is printed and the other outputs are written. --cpacs3 requires it (exit 2 if missing); --no-cpacs3 skips it.

Exit status: 0 converged (run) or every case passed (selftest); 1 the self-test failed; 2 usage error, refused input,
missing dependency or file-system error; 3 the design did not converge (NotConvergingError, ResultOnError.m written);
4 OverflowError during the calculation; 5 calculation or export error: an exception of the calculation
or the CPACS export; nothing is published, one line names the kept run log (aerotess.log in the run's staging folder
next to --out, with the traceback), no traceback on the console; 130 interrupted (Ctrl-C), no traceback: `aerotess run` prints one line on the
error stream and removes its temporary folders; `aerotess selftest` stops its running cases, starts no further
case, removes its temporary work directory and prints one line that says so.

Outputs of `aerotess run`: --out must not exist or be an empty folder; the outputs are written into
a staging folder next to it and published into it when the run has finished. An interrupted run leaves --out as it was
("interrupted; no outputs were written"); an interrupt during or after the publication leaves the complete outputs
("interrupted after the run had finished; its outputs in DIR are complete"); both end with status 130.
Ctrl-C from the start of the command to its end: see main(). Before main() runs (the interpreter's
start-up, about 20 ms) Ctrl-C may end the command with the platform's interrupt code and no message; nothing is written
then.

Console output is plain ASCII apart from file paths; characters the console cannot encode (e.g. a Windows cp1252/cp850
console or a redirected output) are written as backslash escapes instead of failing. A pipe whose reader has gone is not an error.
"""
import errno
import os
import signal
import sys
import time

from . import version_text

MIN_PYTHON = (3, 12)
EXIT_SELFTEST_FAILED, EXIT_USAGE, EXIT_INTERRUPTED = 1, 2, 130
EXIT_CALC_ERROR = 5                    # the same value as runner.EXIT_CALC_ERROR
EXIT_PUBLISHED = (0, 3, 4)             # `aerotess run` statuses whose outputs are published (converged, 3, 4)
EPILOG = ("exit status: 0 converged / self-test passed; 1 self-test failed; 2 usage error, refused input, missing "
          "dependency or file-system error; 3 not converging (ResultOnError.m written); 4 overflow in the calculation;"
          " 5 calculation or export error (nothing published; the line names the kept run log);"
          " 130 interrupted (Ctrl-C)."
          " If the aerotess command is not found, use: python -m aerotess (Windows: py -m aerotess)")


class Interrupts(object):
    """Deterministic Ctrl-C. The frozen source has bare `except:`
    clauses (47; e.g. Handler/Parameter.py:427-431) that also catch the KeyboardInterrupt of a Ctrl-C, after which the
    calculation went on and the run could end normally (exit 0). While installed, the SIGINT handler counts every
    interrupt; in the raising mode it also raises KeyboardInterrupt, as Python's own handler does, so an interrupt that
    is not swallowed stops the calculation at once. check() raises KeyboardInterrupt if any interrupt was counted,
    whether or not the frozen code swallowed it. In the holding mode (start-up, set-up, cleanup, publication) interrupts
    are only counted, so every step completes. One that follows another within PAUSE seconds is only counted as well: the first one is
    already ending the calculation, and a second KeyboardInterrupt before hold() would skip the cleanup. Not installed when SIGINT is ignored (SIG_IGN), when its handler was not
    set from Python, or outside the main thread (signal.signal is not allowed there); the command then behaves as
    before."""

    PAUSE = 0.5

    def __init__(self):
        self.count = 0
        self.last = None                               # the time of the last interrupt that raised
        self.raising = False
        self.previous = None
        self.installed = False
        self.unraisable_hook = None
        self.suppressed = 0                            # KeyboardInterrupts of callbacks, already counted

    def handler(self, signum, frame):
        self.count += 1
        now = time.monotonic()
        if self.raising and (self.last is None or now - self.last > self.PAUSE):
            self.last = now
            raise KeyboardInterrupt

    def install(self):
        """Install the handler in the holding mode. The counting handler that the package installs at
        import time in the aerotess command (aerotess.EARLY) hands over its count and the handler it replaced.
        While installed, a KeyboardInterrupt raised by the handler inside a callback that Python cannot
        propagate (a weak-reference callback of the import system) is not printed as "Exception ignored ..." by the
        unraisable-exception hook: the handler counted it before raising, so check() acts on it; every other
        unraisable exception goes to the previous hook."""
        from . import EARLY
        try:
            previous = signal.getsignal(signal.SIGINT)
            if previous is None or previous == signal.SIG_IGN:
                return
            signal.signal(signal.SIGINT, self.handler)
        except ValueError:                            # not the main thread
            return
        if EARLY["installed"]:
            from . import _early_handler
            if previous is _early_handler:
                previous = EARLY["previous"]
            self.count += EARLY["count"]
            EARLY.update(count=0, installed=False, previous=None)
        self.previous, self.installed = previous, True
        self.unraisable_hook = sys.unraisablehook
        sys.unraisablehook = self.unraisable

    def unraisable(self, u):
        if self.count and isinstance(u.exc_value, KeyboardInterrupt):
            self.suppressed += 1
            return
        (self.unraisable_hook or sys.__unraisablehook__)(u)

    def arm(self):
        """Switch to the raising mode; raise at once if an interrupt came in the holding mode."""
        self.raising = True
        self.check()

    def check(self):
        if self.count:
            raise KeyboardInterrupt

    def hold(self):
        self.raising = False

    def restore(self, to=None):
        """Put back the previous handler, or `to` (e.g. signal.SIG_DFL). Returns True if an interrupt was counted."""
        self.raising = False
        if self.installed:
            signal.signal(signal.SIGINT, self.previous if to is None else to)
            self.installed = False
            if sys.unraisablehook == self.unraisable:
                sys.unraisablehook = self.unraisable_hook
        return self.count > 0


def python_too_old(version=None):
    """Message for a Python older than MIN_PYTHON, else None."""
    v = tuple(sys.version_info[:2] if version is None else version[:2])
    if v < MIN_PYTHON:
        return ("AeroTESS needs Python %d.%d or newer; this is Python %d.%d. Install a current Python from python.org "
                "and run AeroTESS with it." % (MIN_PYTHON + v))
    return None


def safe_console():
    """Never fail on characters the console cannot encode (Windows code pages, redirected output)."""
    for s in (sys.stdout, sys.stderr):
        if s is not None and hasattr(s, "reconfigure"):
            try:
                s.reconfigure(errors="backslashreplace")
            except (ValueError, OSError):            # pragma: no cover - detached or closed streams
                pass


def quoted_path_problem(value, is_windows=None):
    """Windows cmd.exe turns a trailing backslash before a closing quote ("C:\\My folder\\") into a literal quote
    character in the argument; '"' cannot occur in a Windows path. Message or None."""
    is_windows = (os.name == "nt") if is_windows is None else is_windows
    if is_windows and value and '"' in value:
        return ("the path %r contains a quote character: on Windows, do not end a quoted folder name with a backslash "
                '(write "C:\\My folder" instead of "C:\\My folder\\")' % value)
    return None


def entries(path):
    """The names in an output directory (empty if it does not exist or cannot be listed)."""
    try:
        return set(os.listdir(path))
    except OSError:
        return set()


def interrupted_text(out, before):
    """The line printed when `aerotess run` is interrupted before its outputs were published.
    The run publishes nothing then, so --out is as it was: "no outputs were written". The other wording is for an
    entry that appeared in --out all the same (the run never overwrites, so any new entry would be partial)."""
    new = sorted(entries(out) - before)
    if not new:
        return "interrupted; no outputs were written"
    return ("interrupted; the run is incomplete and its %d output file%s in %s %s partial (remove before running "
            "again): %s" % (len(new), "" if len(new) == 1 else "s", out, "is" if len(new) == 1 else "are",
                            ", ".join(new)))


def interrupted_line(out, before, e=None):
    """The line printed when `aerotess run` is interrupted: whether the outputs were published, and the run's
    temporary folders that could not be removed."""
    if getattr(e, "published", False):
        text = published_text(out)
    else:
        text = interrupted_text(out, before)
    return text + left_text(getattr(e, "left", None))


def published_text(out):
    return "interrupted after the run had finished; its outputs in %s are complete" % out


def left_text(left):
    if not left:
        return ""
    return ("; the temporary folder%s %s could not be removed (a file in it is still in use); it can be deleted later"
            % ("" if len(left) == 1 else "s", " and ".join(left)))


def build_parser():
    import argparse                                # imported here: the start-up before main() stays short

    class _Parser(argparse.ArgumentParser):
        def error(self, message):                  # argparse's own usage errors exit with status 2 as well
            self.print_usage(sys.stderr)
            sys.stderr.write("aerotess: error: %s\n" % message)
            sys.exit(EXIT_USAGE)

    ap = _Parser(prog="aerotess", description="AeroTESS: conceptual sizing of transport aircraft from the command line.",
                 epilog=EPILOG)
    ap.add_argument("--version", action="store_true", help="show the version, the edition and the digest of its source")
    sub = ap.add_subparsers(dest="cmd", parser_class=_Parser)
    r = sub.add_parser("run", help="size one aircraft from an input file", epilog=EPILOG)
    r.add_argument("input", metavar="INPUT.xml", help="CPACS file with a /cpacs/toolspecific/aerotess block")
    r.add_argument("--out", required=True, metavar="DIR", help="output directory: a new or empty folder (the outputs "
                                                               "are published into it when the run has finished)")
    from .editions import DEFAULT, EDITIONS
    r.add_argument("--edition", choices=tuple(EDITIONS), default=DEFAULT,
                   help="corrected: the errors found in the formulas of the older program are repaired; legacy: the "
                        "models of that program with these errors, every number of the versions before 0.3 (default: %s)" % DEFAULT)
    r.add_argument("--config", default=None, metavar="FILE",
                   help="configuration.json (default: <input dir>/../configuration.json if present)")
    g = r.add_mutually_exclusive_group()
    g.add_argument("--cpacs3", dest="cpacs3", action="store_true", default=None,
                   help="write toolOutput_cpacs3.xml (CPACS 3.5.1); error if lxml cannot be imported")
    g.add_argument("--no-cpacs3", dest="cpacs3", action="store_false",
                   help="do not run the CPACS export (all other outputs are written, no toolOutput_cpacs3.xml)")
    r.add_argument("--write-cpacs2-intermediate", action="store_true", help=argparse.SUPPRESS)   # verification only
    r.add_argument("--quiet", action="store_true", help="on success print only warnings")
    t = sub.add_parser("selftest", help="check the installation: run the packaged cases and compare the outputs with "
                                        "the packaged references (about 1-3 minutes; --cases A,DC01 is a quick check)",
                       epilog=EPILOG)
    t.add_argument("--edition", choices=tuple(EDITIONS) + ("all",), default=DEFAULT,
                   help="the edition to check, or all (default: %s)" % DEFAULT)
    t.add_argument("--cases", metavar="ID,...", default=None,
                   help="cases to run: A, DC01 ... DC12 (comma-separated; default: all 13)")
    t.add_argument("--tier", choices=("1", "2", "auto"), default="auto",
                   help="1 = byte identity (reference build: macOS arm64 with numpy 2.5.4), 2 = equal "
                        "within 1e-10, auto (default) = 1 on the reference build with a case that is not "
                        "byte-identical re-evaluated under 2, else 2")
    t.add_argument("--keep", metavar="DIR", default=None,
                   help="keep the run outputs and selftest_summary.json in DIR (a new or empty folder)")
    t.add_argument("--jobs", type=int, default=0, metavar="N", help="parallel runs (default: up to 4)")
    t.add_argument("--quiet", action="store_true", help="print only failures and the summary line")
    t.add_argument("--data", default=None, help=argparse.SUPPRESS)           # another data directory
    from . import view
    view.add_arguments(sub.add_parser("view", help="show the results of one run in the browser", description=view.DESCRIPTION,
                                      epilog=view.EPILOG))
    from . import export
    export.add_arguments(sub.add_parser("export", help="write the aircraft of one run as files for CAD, mesh and aircraft design programs",
                                        description=export.DESCRIPTION, epilog=export.EPILOG))
    return ap


def main(argv=None):
    """The command line; returns the exit status. Called without argv (the console script and `python -m aerotess`) it
    is the process's entry point, and for `aerotess run` the process ends here.

    Ctrl-C: Interrupts is installed first and counts every interrupt (holding mode). `aerotess run`
    passes it to the runner, which raises during the calculation and checks before every output and before the
    publication. Other commands get the previous handler back once the arguments are read (selftest has its own Ctrl-C
    handling). At the end of `aerotess run`, the handler is replaced by the platform's default action and the count is
    read once more: an interrupt up to then gives one line and status 130, a later one ends the process with the
    platform's interrupt code. As entry point the process then ends with os._exit after flushing its output, so that no
    interrupt can land in the interpreter's shutdown (about 35 ms with numpy and lxml loaded),
    where it would end the process without a line or with status 0."""
    interrupts = Interrupts()
    interrupts.install()
    entry = argv is None
    if entry:
        # a stream that is closed from the start (`>&-`) is None: its text goes nowhere
        sys.stdout, sys.stderr = (PipeStream(open(os.devnull, "w", encoding="utf-8") if s is None else s) for s in (sys.stdout, sys.stderr))
    try:
        old = python_too_old()
        if old:
            sys.stderr.write("aerotess: error: %s\n" % old)
            interrupts.restore()
            return EXIT_USAGE
        safe_console()
        a = build_parser().parse_args(argv)
    except BaseException:                          # argparse: --help, usage errors (SystemExit)
        interrupts.restore()
        if entry:
            flush_output()
        raise
    if a.cmd != "run":
        code = other_command(a, interrupts.restore())
        if entry:
            flush_output()
        return code
    return end_run(run_or_interrupted(a, interrupts), a.out, interrupts, entry)


def other_command(a, interrupted):
    """--version, selftest, or no command. interrupted: Ctrl-C came while the arguments were read."""
    if a.version:
        if interrupted:
            sys.stderr.write("aerotess: interrupted\n")
            return EXIT_INTERRUPTED
        print(version_text())
        return 0
    if a.cmd == "selftest":
        from . import selftest
        try:
            if interrupted:
                raise KeyboardInterrupt
            return selftest.main(cases=a.cases, tier=a.tier, keep=a.keep, quiet=a.quiet, jobs=a.jobs,
                                 data_dir=a.data, edition=a.edition)
        except selftest.UsageError as e:
            sys.stderr.write("aerotess selftest: error: %s\n" % e)
            return EXIT_USAGE
        except KeyboardInterrupt as e:             # Ctrl-C: one line, no traceback; selftest.main cleaned up
            sys.stderr.write("aerotess selftest: %s\n" % getattr(e, "text", "interrupted before any case was run"))
            return EXIT_INTERRUPTED
    if a.cmd in ("view", "export"):
        from . import export, view
        try:
            if interrupted:
                raise KeyboardInterrupt
            return (view if a.cmd == "view" else export).run(a)
        except KeyboardInterrupt:
            sys.stderr.write("aerotess: interrupted\n")
            return EXIT_INTERRUPTED
    ap = build_parser()
    ap.print_usage(sys.stderr)
    sys.stderr.write("aerotess: error: a command is required (run, selftest, view or export)\n")
    return EXIT_USAGE


def run_or_interrupted(a, interrupts):
    """`aerotess run`: the exit status; on Ctrl-C one line and 130 (no traceback; the runner cleaned up)."""
    before = entries(a.out)
    try:
        for v in (a.input, a.out, a.config):
            problem = quoted_path_problem(v)
            if problem:
                interrupts.check()
                sys.stderr.write("aerotess: error: %s\n" % problem)
                return EXIT_USAGE
        return run_command(a, interrupts)
    except KeyboardInterrupt as e:
        sys.stderr.write("aerotess: %s\n" % interrupted_line(a.out, before, e))
        return EXIT_INTERRUPTED


def end_run(code, out, interrupts, entry):
    """The end of `aerotess run`: the last count of interrupts, then the platform's default
    action for Ctrl-C (entry point) or the caller's handler; as entry point the process ends here."""
    flush_output()
    if interrupts.restore(signal.SIG_DFL if entry else None) and code != EXIT_INTERRUPTED:
        sys.stderr.write("aerotess: %s\n" % (published_text(out) if code in EXIT_PUBLISHED else
                                               "interrupted; no outputs were written"))
        code = EXIT_INTERRUPTED
    if entry:
        flush_output()
        os._exit(code)
    return code


class PipeStream(object):
    """A console stream whose reader may go away (`aerotess ... | head`). What is written after that goes nowhere: no traceback, and the
    command ends with its own exit status. Every other error of the stream stays an error."""

    def __init__(self, stream):
        self._stream = stream

    def __getattr__(self, name):
        return getattr(self._stream, name)

    def _do(self, action, *args):
        try:
            return action(*args)
        except OSError as e:
            if e.errno != errno.EPIPE and not (os.name == "nt" and e.errno == errno.EINVAL):      # Windows: "Invalid argument"
                raise
            nowhere = os.open(os.devnull, os.O_WRONLY)
            os.dup2(nowhere, self._stream.fileno())                       # also for the text still in the buffer
            os.close(nowhere)

    def write(self, text):
        self._do(self._stream.write, text)
        return len(text)

    def flush(self):
        self._do(self._stream.flush)


def flush_output():
    for s in (sys.stdout, sys.stderr):
        try:
            if s is not None:
                s.flush()
        except (OSError, ValueError):
            pass


def outcome_text(summary):
    """The end of a calculation in the words of a user."""
    outcome = str(summary.get("outcome"))
    runs = summary.get("calcAuto_iteration_lines") or [0]          # lines of the log: the six iterations before the first test are among them
    if outcome == "converged":
        return "converged after %d iterations" % runs[0]
    if outcome == "NotConvergingError":
        return "the design does not converge (stopped after %d iterations; the last values are in %s)" % (
            runs[0], summary.get("result_on_error_file"))
    return "the calculation stopped: " + outcome


def run_command(a, interrupts=None):
    """`aerotess run` after argument checks. Returns the exit status."""
    from . import runner
    told = []

    def tell(text):                                # a warning about the input: shown before the calculation starts
        told.append(text)
        sys.stderr.write("aerotess: warning: %s\n" % text)
        sys.stderr.flush()

    def progress(text):
        sys.stderr.write("aerotess: %s (Ctrl-C stops the run)\n" % text)
        sys.stderr.flush()
    try:
        code, summary = runner.run(a.input, a.out, a.config, cpacs3=a.cpacs3,
                                   write_cpacs2=a.write_cpacs2_intermediate, interrupts=interrupts, tell=tell, edition=a.edition,
                                   progress=None if a.quiet else progress)
    except runner.InputError as e:
        if interrupts is not None:
            interrupts.check()                     # Ctrl-C first: one line
        sys.stderr.write("aerotess: %s%s\n" % (e, left_text(getattr(e, "left", None))))
        return EXIT_USAGE
    except OSError as e:                           # a file-system error during the run (disk full, file locked, ...)
        if interrupts is not None:
            interrupts.check()
        sys.stderr.write("aerotess: file-system error: %s%s\n" % (e, left_text(getattr(e, "left", None))))
        return EXIT_USAGE
    except runner.RunError as e:                   # one line, no traceback, nothing published
        if interrupts is not None:
            interrupts.check()
        sys.stderr.write("aerotess: %s%s\n" % (e.line(), left_text(e.left)))
        return EXIT_CALC_ERROR
    for n in summary.get("notes") or ():
        sys.stderr.write("aerotess: note: %s\n" % n)
    for w in summary.get("warnings") or ():
        if w not in told:
            sys.stderr.write("aerotess: warning: %s\n" % w)
    if not a.quiet or code != 0:
        stream = sys.stdout if code == 0 else sys.stderr
        stream.write("aerotess: %s; outputs in %s (edition %s, %.1f s)\n" % (
            outcome_text(summary), a.out, summary.get("edition"), summary.get("seconds", 0.0)))
        if summary.get("python_warnings"):
            stream.write("aerotess: %d Python warning(s) of the calculation written to aerotess_console.log\n"
                         % summary["python_warnings"])
    c3 = summary.get("cpacs3") or {}
    if code == 0 and not c3.get("written") and a.cpacs3 is None and c3.get("reason") not in (summary.get("warnings") or ()):
        sys.stderr.write("aerotess: note: no CPACS output: %s\n" % c3.get("reason", "not written"))
    elif code == 0 and c3.get("written") and not a.quiet:
        sys.stdout.write("aerotess: CPACS 3.5.1 output %s (%s)\n" % (c3.get("file"), c3.get("validation", "")))
    stale = summary.get("staging_leftovers") or {}
    for p in stale.get("removed", ()):
        sys.stderr.write("aerotess: note: removed the staging folder %s of an earlier run that was stopped\n" % p)
    for p in stale.get("kept_in_use", ()):
        sys.stderr.write("aerotess: note: the staging folder %s belongs to a running process and was left in place\n"
                         % p)
    if summary.get("workdir_removed") is False:
        sys.stderr.write("aerotess: note: the temporary working directory %s could not be removed (a file in it is "
                         "still in use); it can be deleted later\n" % summary.get("cwd"))
    return code
