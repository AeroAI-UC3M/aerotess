"""AeroTESS: conceptual sizing of transport aircraft from the command line.

The calculation code is in two packages, one for each edition (editions.py). `aerotess.core` (edition "legacy") is an older program
of the German Aerospace Center (DLR), Apache-2.0, that runs under Python 3 with the same models (see NOTICE and
core/MODIFICATIONS.md). `aerotess.corrected` (edition "corrected", the default) is the same program with corrections
(corrected/MODIFICATIONS.md).
The other modules read the input, run the original driver sequence and write the outputs; they contain no calculation code.

From Python: aerotess.run, aerotess.read_input, aerotess.run_many, aerotess.Results and aerotess.Design (api.py; loaded when they
are used first).
"""

__version__ = "0.4.0"
EDITION = "corrected"                                 # the edition of `aerotess run` and `aerotess selftest` without --edition
# Digests of src/aerotess/core recorded when the source was frozen.
# Rule: SHA-256 of the lines "<sha256 of the file>  <path relative to src/>\n" sorted by path, 621 .py files.
# Edition legacy = the generated edition F1DOE (the core of the versions 0.1) with the new names and nothing else.
SOURCE_DIGEST = "dc571ed411f4a2162d35641bdac99ac68bbdf25bfc87c807756e8d487049d402"
SOURCE_DIGEST_WITHOUT_NOTICES = "4212d36a18fa4f9657f9859b40f9cfc6245440d8b1f1ec39fa28c8e9c1f93218"
GENERATOR_MANIFEST_DIGEST = "e1901f136fef90be8c1fe3d583cd938eafc20773d0c0c49290beafda27b8903b"


# When this process is the `aerotess` command (console script or
# `python -m aerotess`), a counting SIGINT handler is installed as soon as the package is imported, so a Ctrl-C during
# the rest of the start-up is counted instead of raising a KeyboardInterrupt traceback; cli.Interrupts.install() takes
# over the count and the previous handler. Importing the package in any other process (tests, library use) changes
# nothing. The interpreter's own start-up (site, runpy) still comes before it.
EARLY = {"count": 0, "previous": None, "installed": False}


def _early_handler(signum, frame):
    EARLY["count"] += 1


def is_command_process(orig_argv=None, argv0=None):
    """True when this process runs the aerotess command: `python ... -m aerotess ...` or the console script."""
    import os
    import sys
    orig = list(sys.orig_argv if orig_argv is None else orig_argv)
    a0 = (sys.argv[0] if sys.argv else "") if argv0 is None else argv0
    for i, x in enumerate(orig[:-1]):
        if x == "-m" and orig[i + 1] == "aerotess":
            return True
        if x == "-c":
            return False
    base = os.path.basename(a0 or "").lower()
    return base in ("aerotess", "aerotess.exe", "aerotess-script.py")


def _install_early():
    import signal
    try:
        previous = signal.getsignal(signal.SIGINT)
        if previous is None or previous == signal.SIG_IGN:
            return
        signal.signal(signal.SIGINT, _early_handler)
    except (ValueError, OSError):                     # not the main thread
        return
    EARLY.update(previous=previous, installed=True)


if is_command_process():
    _install_early()


INTERFACE = ("run", "read_input", "run_many", "Results", "Design")


def __getattr__(name):
    if name in INTERFACE:
        from . import api
        return getattr(api, name)
    raise AttributeError("module 'aerotess' has no attribute %r" % name)


def __dir__():
    return sorted(set(globals()) | set(INTERFACE))


def version_text():
    from .editions import DEFAULT, EDITIONS
    return "AeroTESS %s\n%s" % (__version__, "\n".join("edition %s%s\nsource digest %s" % (
        e.name, " (default)" if e.name == DEFAULT else "", e.digest) for e in EDITIONS.values()))
