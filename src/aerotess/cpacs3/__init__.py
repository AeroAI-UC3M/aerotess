"""CPACS 2 -> CPACS 3.5.1 output (AT-0015, DEC-0040; AT-0016, DEC-0043). Needs lxml (the `cpacs` extra).

write(cpacs2_path, out_path, repairs_path, summary) transforms the CPACS 2 intermediate written by VAMPzero's own export
layer into CPACS 3.5.1 (transform.py, rules H1...R1, mapping.csv), validates the result and writes
toolOutput_cpacs3.xml and cpacs3_repairs.json. Validation (validate.py):
  - XML Schema 1.0 validation with lxml against cpacs_schema.xsd (CPACS 3.5.1), when the schema file is available:
    AEROTESS_CPACS_XSD, or <repository root>/cpacs_schema.xsd for a source checkout; the schema is not distributed;
  - IDREF integrity (XML Schema 1.0 cvc-id.1, not checked by libxml2): every reference resolves to a uID;
  - uID integrity: every uID is an NCName and unique.
Owner-decided conventions (AT-0016): C1, mMRM = mTOM (transform.rule_mass_breakdown), flagged in the file
(mMRM/description), in cpacs3_repairs.json ("conventions") and in run_summary.json (cpacs3.conventions).
"""
import json
import os

from . import oracle, transform, validate

PRODUCER_FIELDS = ("aerotess", "edition", "source_digest")


def trace(tree, origin, splits=()):
    """origin_map: [(output path, source path)] where they differ; added: output paths of elements without a source;
    vector_splits: [(output coG path, source coG path)] of rule W1, whose points are not listed one by one (point i
    and its x/y/z come from item i of the source vectors; oracle.py derives them)."""
    origin_map, added = [], []
    split_paths = [(tree.getpath(cog), src) for cog, src in splits]
    inside = {tree.getpath(el) for cog, _ in splits for el in cog.iterdescendants()}
    for el in tree.getroot().iter():
        p = tree.getpath(el)
        if p in inside:
            continue
        s = origin.get(el)
        if s is None:
            added.append(p)
        elif s != p:
            origin_map.append((p, s))
    return origin_map, added, split_paths


def convert(cpacs2_path, meta):
    """(tree, repairs, origin, W1 splits) for the intermediate at cpacs2_path."""
    tree = validate.parse_safe(cpacs2_path)
    c = transform.Context(tree, meta)
    transform.rule_header(c)
    transform.rule_toolspecific(c)
    transform.rule_structure(c)
    transform.rule_spoilers(c)
    transform.rule_device_parts(c)
    transform.rule_borders(c)
    transform.rule_paths(c)
    transform.rule_tracks(c)
    transform.rule_landing_gear(c)
    transform.rule_analyses(c)
    transform.rule_global(c)
    transform.rule_weight_balance(c)
    transform.rule_engines(c)
    transform.rule_pylons(c)
    transform.rule_uids(c, OPTIONAL_UID_TAGS)
    transform.rule_references(c)
    return tree, c.repairs, c.origin, c.splits


# U1: element names whose uID is optional in every 3.5.1 declaration that the transformation can produce (an empty
# uID is removed instead of generated): point (pointType, @uID optional; e.g. model/reference/point) [VS];
# location (AT-0016, mass breakdown: genericMassType/location is pointAbsRelType and elementMassType/location is
# pointType, @uID optional in both; no other 3.5.1 element is named location) [VS]
OPTIONAL_UID_TAGS = ("point", "location")


def write(cpacs2_path, out_path, repairs_path, summary, check=None):
    """check: called just before each of the two files is opened (AT-0025, DEC-0080 (2): the run's interrupt check;
    no result file is written after an interrupt has been recorded)."""
    from aerotess import __version__, EDITION, SOURCE_DIGEST, VAMPZERO_VERSION
    meta = {"vampzero": VAMPZERO_VERSION,
            "producer": "AeroTess %s, edition %s, frozen source digest %s" % (__version__, EDITION, SOURCE_DIGEST)}
    tree, repairs, origin, splits = convert(cpacs2_path, meta)
    origin_map, added, vector_splits = trace(tree, origin, splits)
    data = validate.serialize(tree)
    if check is not None:
        check()
    with open(out_path, "wb") as f:
        f.write(data)
    result = validate.check(out_path)
    counts = {}
    for r in repairs:
        k = "%s %s" % (r["rule"], r["action"])
        counts[k] = counts.get(k, 0) + 1
    doc = {"label": "AeroTess CPACS 3.5.1 transformation record (AT-0015, AT-0016)", "producer": meta["producer"],
           "intermediate_sha256": summary.get("cpacs2_intermediate_sha256"), "output": os.path.basename(out_path),
           "validation": result, "counts": dict(sorted(counts.items())), "repairs": repairs,
           "conventions": transform.conventions(tree),
           "origin_map": origin_map, "added": added, "vector_splits": vector_splits}
    doc["value_oracle"] = oracle.check(out_path, cpacs2_path, doc)
    if check is not None:
        check()
    with open(repairs_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, sort_keys=True, default=str)
        f.write("\n")
    vo = doc["value_oracle"]
    return {"written": True, "file": os.path.basename(out_path), "validation": result["verdict"],
            "value_oracle": "%s (%d elements from the intermediate; %d added by rules)" % (
                "ok" if vo["ok"] else "FAILED: %d mismatches" % vo["mismatch_count"], vo["elements_checked"],
                vo["elements_added_skipped"]),
            "xsd": result.get("xsd"), "repairs_file": os.path.basename(repairs_path), "repair_counts": doc["counts"],
            "conventions": doc["conventions"]}
