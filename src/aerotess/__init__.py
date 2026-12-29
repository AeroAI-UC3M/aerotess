"""AeroTess: a Python 3 command-line tool around the legacy-faithful VAMPzero 0.8.1b0 core (edition F1DOE).

The calculation code is VAMPzero by DLR (package `VAMPzero`, Apache-2.0; see NOTICE and
src/VAMPzero/MODIFICATIONS.md). This package only reads the toolspecific input, runs the original driver sequence
and writes the outputs; it contains no calculation code.
"""

__version__ = "0.1.2"
EDITION = "F1DOE"
# Digests of src/VAMPzero recorded when the source was frozen (AT-0015; analysis/AT-0015/frozen_source_F1DOE.tsv).
# Rule: SHA-256 of the lines "<sha256 of the file>  <path relative to src/>\n" sorted by path, 621 .py files.
# Edition F1DOE = F1DO (solver, AT-0013/0014) + the export-layer rules (DEC-0040).
SOURCE_DIGEST = "ab29947299a0f24196bb9f0ac3ad2603e83e95a86118b9b83d5ffd843b842e2a"
SOURCE_DIGEST_WITHOUT_NOTICES = "f561389475100b50f7692d115edfc027d5089dd735b525bcedec90861f939011"
GENERATOR_MANIFEST_DIGEST = "3ccab7b84bc31e50ebdf11894689589e409c8b03bb21d9f3eb12b7286394540e"
VAMPZERO_VERSION = "0.8.1b0"


# AT-0029 (B6, AT-0025 startup_window.md option 2): when this process is the `aerotess` command (console script or
# `python -m aerotess`), a counting SIGINT handler is installed as soon as the package is imported, so a Ctrl-C during
# the rest of the start-up is counted instead of raising a KeyboardInterrupt traceback; cli.Interrupts.install() takes
# over the count and the previous handler. Importing the package in any other process (tests, library use) changes
# nothing. The interpreter's own start-up (site, runpy) still comes before it (DEC-0080 (5)).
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


def version_text():
    return ("aerotess %s\nedition %s (VAMPzero %s, legacy-faithful Python 3 core)\nfrozen source digest %s"
            % (__version__, EDITION, VAMPZERO_VERSION, SOURCE_DIGEST))
