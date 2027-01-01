"""Writes the files of an export: all or none, never over a file of the user, and never over one of ours that the user has changed.

Every file holds two checksums in its first lines: one of the shape, the same in all files of an aircraft, and one of the file itself, computed with zeros in its place."""
import hashlib
import itertools
import os
import re
import threading

from .. import runner
from ..view import clean

MARK = "shape for early design made by AeroTESS"               # in the first lines of every file; a file with it may be replaced
HEAD = 2000                                                    # bytes
SEAL = re.compile(rb"checksum of the shape ([0-9a-f]{16}), of this file ([0-9a-f]{16})")
NOBODY = "0" * 16
WINDOWS = os.name == "nt"
ONE = threading.Lock()                                         # one export of this process at a time looks at the files and replaces them
COUNT = itertools.count()                                      # with the process and the thread: a name of its own for every temporary file


class ExportError(ValueError):
    """Nothing was written; the text tells the user why and what to do."""


def seal(shape):
    """The text for the head of a file; write() puts the checksum of the file into it."""
    return "checksum of the shape %s, of this file %s" % (shape, NOBODY)


def checksum(data):
    return hashlib.sha256(data).hexdigest()[:16]


def close(text):
    """The bytes of a file: the zeros of the seal become the checksum."""
    data = text.encode("ascii")
    found = SEAL.search(data, 0, HEAD)
    return data[:found.start(2)] + checksum(data).encode("ascii") + data[found.end(2):]


def look(path):
    """(is it ours, unchanged, checksum of the shape) of a file."""
    try:
        with runner._retry(lambda: open(path, "rb")) if WINDOWS else open(path, "rb") as f:       # there a file that is being replaced cannot be opened for a moment
            head = f.read(HEAD)
            if MARK.encode("ascii") not in head:
                return False, False, None
            data = head + f.read()
    except OSError:
        return False, False, None
    found = SEAL.search(data, 0, HEAD)
    if not found:
        return True, False, None
    return True, checksum(data[:found.start(2)] + NOBODY.encode("ascii") + data[found.end(2):]) == found[2].decode(), found[1].decode()


def is_our_folder(path):
    """A folder that holds only files of an export, as they were written."""
    return os.path.isdir(path) and not os.path.islink(path) and all(look(os.path.join(path, n))[1] for n in os.listdir(path))


def write(folder, texts, known=()):
    """Write {name: text} into the folder; the paths. The files get their names at the end, when all of them are written.
    known: the names of all files that an export can write. Those that stay must belong to the same aircraft."""
    with ONE:
        return _write(folder, texts, known)


def _write(folder, texts, known):
    paths = {name: os.path.join(folder, name) for name in texts}
    for path in paths.values():
        if not os.path.lexists(path):
            continue
        ours, unchanged, _ = look(path) if os.path.isfile(path) else (False, False, None)
        if not ours:
            raise ExportError("%s exists and was not written by aerotess export; it was not changed, and nothing was written. Give another folder with --out" % clean(path, 300))
        if not unchanged:
            raise ExportError("%s was changed after aerotess export wrote it; it stays as it is, and nothing was written. Give the file another name, or another folder with --out" %
                              clean(path, 300))
    new_files = {name: close(text) for name, text in texts.items()}
    shape = SEAL.search(next(iter(new_files.values())), 0, HEAD)[1].decode()
    for name in known:
        ours, _, other = look(os.path.join(folder, name)) if name not in texts else (False, False, None)
        if ours and other != shape:
            raise ExportError("%s belongs to another aircraft; the folder would hold two. Nothing was written. Export all formats again, or give another folder with --out" %
                              clean(os.path.join(folder, name), 300))
    new, written = {}, []
    try:
        os.makedirs(folder, exist_ok=True)
        for name, path in paths.items():
            new[path] = "%s.%d-%d-%d.new" % (path, os.getpid(), threading.get_ident(), next(COUNT))
            with open(new[path], "wb") as f:
                f.write(new_files[name])
        for path in list(new):
            runner._retry(lambda: os.replace(new[path], path))   # Windows: a file that somebody reads cannot be replaced
            del new[path]
            written.append(os.path.basename(path))
    except OSError as error:
        hint = ". %s %s written already. Close the program that uses the file and export again" % (", ".join(written), "are" if len(written) > 1 else "is") if written else ""
        raise ExportError("cannot write %s: %s%s" % (clean(error.filename2 or error.filename or folder, 300), error.strerror, hint)) from None
    finally:
        for path in new.values():
            if os.path.exists(path):
                runner._retry(lambda: os.remove(path))
    return list(paths.values())
