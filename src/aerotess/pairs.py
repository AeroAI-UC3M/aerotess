"""The place of a design: the folder NAME with its results and, next to it, the input NAME.input.xml. One call at a time works on it, and old results go only when the
new ones are complete.

While a design runs, hidden files stand next to it: .NAME.aerotess-lock, open and locked, with the SHA-256 of the input that was written, and, if there were results
of an earlier input, .NAME.aerotess-old and .NAME.aerotess-old.input.xml. The system frees the lock when a process ends, however it ends; the next call finds what a
killed process has left, and puts the old results back or takes them away.
"""
import errno
import hashlib
import json
import os
import time

from . import runner

INPUT_END, SUMMARY_FILE = ".input.xml", "run_summary.json"
WINDOWS = os.name == "nt"                              # there an open file can be neither removed nor replaced
TAKEN = (errno.EACCES, errno.EAGAIN, errno.EDEADLK, getattr(errno, "EDEADLOCK", errno.EDEADLK))


class Taken(Exception):
    """Another call works on this design now. The text is for the user."""


def read(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError:
        return None


def sha(data):
    return hashlib.sha256(data).hexdigest()


def summary(folder):
    """run_summary.json of a folder, {} without a readable one."""
    try:
        found = json.loads(read(os.path.join(folder, SUMMARY_FILE)) or b"{}")
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}


def own_files(folder):
    """The names in a folder of results that AeroTESS did not write, or that the user has changed."""
    from . import view
    from .export import files as exported
    config = summary(folder).get("config")
    error_file = config.get("resultOnErrorFile") if isinstance(config, dict) else None
    out = []
    for n in sorted(os.listdir(folder)):
        p = os.path.join(folder, n)
        if runner.is_link(p) or not (n in runner.OUTPUT_FILES + (error_file,) and os.path.isfile(p) or view.is_our_page(p) or exported.is_our_folder(p)):
            out.append(n)
    return out


def lock(fd):
    """Lock an open file without waiting; False if somebody else has it. A file system without locks gives no protection, but the design runs."""
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 1 << 20, os.SEEK_SET)                           # a byte behind the text, so that the text can be read
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as e:
        return e.errno not in TAKEN
    return True


def move(path, to):
    """Rename; on Windows a virus scanner can hold a new file for a moment."""
    runner._retry(lambda: os.replace(path, to))


class Place(object):
    """with Place(folder) as place: this call alone works on the design."""

    def __init__(self, folder):
        parent, name = os.path.split(folder)
        hidden = os.path.join(parent, ".%s.aerotess-" % name)
        self.folder, self.pair, self.parent = folder, folder + INPUT_END, parent
        self.old, self.old_pair, self.new, self.file = hidden + "old", hidden + "old" + INPUT_END, hidden + "new" + INPUT_END, hidden + "lock"
        self.fd, self.made = None, []

    def __enter__(self):
        try:
            missing = self.parent
            while not os.path.isdir(missing):
                self.made.append(missing)
                missing = os.path.dirname(missing)
            os.makedirs(self.parent, exist_ok=True)
            while self.fd is None:
                fd = self.open()
                if not lock(fd):
                    os.close(fd)
                    raise Taken("another call of AeroTESS works on %s at this moment; wait for it, or take another folder" % self.folder)
                try:                                                     # its last owner may have removed it in the meantime; not on Windows, where it is open now
                    same = WINDOWS or os.path.samestat(os.fstat(fd), os.stat(self.file))
                except OSError:
                    same = False
                if same:
                    self.fd = fd
                else:
                    os.close(fd)
        except OSError:                                                  # a folder that is only for reading: finished results can still be read
            return self
        try:
            runner.remove_stale_staging(self.folder)                     # of processes that do not run any more
            os.lseek(self.fd, 0, os.SEEK_SET)
            self.settle(os.read(self.fd, 64).decode("ascii", "replace"))
        except BaseException:
            self.__exit__()
            raise
        return self

    def open(self):
        for tries in range(50, -1, -1):
            try:
                return os.open(self.file, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o666)
            except PermissionError:                                      # Windows: its last owner is just removing it
                if not WINDOWS or not tries:
                    raise
                time.sleep(.02)

    def __exit__(self, *_):
        if self.fd is not None:
            fd, self.fd = self.fd, None
            if WINDOWS:                                                  # closed first; if another call has opened it, that call will remove it
                os.close(fd)
                for _ in range(10):
                    try:
                        os.remove(self.file)
                        break
                    except PermissionError:
                        time.sleep(.02)
                    except OSError:
                        break
            else:
                self.remove(self.file)
                os.close(fd)
        if not os.path.lexists(self.folder):
            for folder in self.made:                                     # nothing was written: no new empty folders
                try:
                    os.rmdir(folder)
                except OSError:
                    break

    @staticmethod
    def remove(path):
        try:
            runner._retry(lambda: os.remove(path))
        except OSError:
            pass

    def empty(self):
        """No folder, or one without anything in it."""
        return not os.path.lexists(self.folder) or os.path.isdir(self.folder) and not os.listdir(self.folder)

    def note(self, text):                                                # always 64 characters, the length of a SHA-256
        os.lseek(self.fd, 0, os.SEEK_SET)
        os.write(self.fd, text.encode("ascii"))

    def is_pair(self):
        """The folder holds the results of the input next to it."""
        data = read(self.pair)
        return data is not None and os.path.isdir(self.folder) and summary(self.folder).get("input_sha256") == sha(data)

    def settle(self, written):
        """After a run, and after a process that was killed: the new pair if it is complete, else the old one. `written`: the SHA-256 of the input that was written."""
        self.remove(self.new)
        if self.is_pair():
            if os.path.isdir(self.old):
                runner.remove_workdir(self.old)
            self.remove(self.old_pair)
            return
        data = read(self.pair)
        if data is not None and self.empty() and (os.path.exists(self.old_pair) or sha(data) == written):   # an input without results
            runner._retry(lambda: os.remove(self.pair))
        if os.path.isdir(self.old) and self.empty():
            if os.path.isdir(self.folder):
                runner._retry(lambda: os.rmdir(self.folder))
            move(self.old, self.folder)
        if os.path.exists(self.old_pair) and not os.path.lexists(self.pair):
            move(self.old_pair, self.pair)

    def problem(self, replace):
        """Why nothing can be calculated here, as a text for the user, else None."""
        there = not self.empty()
        if not there and not os.path.lexists(self.pair):
            return None
        if not replace:
            if there:
                return ("%s is not empty, and it does not hold results of this input, version and edition; aerotess.run replaces nothing. Give another folder" % self.folder)
            return "%s is there already; give another folder" % self.pair
        if runner.is_link(self.folder) or not self.is_pair():
            return "%s is not empty, and it does not hold results that this interface wrote; take another folder" % self.folder if there else \
                "%s is there already, and it does not belong to results of this interface; take another folder" % self.pair
        other = own_files(self.folder)
        if other:
            return "%s holds the results of another input, version or edition, and also files that AeroTESS did not write or that were changed (%s); move them or take " \
                   "another folder" % (self.folder, ", ".join(other[:3]))
        return None

    def begin(self, data):
        """The old pair goes aside, the new input takes its place."""
        if not self.empty():
            move(self.folder, self.old)
            move(self.pair, self.old_pair)
        if self.fd is not None:
            self.note(sha(data))
        with open(self.new, "wb") as f:                                  # the name comes at the end: a file with this name is never cut
            f.write(data)
        move(self.new, self.pair)
