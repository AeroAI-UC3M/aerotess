"""Tier-2 output verification (DEC-0039): `.m` and `PRpoints.csv` of a run against reference outputs under the
`platform_v2` policy, stdlib only.

Vendored minimal subset of the AeroTESS comparator `tools/compare` 0.4.0 (AT-0003/AT-0013), so that the product test
suite stays self-contained:
  parse_m, parse_csv            <- tools/compare/parsers.py (parse_m, parse_csv; no vectors in these two kinds)
  classify_text, compare_values <- tools/compare/core.py (classify_text, p12, compare_values)
  fixed_input_keys              <- tools/compare/inputs.py (status_before_calc == 'fix' -> resolved_target)
  POLICY                        <- benchmarks/policies/platform_v2.json (rel_tol, abs_floor, discrete_keys,
                                   fix_status_exact false, strict_numeric_text false)
tests/test_tiers.py proves that the per-record classes equal those of tools/compare on the 14 references.

Tier-2 verdict for one case: PASS when the exit code, the termination (outcome), the statuses (statuses.csv text), the
checked-sweep counts per calcAuto run and the set of output files equal the reference, and every `.m` and
`PRpoints.csv` record is `identical` or `within_tol` (input-fixed and discrete keys exact).

Non-converging runs (AT-0021, DEC-0065, option C): when the reference run ended with exit status 3
(NotConvergingError), the values of ResultOnError.m are not compared in tier 2. They are the state after the iteration
has diverged (the first non-finite value appears at sweep 37 in DC03 and 17 in DC04), and they change with the
interpreter, e.g. under Python 3.14 (gh-69639). The exact checks above still apply, and the file must hold the same
records (names and occurrences); the largest relative deviation of the finite values is reported as information.
Tier 1 (byte identity) is unchanged.
"""
import collections
import csv
import decimal
import json
import os
import re

D = decimal.Decimal
CTX = decimal.Context(prec=60)
NUM_RE = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")
SPECIAL_RE = re.compile(r"^[+-]?(nan|inf)$", re.IGNORECASE)
COMPLEX_RE = re.compile(r"^\(?[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?([+-](\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?)?[jJ]\)?$")
M_LINE = re.compile(r"^(?P<name>[^=]+)=(?P<raw>.*);$")

POLICY = {
    "policy_id": "platform_v2",
    "rel_tol": D("1e-10"),
    "abs_floor": D("1e-12"),
    "strict_numeric_text": False,
    "fix_status_exact": False,
    "discrete_keys": ("fuselage.nPaxR", "fuselage.nRow", "fuselage.nAisle", "payload.paxSeats", "engine.nEngine",
                      "aircraft.nPilot", "aircraft.nCabinCrew", "fuel.TrimTank", "strut.active", "aircraft.twTO"),
}
GOOD = ("identical", "within_tol")
NOT_CONVERGING_EXIT = 3                          # NotConvergingError: ResultOnError.m instead of aerotess.m
RESULT_ON_ERROR = "ResultOnError.m"

# AT-0017: the reference build of the byte references (tier 1) is macOS on Apple silicon with numpy 2.5.4; any other
# platform or numpy version is tier 2. Used by tests/_common.py and `aerotess selftest`.
REFERENCE_BUILD = {"label": "macOS arm64", "sys_platform": "darwin", "machine": "arm64", "numpy": "2.5.4"}


def reference_build(numpy_version=None, sys_platform=None, machine=None):
    """True on the reference build (macOS arm64 with numpy 2.5.4). Arguments default to this interpreter; numpy is
    imported only when numpy_version is not given (False if it cannot be imported)."""
    import platform
    import sys
    if numpy_version is None:
        try:
            import numpy
            numpy_version = numpy.__version__
        except Exception:
            return False
    sys_platform = sys.platform if sys_platform is None else sys_platform
    machine = platform.machine() if machine is None else machine
    return (sys_platform == REFERENCE_BUILD["sys_platform"] and machine == REFERENCE_BUILD["machine"] and
            numpy_version == REFERENCE_BUILD["numpy"])


def parse_m(path):
    """{(component, None, parameter, occurrence): raw} and parse errors (tools/compare parse_m)."""
    records, errors = collections.OrderedDict(), []
    seen = collections.Counter()
    with open(path, encoding="utf-8", newline="") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            m = M_LINE.match(line)
            if not m:
                if line.strip():
                    errors.append("%s:%d" % (os.path.basename(path), n))
                continue
            name = m.group("name")
            seen[name] += 1
            comp, _, param = name.partition(".")
            records[(comp, None, param, seen[name])] = m.group("raw")
    return records, errors


