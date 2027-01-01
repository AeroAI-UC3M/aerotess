"""The names of inputs and results: which <parameter> of an input file belongs to a name, and what to say about a wrong one."""
import difflib
import functools

from . import input_names, xmlinput


class UnknownName(KeyError):
    """A name that no input or no result has. The text says what is wrong."""

    def __str__(self):                                     # KeyError shows the repr of its text
        return str(self.args[0]) if self.args else ""


@functools.lru_cache(None)
def table():
    """{(component as the input file has it, parameter): name in aerotess.m}."""
    out, head = {}, None
    for line in input_names.TABLE.splitlines():
        if not line.strip():
            continue
        if not line.startswith(" "):
            head, line = line.split(":", 1)
        component, _, result = head.partition("=")
        for word in line.split():
            name, _, other = word.partition("=")
            out[component, name] = "%s.%s" % (result or component, other or name)
    return out


@functools.lru_cache(None)
def by_name():
    """{name in small letters: {(component, parameter), ...}}, for both ways to write a name."""
    out = {}
    for (component, name), result in table().items():
        for text in ("%s.%s" % (component, name), result):
            out.setdefault(text.lower(), set()).add((component, name))
    return out


def similar(name, known):
    """The end of a sentence: the names that look like this one."""
    lower = {k.lower(): k for k in known}
    near = [lower[n] for n in difflib.get_close_matches(str(name).lower(), lower, 3, 0.75)]
    return ". Did you mean %s?" % " or ".join(near) if near else "."


def find_input(name):
    """(component, parameter) of an input; the name can be that of the input file or that of aerotess.m, capital letters do not matter."""
    if not isinstance(name, str) or "." not in name.strip("."):
        raise UnknownName("%r is not the name of an input: write component.input, for example wing.aspectRatio" % (name,))
    hits = by_name().get(name.strip().lower())
    if not hits:
        raise UnknownName("%s: there is no input with this name%s" % (name, similar(name, ["%s.%s" % k for k in table()] + list(table().values()))))
    if len(hits) > 1:
        raise UnknownName("%s: this name of aerotess.m belongs to more than one input; write %s" % (name, " or ".join(sorted("%s.%s" % h for h in hits))))
    return next(iter(hits))


@functools.lru_cache(None)
def places():
    """{component as the program has it: component as the input file has it}: "" is the aircraft itself."""
    return {{"aircraft": "", "LandingGear": "landingGear"}.get(c, c): c for c, _ in table()}


def reached(component, name):
    """(component, parameter) of the table that the program reaches with these two texts of an input file, or None. The rule is that of
    xmlinput.get_parameter: a step that does not exist is left out."""
    at = ""
    for step in xmlinput.NAME_MAPPING.get(component, component.lower().strip(".").split(".")):
        at = next((c for c in ("%s.%s" % (at, s) if at else s for s in (step, step.capitalize())) if step and c in places()), at)
    return next(((places()[at], n) for n in (name, name.capitalize()) if (places()[at], n) in table()), None)


@functools.lru_cache(None)
def components():
    """{component as the input file or aerotess.m has it, in small letters: how to write it in the input file}, without the ambiguous ones."""
    out = {}
    for (component, name), result in table().items():
        for text in (component, result.rpartition(".")[0]):
            out.setdefault(text.lower(), set()).add(component)
    return {k: next(iter(v)) for k, v in out.items() if len(v) == 1}


def spelling(component):
    """How the input file must write this component, or None if there is nothing to say: 'landingGear' is written LandingGear."""
    right = components().get(str(component).strip().lower())
    return right if right and right != str(component).strip() else None
