"""The formats of `aerotess export`, one module each. A module has

    ORDER   its place in lists
    TITLE   name of the format for people
    ABOUT   {file name: what is in it, one line}
    files(aircraft, size)   {file name: text}, ASCII; aircraft: shapes.Aircraft; size: longest element in metres

and every text has files.MARK in its first lines, in a comment if the format has one (shapes.Aircraft.about)."""
import functools
import importlib
import pkgutil


@functools.lru_cache(None)
def modules():
    """{name: module}, in the order of ORDER."""
    found = {m.name: importlib.import_module("%s.%s" % (__name__, m.name)) for m in pkgutil.iter_modules(__path__)}
    return dict(sorted(found.items(), key=lambda item: item[1].ORDER))
