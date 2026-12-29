"""Value oracle of the CPACS 3.5.1 output (AT-0015, DEC-0030/0040).

Every element of toolOutput_cpacs3.xml that comes from the CPACS 2 intermediate (copied, moved or converted) must carry
the same text and the same attributes as its source element there. The source of an element is its own indexed path,
unless cpacs3_repairs.json lists another one in "origin_map" (moved, converted, or shifted by a reorder); a source
"<path>#<i>" is item i of a ';'-separated vector (rule W1; recorded once per coG in "vector_splits"). Elements created by a rule (listed in "added") have no
source and are skipped; a uID that differs from its source must be a listed U1/E1 repair. The same check can be run
against any other CPACS 2 file with the same structure (e.g. the archived or re-executed Python 2 toolOutput.xml).
"""
from . import validate


def _value_at(tree, src):
    path, _, item = src.partition("#")
    nodes = tree.xpath(path)
    if len(nodes) != 1:
        return None, None
    el = nodes[0]
    text = (el.text or "").strip()
    if item:
        items = [v.strip() for v in text.split(";")]
        if items and items[-1] == "":
            items = items[:-1]
        i = int(item) - 1
        text = items[i] if 0 <= i < len(items) else None
    return el, text


def check(out_path, cpacs2_path, record, ignore_attrs=()):
    """Compare out_path with cpacs2_path. record = the dict of cpacs3_repairs.json. Returns a JSON-able result."""
    out = validate.parse_safe(out_path)
    src = validate.parse_safe(cpacs2_path)
    origin_map = dict(record.get("origin_map", []))
    added = set(record.get("added", []))
    uid_paths = set()
    for r in record.get("repairs", []):
        if r["action"] in ("uid-generate", "uid-retarget", "uid-remove-empty"):
            uid_paths.add(r["cpacs2_path"])
    for cog_out, cog_src in record.get("vector_splits", []):      # rule W1, derived (see transform.rule_weight_balance)
        for i, pt in enumerate(out.xpath(cog_out + "/point"), 1):
            pp = out.getpath(pt)
            if i == 1:
                origin_map[pp] = cog_src + "/point"
            else:
                added.add(pp)
            for comp in pt:
                origin_map[out.getpath(comp)] = "%s/point/%s#%d" % (cog_src, comp.tag, i)
    checked, mismatches, skipped = 0, [], 0
    for el in out.getroot().iter():
        p = out.getpath(el)
        if p in added:
            skipped += 1
            continue
        s = origin_map.get(p, p)
        sel, text = _value_at(src, s)
        if sel is None:
            mismatches.append({"path": p, "source": s, "problem": "no source element"})
            continue
        checked += 1
        if len(el) == 0 and (el.text or "").strip() != text:
            mismatches.append({"path": p, "source": s, "output": (el.text or "").strip(), "intermediate": text})
        if "#" in s:
            continue
        a_out = {k: v for k, v in el.attrib.items() if k not in ignore_attrs}
        a_src = {k: v for k, v in sel.attrib.items() if k not in ignore_attrs}
        if a_out.get("uID") != a_src.get("uID") and (p in uid_paths or s in uid_paths):
            a_out.pop("uID", None)          # a listed uID repair (U1/E1)
            a_src.pop("uID", None)
        if a_out != a_src:
            mismatches.append({"path": p, "source": s, "output_attributes": a_out, "intermediate_attributes": a_src})
    return {"elements_checked": checked, "elements_added_skipped": skipped, "mismatches": mismatches[:50],
            "mismatch_count": len(mismatches), "ok": not mismatches}
