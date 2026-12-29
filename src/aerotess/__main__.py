import sys

# AT-0017: a clear message on an old Python, before any module that may use newer syntax or APIs is imported.
if sys.version_info < (3, 12):
    sys.stderr.write("aerotess: error: AeroTESS needs Python 3.12 or newer; this is Python %d.%d. Install a current "
                     "Python from python.org and run AeroTESS with it.\n" % tuple(sys.version_info[:2]))
    sys.exit(2)

from .cli import main  # noqa: E402

sys.exit(main())