def parse_csv(path):
    """{(None, None, column, row): raw} and parse errors (tools/compare parse_csv)."""
    records, errors = collections.OrderedDict(), []
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter=";"))
    if not rows:
        return records, errors
    header = rows[0]
    for r, row in enumerate(rows[1:], 1):
        if len(row) != len(header):
            errors.append("%s:%d" % (os.path.basename(path), r + 1))
        for c, col in enumerate(header):
            if c < len(row):
                records[(None, None, col, r)] = row[c]
    return records, errors


def parse_statuses(path):
    """{(component, None, parameter): status} from statuses.csv (first occurrence wins, as parse_log_statuses)."""
    out = {}
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            comp, _, param = row["longName"].partition(".")
            out.setdefault((comp, None, param), row["status"])
    return out


def fixed_input_keys(csv_path, case_id):
    """Sorted exact-only keys of a case: resolved targets of inputs with status_before_calc == 'fix'."""
    with open(csv_path, "rb") as f:
        raw = f.read()
    rows = [r for r in csv.DictReader(raw.decode("utf-8").splitlines()) if r["case_id"] == case_id]
    if not rows:
        raise ValueError("no input rows for case %r in %s" % (case_id, csv_path))
    keys = set()
    for r in rows:
        if r["status_before_calc"] != "fix":
            continue
        if not r["resolved_target"]:
            raise ValueError("unresolved fixed input %r in %s" % (r["name_raw"], csv_path))
        keys.add(r["resolved_target"])
    return sorted(keys)


def key_name(key):
    comp, _, param, _ = key
    return "%s.%s" % (comp, param) if comp is not None else param


def classify_text(raw):
    s = raw.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        return "string", s[1:-1]
    if NUM_RE.match(s):
        return "number", CTX.create_decimal(s)
    if SPECIAL_RE.match(s):
        v = CTX.create_decimal(s.lower().replace("inf", "Infinity"))
        return ("nan" if v.is_nan() else "number"), v
    if COMPLEX_RE.match(s):
        return "complex", s
    return "string", s


def _is_int_text(s):
    return re.match(r"^[+-]?\d+$", s.strip()) is not None


def compare_values(lraw, rraw, exact_only, lstat=None, rstat=None):
    """Class of one pair of raw texts (tools/compare core.compare_values under platform_v2; no overrides)."""
    cls = None
    if lstat is not None and rstat is not None and lstat != rstat:
        cls = "status_mismatch"
    if lraw.strip() == rraw.strip():
        return cls or "identical"
    lk, lv = classify_text(lraw)
    rk, rv = classify_text(rraw)
    if cls:
        return cls
    if "complex" in (lk, rk):
        return "type_mismatch"
    if "nan" in (lk, rk):
        return "within_tol" if lk == rk == "nan" else "type_mismatch"
    if lk != rk:
        return "type_mismatch"
    if lk == "string":
        return "out_of_tol"
    if not (lv.is_finite() and rv.is_finite()):
        return "within_tol" if lv == rv else "out_of_tol"
    diff = abs(lv - rv)
    if diff == 0:
        if POLICY["strict_numeric_text"] and _is_int_text(lraw) != _is_int_text(rraw):
            return "type_mismatch"
        return "within_tol"
    if exact_only:
        return "out_of_tol"
    scale = max(abs(lv), abs(rv))
    return "within_tol" if diff <= max(CTX.multiply(POLICY["rel_tol"], scale), POLICY["abs_floor"]) else "out_of_tol"


def compare_records(left, right, exact_keys=(), lstat=None, rstat=None):
    """[(key, class)] over the union of keys, sorted as tools/compare (key_sort)."""
    lstat, rstat = lstat or {}, rstat or {}
    have_status = bool(lstat) and bool(rstat)
    exact_keys = set(exact_keys)
    out = []
    for k in sorted(set(left) | set(right), key=lambda k: (k[0] or "", k[1] or "", k[2], k[3])):
        lr, rr = left.get(k), right.get(k)
        if lr is None or rr is None:
            out.append((k, "missing_left" if lr is None else "missing_right"))
            continue
        name = key_name(k)
        sk = (k[0], k[1], k[2])
        ls, rs = (lstat.get(sk), rstat.get(sk)) if have_status else (None, None)
        exact = name in exact_keys or name in POLICY["discrete_keys"] or (POLICY["fix_status_exact"] and "fix" in (ls, rs))
        out.append((k, compare_values(lr, rr, exact, ls, rs)))
    return out


