"""The editions of the calculation that this version holds (0.3): one package of calculation code each.

corrected  the default: the program with corrections of errors in formulas and in the software; they are listed in corrected/MODIFICATIONS.md
legacy     the models of the original program, unchanged: every number of the versions before 0.3

An edition is chosen with `aerotess run --edition`. Nothing else chooses it or a part of it: no variable of the environment, no
configuration file and no line of the input.
"""
import importlib
import os

from . import EDITION, SOURCE_DIGEST

DEFAULT = EDITION


class Edition(object):
    def __init__(self, name, package, digest, digest_without_notices, generator_digest, files):
        self.name, self.package, self.digest = name, package, digest
        self.digest_without_notices, self.generator_digest, self.files = digest_without_notices, generator_digest, files
        self.folder = package.replace(".", "/")

    def module(self, name=""):
        """Import a module of the calculation code: module("Handler.Exceptions"); module() is the package itself."""
        return importlib.import_module(self.package + ("." + name if name else ""))

    def refused(self):
        """The exceptions with which this edition refuses an input before the calculation."""
        return (self.module("_physics").InputError,) if self.name == "corrected" else ()

    def path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), self.package.split(".")[-1])

    def text(self):
        return "edition %s, source digest %s" % (self.name, self.digest)


EDITIONS = {
    "legacy": Edition("legacy", "aerotess.core", SOURCE_DIGEST, "4212d36a18fa4f9657f9859b40f9cfc6245440d8b1f1ec39fa28c8e9c1f93218",
                      "e1901f136fef90be8c1fe3d583cd938eafc20773d0c0c49290beafda27b8903b", 621),
    "corrected": Edition("corrected", "aerotess.corrected", "dbc71ae22dcb352452ac708f255498d506b04147bc87112b96519b978308fabf",
                         "368f779cf946b464233d2a3610a66b31d2f29a549bbdab6aa762c6078277b690",
                         "a9cee6fd9d21c8948f7866bb7979f3f0f3e2f0643ecb53fe6b31d976fe0e6c9f", 623),
}


def get(name=None):
    """The edition with this name (None: the default one)."""
    return EDITIONS[name or DEFAULT]
