"""Parsing, serialisation and validation helpers of the CPACS 3.5.1 output (AT-0015). Needs lxml."""
import hashlib
import os

from lxml import etree

from . import transform

XSD_ENV = "AEROTESS_CPACS_XSD"
DECLARATION = b'<?xml version="1.0" encoding="utf-8"?>\n'
_SCHEMA = {}


class UnsafeXML(Exception):
    pass


def parse_safe(path):
    with open(path, "rb") as f:
        data = f.read()
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise UnsafeXML("refused: DOCTYPE/ENTITY declaration in %s" % path)
    parser = etree.XMLParser(remove_blank_text=True, resolve_entities=False, no_network=True, load_dtd=False)
    return etree.fromstring(data, parser).getroottree()


def serialize(tree):
    """Same layout as the CPACS 2 intermediate (TiXI/libxml2 save): declaration, 2-space indentation, LF."""
    return DECLARATION + etree.tostring(tree.getroot(), encoding="utf-8", xml_declaration=False, pretty_print=True)


def find_xsd():
    """Path of the CPACS 3.5.1 schema: AEROTESS_CPACS_XSD, else <repository root>/cpacs_schema.xsd, else None."""
    p = os.environ.get(XSD_ENV)
    if p:
        return p if os.path.isfile(p) else None
    here = os.path.dirname(os.path.abspath(__file__))
    cand = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(here))), "cpacs_schema.xsd")
    return cand if os.path.isfile(cand) else None


def schema(path):
    if path not in _SCHEMA:
        with open(path, "rb") as f:
            data = f.read()
        doc = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
        _SCHEMA[path] = (etree.XMLSchema(doc), hashlib.sha256(data).hexdigest())
    return _SCHEMA[path]


def idref_problems(root):
    ids = {}
    problems = []
    for el in root.iter():
        u = el.get("uID") if isinstance(el.tag, str) else None
        if u is None:
            continue
        if not transform.NCNAME.match(u):
            problems.append({"kind": "uID not an NCName", "path": root.getroottree().getpath(el), "value": u})
        if u in ids:
            problems.append({"kind": "duplicate uID", "path": root.getroottree().getpath(el), "value": u})
        ids[u] = el
    for el in transform.idref_elements(root):
        v = (el.text or "").strip()
        if v not in ids:
            problems.append({"kind": "unresolved reference", "path": root.getroottree().getpath(el), "value": v})
    return problems


def check(path, xsd_path=None):
    """Validation result of a written CPACS 3.5.1 file (JSON-able)."""
    tree = parse_safe(path)
    with open(path, "rb") as f:
        res = {"file_sha256": hashlib.sha256(f.read()).hexdigest()}
    probs = idref_problems(tree.getroot())
    res["idref_integrity"] = {"ok": not probs, "problems": probs[:50], "count": len(probs)}
    xsd_path = xsd_path or find_xsd()
    if xsd_path is None:
        res["xsd"] = {"checked": False, "reason": "CPACS 3.5.1 schema not found (set %s)" % XSD_ENV}
        res["verdict"] = "IDREF integrity %s; XSD not checked (schema not available)" % ("ok" if not probs else "FAILED")
        return res
    xsd, sha = schema(xsd_path)
    ok = xsd.validate(tree)
    errs = [{"line": e.line, "message": e.message} for e in xsd.error_log]
    res["xsd"] = {"checked": True, "schema_sha256": sha, "valid": ok, "errors": errs[:100], "error_count": len(errs)}
    res["verdict"] = ("valid (XSD %s, IDREF integrity %s)" % ("valid" if ok else "INVALID", "ok" if not probs else "FAILED"))
    if not ok or probs:
        res["verdict"] = "INVALID: XSD %s, IDREF integrity %s" % ("valid" if ok else "invalid (%d errors)" % len(errs),
                                                                "ok" if not probs else "failed (%d)" % len(probs))
    return res