def relative_deviation(lraw, rraw):
    """|l - r| / max(|l|, |r|) of two finite numbers as a float (0.0 when equal); None for anything else."""
    lk, lv = classify_text(lraw)
    rk, rv = classify_text(rraw)
    if lk != "number" or rk != "number" or not (lv.is_finite() and rv.is_finite()):
        return None
    if lv == rv:
        return 0.0
    return float(CTX.divide(abs(lv - rv), max(abs(lv), abs(rv))))


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def verify_case(out_dir, ref_dir, exact_keys, exit_code, ref_exit, sweeps=None, ref_sweeps=None,
                files=("aerotess.m", "ResultOnError.m", "statuses.csv", "PRpoints.csv"), outcome=None,
                ref_outcome=None):
    """Tier-2 verdict of one run directory against one reference directory. Returns a JSON-able dict.
    `outcome`/`ref_outcome`: the termination recorded in run_summary.json ("converged", "NotConvergingError", ...),
    compared exactly when ref_outcome is given."""
    res = {"tier": 2, "policy": POLICY["policy_id"], "checks": {}, "files": {}}
    produced = sorted(f for f in files if os.path.isfile(os.path.join(out_dir, f)))
    expected = sorted(f for f in files if os.path.isfile(os.path.join(ref_dir, f)))
    res["checks"]["exit_code"] = exit_code == ref_exit
    if ref_outcome is not None:
        res["checks"]["termination"] = outcome == ref_outcome
    res["checks"]["file_set"] = produced == expected
    if ref_sweeps is not None:
        res["checks"]["sweep_counts"] = list(sweeps or []) == list(ref_sweeps)
    not_converging = ref_exit == NOT_CONVERGING_EXIT
    if not_converging:
        res["not_converging_rule"] = ("DEC-0065: %s values not compared (state after divergence); exit code, "
                                      "termination, sweep counts, statuses and file set exact" % RESULT_ON_ERROR)
    lstat = rstat = None
    if "statuses.csv" in expected:
        same = "statuses.csv" in produced and \
            _read(os.path.join(out_dir, "statuses.csv")) == _read(os.path.join(ref_dir, "statuses.csv"))
        res["checks"]["statuses"] = same
        if "statuses.csv" in produced:
            lstat = parse_statuses(os.path.join(out_dir, "statuses.csv"))
            rstat = parse_statuses(os.path.join(ref_dir, "statuses.csv"))
    for fn in expected:
        if fn == "statuses.csv":
            continue
        entry = {"byte_identical": False}
        p_out, p_ref = os.path.join(out_dir, fn), os.path.join(ref_dir, fn)
        if fn not in produced:
            entry["verdict"] = "missing"
            res["files"][fn] = entry
            continue
        entry["byte_identical"] = _read(p_out) == _read(p_ref)
        parser = parse_csv if fn.endswith(".csv") else parse_m
        (left, lerr), (right, rerr) = parser(p_out), parser(p_ref)
        classes = compare_records(left, right, exact_keys if fn.endswith(".m") else (),
                                  lstat if fn.endswith(".m") else None, rstat if fn.endswith(".m") else None)
        counts = collections.Counter(c for _, c in classes)
        entry["records"] = len(classes)
        entry["counts"] = dict(sorted(counts.items()))
        entry["parse_errors"] = lerr + rerr
        bad = [(key_name(k), k[3], c) for k, c in classes if c not in GOOD]
        if not_converging and fn == RESULT_ON_ERROR:
            # DEC-0065: only the record structure must agree; the values are information
            entry["values_compared"] = False
            devs = [relative_deviation(left[k], right[k]) for k in left if k in right]
            finite = [d for d in devs if d is not None]
            entry["info_max_rel_dev"] = max(finite) if finite else None
            entry["info_records_not_finite_or_text"] = len(devs) - len(finite)
            entry["info_outside_platform_v2"] = len(bad)
            bad = [b for b in bad if b[2] in ("missing_left", "missing_right")]
        entry["not_ok"] = bad[:50]
        entry["verdict"] = "PASS" if not bad and not entry["parse_errors"] else "FAIL"
        res["files"][fn] = entry
    ok = all(res["checks"].values()) and all(e.get("verdict") == "PASS" for e in res["files"].values())
    res["verdict"] = "PASS" if ok else "FAIL"
    return res


def summary_line(case, res):
    """One-line verdict for logs."""
    f = res["files"]
    parts = ["%s %s%s" % (fn, e.get("verdict"), " (bytes identical)" if e.get("byte_identical") else "")
             for fn, e in sorted(f.items())]
    bad = [k for k, v in res["checks"].items() if not v]
    return "tier%d %s %s: %s%s" % (res["tier"], case, res["verdict"], "; ".join(parts),
                                   ("; failed checks: " + ", ".join(bad)) if bad else "")


def dump(res, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
