"""`aerotess selftest`: the installation check for students and IT.

The packaged inputs (Case A and the designed cases DC01-DC12, in selftest_data/cases) are run through the
normal command line, `python -m aerotess run`, one child process per case in a fresh temporary directory. The outputs
are compared with packaged references: selftest_data/references.json and references.zip for the edition legacy
(generated from tests/fixtures by tools/release/make_selftest_data.py), the same files in selftest_data/corrected for
the edition corrected (tools/release/make_selftest_corrected.py). Both editions calculate the same inputs:

  tier 1, the reference build (macOS arm64 with numpy 2.5.4; aerotess.verify.reference_build): exit code, checked
      sweeps per calcAuto run, the set of output files and the SHA-256 of aerotess.m or ResultOnError.m, statuses.csv,
      PRpoints.csv and toolOutput_cpacs3.xml;
  tier 2, any other build: exit code, checked sweeps per calcAuto run, the set of output files and the statuses.csv
      text, exact; aerotess.m/ResultOnError.m and PRpoints.csv under platform_v2 with aerotess.verify (input-fixed and
      discrete keys exact); toolOutput_cpacs3.xml element by element against the packaged reference: same element
      paths, attributes and non-numeric texts, numeric texts within platform_v2.
Which tier decides: `--tier auto` (the default) starts with tier 1 on the reference build and tier 2
elsewhere. On the reference build, a case whose only tier-1 failures are byte mismatches is re-evaluated under tier 2
on the same outputs and reported `PASS (tier 2: equal within 1e-10, not byte-identical)`, or FAIL with both results; a
tier-1 failure of an exact check (exit code, file set, sweep counts, CPACS checks) is not re-evaluated. `--tier 1`
stays strict (a failing case only gets a tier-2 diagnosis); `--tier 2` uses tier 2 for every case. Every case records
the tier that decided its verdict and why. Tier 2 itself is unchanged by the fallback.
Non-converging cases (DC03 and DC04 in edition legacy): from tier 2 on, the values of ResultOnError.m are not compared (they are
the state after divergence); exit code, termination, sweep counts, statuses, file set and record set are exact. Such a case is labelled NOT_CONVERGING in its decision, its JSON says `values_compared: false` (no
`platform_v2` check for the values), the largest relative deviation is kept as information (`info_max_rel_dev`) and
the console line gives no deviation figure.
In both tiers the CPACS 3.5.1 output must pass the IDREF/uID integrity check and the value oracle against the run's own
CPACS 2 intermediate (re-checked here, independently of the run). XSD validation is not part of the self-test: the
CPACS 3.5.1 schema is not distributed. Before the cases run, the installation is checked: numpy and lxml importable,
the source digest of the installed package of the edition, and the SHA-256 of every packaged reference text.

Exit status: 0 every case passed and the installation check passed; 1 otherwise (a case failed or was skipped);
2 usage error. Ctrl-C: the running cases are stopped, no further case starts, the temporary work
directory is removed as before, and main() raises Interrupted, whose text the command line prints as one
line (exit status 130).
"""
import concurrent.futures
import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

from . import __version__, editions, verify

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "selftest_data")
REFERENCES = "references.json"
TEXTS = "references.zip"
OUTPUTS = ("aerotess.m", "ResultOnError.m", "statuses.csv", "PRpoints.csv", "toolOutput_cpacs3.xml")
CPACS3, CPACS2 = "toolOutput_cpacs3.xml", "toolOutput_cpacs2_intermediate.xml"
ALIASES = {"A": "CASE_UC3MX_2018"}
CASE_TIMEOUT = 1200                                  # seconds per case (a case takes about 10 s on the reference Mac)
EXIT_PASS, EXIT_FAIL, EXIT_USAGE = 0, 1, 2
FALLBACK_PASS = "PASS (tier 2: equal within 1e-10, not byte-identical)"
NOT_CONVERGING = ("tier 2: not converging: exit code, end of the calculation, iterations and file set are equal; values not "
                  "compared")
NOT_CONVERGING_FAIL = "tier 2: not converging: an exact check or the list of results differs"
INFO_NOTE = ("information only: largest relative deviation of the finite values after divergence; the values are not "
             "compared")


class UsageError(Exception):
    pass


class Interrupted(KeyboardInterrupt):
    """Ctrl-C during the self-test, raised by main() after the cleanup; `text` is the line to print."""

    def __init__(self, text):
        KeyboardInterrupt.__init__(self, text)
        self.text = text


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    with open(p, "rb") as f:
        return sha256_bytes(f.read())


def reference_folder(data_dir=DATA_DIR, edition=None):
    """The folder with the two reference files of an edition; the inputs (cases/) are the same for all."""
    name = editions.get(edition).name
    return data_dir if name == "legacy" else os.path.join(data_dir, name)


def load_references(data_dir=DATA_DIR, edition=None):
    with open(os.path.join(reference_folder(data_dir, edition), REFERENCES), encoding="utf-8") as f:
        return json.load(f)


def case_order(case):
    """Case A, then the designed cases in order."""
    return ({v: i for i, v in enumerate(ALIASES.values())}.get(case, len(ALIASES)), case)


def resolve_cases(spec, known):
    """Case ids from a --cases value: A, DC01...DC12 (or the full ids), comma-separated; all cases if empty."""
    if not spec:
        return sorted(known, key=case_order)
    out = []
    for tok in spec.split(","):
        t = tok.strip()
        if not t:
            continue
        cid = ALIASES.get(t.upper()) or (t if t in known else None)
        if cid is None:
            hits = [c for c in known if c.upper().startswith(t.upper() + "_")]
            cid = hits[0] if len(hits) == 1 else None
        if cid is None:
            raise UsageError("unknown case %r (use A, DC01 ... DC12, or the full case ids)" % t)
        if cid not in out:
            out.append(cid)
    if not out:
        raise UsageError("--cases names no case")
    return out


def short_name(case):
    for k, v in ALIASES.items():
        if v == case:
            return "%s (Case %s)" % (case, k)
    return case


# -- environment and installation checks ------------------------------------------------------------------------------
def environment(edition=None):
    ed = editions.get(edition)
    info = {"aerotess": __version__, "edition": ed.name, "source_digest": ed.digest,
            "python": platform.python_version(), "implementation": platform.python_implementation(),
            "executable": sys.executable, "platform": platform.platform(), "system": platform.system(),
            "machine": platform.machine(), "package": os.path.dirname(os.path.abspath(__file__))}
    try:
        import numpy
        info["numpy"] = numpy.__version__
    except Exception as e:                          # ImportError, or OSError from a broken binary
        info["numpy"] = None
        info["numpy_error"] = "%s: %s" % (type(e).__name__, e)
    try:
        import lxml
        from lxml import etree
        info["lxml"] = lxml.__version__
        info["libxml2"] = ".".join(str(x) for x in etree.LIBXML_VERSION)
    except Exception as e:
        info["lxml"] = None
        info["lxml_error"] = "%s: %s" % (type(e).__name__, e)
    return info


def source_digest(edition=None):
    """Digest of the installed package of an edition by the freezing rule (aerotess/__init__.py): SHA-256 of the lines
    "<sha256 of the file>  aerotess/core/<path>\\n" of its .py files, sorted by path. The package is located, not
    imported (its import sets up the core's logging). Returns (digest, number of files) or (None, reason)."""
    import importlib.util
    package = editions.get(edition).package
    spec = importlib.util.find_spec(package)
    if spec is None or not spec.submodule_search_locations:
        return None, "package %s not found" % package
    pkg = list(spec.submodule_search_locations)[0]
    base = os.path.dirname(os.path.dirname(pkg))
    rows = []
    for d, dns, fns in os.walk(pkg):
        dns[:] = [x for x in dns if x != "__pycache__"]
        for fn in fns:
            if fn.endswith(".py"):
                p = os.path.join(d, fn)
                rows.append((os.path.relpath(p, base).replace(os.sep, "/"), sha256_file(p)))
    rows.sort()
    return sha256_bytes("".join("%s  %s\n" % (h, p) for p, h in rows).encode("utf-8")), len(rows)


def packaged_texts(folder, refs):
    """{member: bytes} of references.zip in the reference folder of an edition, and the list of problems (missing, unexpected or altered members)."""
    texts, problems = {}, []
    want = refs.get("texts", {})
    try:
        with zipfile.ZipFile(os.path.join(folder, TEXTS)) as z:
            for name in z.namelist():
                data = z.read(name)
                if name not in want:
                    problems.append("unexpected packaged reference %s" % name)
                elif sha256_bytes(data) != want[name]:
                    problems.append("packaged reference %s is altered (SHA-256 differs)" % name)
                texts[name] = data
    except (OSError, zipfile.BadZipFile) as e:
        return {}, ["packaged references unreadable: %s" % e]
    problems += ["packaged reference %s is missing" % n for n in sorted(set(want) - set(texts))]
    return texts, problems


def choose_tier(requested, numpy_version):
    """(starting tier, reason). auto: 1 on the reference build (re-evaluation: evaluate), else 2."""
    ref = verify.reference_build(numpy_version)
    desc = "%s with numpy %s" % (verify.REFERENCE_BUILD["label"], verify.REFERENCE_BUILD["numpy"])
    if requested == "1":
        return 1, "forced (--tier 1); byte identity with the reference build (%s)%s" % (
            desc, "" if ref else "; this is NOT the reference build, differences in the last digits are expected")
    if requested == "2":
        return 2, "forced (--tier 2); numbers must be equal within 1e-10"
    if ref:
        return 1, "reference build (%s): byte identity; a case that is not byte-identical is re-evaluated under " \
                  "tier 2 (equal within 1e-10)" % desc
    return 2, "not the reference build (%s): numbers must be equal within 1e-10" % desc


# -- running and checking one case ------------------------------------------------------------------------------------
def child_command(args):
    """`python -B -m aerotess ARGS` with the interpreter and isolation flags of this process. -B always,
    so that the case processes never write bytecode (with an editable install they compiled the frozen source into
    src/; an installed wheel is compiled by pip at install time, and -B does not stop reading that bytecode)."""
    cmd = [sys.executable, "-B"]
    if sys.flags.isolated:
        cmd.append("-I")
    else:
        if sys.flags.ignore_environment:
            cmd.append("-E")
        if sys.flags.no_user_site:
            cmd.append("-s")
    if sys.flags.utf8_mode and not os.environ.get("PYTHONUTF8") and "-I" not in cmd and "-E" not in cmd:
        cmd += ["-X", "utf8"]
    return cmd + ["-m", "aerotess"] + list(args)


# the running case processes, so that an interrupted self-test (Ctrl-C) can stop them before it removes
# its temporary work directory; no new case starts once _STOPPING is set.
_CHILDREN = set()
_CHILDREN_LOCK = threading.Lock()
_STOPPING = threading.Event()


def stop_children(grace=5.0):
    """Stop the running case processes: SIGINT first (KeyboardInterrupt, so that `aerotess run` removes its own
    temporary directory), then kill after `grace` seconds; on Windows terminate. Whatever a stopped case leaves is in
    its <work>/<case>/tmp directory (see run_case), which is removed with the work directory."""
    with _CHILDREN_LOCK:
        _STOPPING.set()
        procs = list(_CHILDREN)
    for p in procs:
        try:
            if os.name == "nt":
                p.terminate()
            else:
                p.send_signal(signal.SIGINT)
        except OSError:
            pass
    for p in procs:
        try:
            p.wait(timeout=grace)
        except subprocess.TimeoutExpired:
            p.kill()


def run_case(case, ref, data_dir, work, timeout=CASE_TIMEOUT, edition=None):
    """Run one packaged case in <work>/<case>/ (cwd/ and out/). Returns (returncode or None, out dir, record).
    The case process gets <work>/<case>/tmp as its temporary directory (TMPDIR, TEMP, TMP), so that
    nothing of a case can stay outside the work directory, even if the process is stopped; the directory is removed
    again when it is empty. cwd/ and tmp/ are created after the stop check, so a case that is skipped
    because the self-test was interrupted creates nothing."""
    base = os.path.join(work, case)
    out, cwd, tmp = os.path.join(base, "out"), os.path.join(base, "cwd"), os.path.join(base, "tmp")
    inp = os.path.join(data_dir, *ref["input"].split("/"))
    cmd = child_command(["run", inp, "--out", out, "--edition", editions.get(edition).name, "--quiet",
                         "--write-cpacs2-intermediate"])
    env = dict(os.environ, TMPDIR=tmp, TEMP=tmp, TMP=tmp)
    t0 = time.time()
    rec = {"command": cmd}
    try:
        with _CHILDREN_LOCK:
            if _STOPPING.is_set():
                rec["seconds"] = 0.0
                rec["error"] = "not run (self-test interrupted)"
                return None, out, rec
            os.makedirs(cwd)                     # only for a case that really starts (after the
            os.makedirs(tmp)                     # stop check)
            p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            _CHILDREN.add(p)
        try:
            _, err = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
            rec["seconds"] = round(time.time() - t0, 1)
            rec["error"] = "timed out after %d s" % timeout
            return None, out, rec
        finally:
            with _CHILDREN_LOCK:
                _CHILDREN.discard(p)
    finally:
        try:
            os.rmdir(tmp)                                # only when empty
        except OSError:
            pass
    rec["seconds"] = round(time.time() - t0, 1)
    rec["returncode"] = p.returncode
    rec["stderr_tail"] = err.decode("utf-8", "replace")[-1500:]
    return p.returncode, out, rec


def _first_line_difference(a, b):
    la, lb = a.splitlines(), b.splitlines()
    for i, (x, y) in enumerate(zip(la, lb), 1):
        if x != y:
            return "line %d: %r != reference %r" % (i, x[:80], y[:80])
    return "%d lines != reference %d lines" % (len(la), len(lb))


def _texts_close(a, b):
    """Element texts: equal, or numeric (also ';'-separated vectors) within platform_v2."""
    if a == b:
        return True
    ia, ib = a.split(";"), b.split(";")
    if len(ia) != len(ib):
        return False
    for x, y in zip(ia, ib):
        if x.strip() == y.strip():
            continue
        kx, _ = verify.classify_text(x)
        ky, _ = verify.classify_text(y)
        if kx != "number" or ky != "number" or verify.compare_values(x, y, False) not in verify.GOOD:
            return False
    return True


def compare_cpacs3(out_path, ref_path):
    """Element-by-element comparison of a CPACS 3.5.1 output with the packaged reference. Returns (ok, first
    difference or None, number of elements)."""
    from .cpacs3 import validate
    a, b = validate.parse_safe(out_path), validate.parse_safe(ref_path)
    ea, eb = list(a.getroot().iter()), list(b.getroot().iter())
    for x, y in zip(ea, eb):
        px, py = a.getpath(x), b.getpath(y)
        if px != py:
            return False, "element %s != reference %s" % (px, py), len(ea)
        if dict(x.attrib) != dict(y.attrib):
            return False, "%s: attributes %s != reference %s" % (px, dict(x.attrib), dict(y.attrib)), len(ea)
        tx, ty = (x.text or "").strip() if len(x) == 0 else "", (y.text or "").strip() if len(y) == 0 else ""
        if not _texts_close(tx, ty):
            return False, "%s: %r != reference %r" % (px, tx[:60], ty[:60]), len(ea)
    if len(ea) != len(eb):
        return False, "%d elements != reference %d" % (len(ea), len(eb)), len(ea)
    return True, None, len(ea)


def check_cpacs3_integrity(out):
    """IDREF/uID integrity of the written file and the value oracle against the run's own CPACS 2 intermediate,
    re-checked here. Returns (ok, first problem or None)."""
    from .cpacs3 import oracle, validate
    x3, x2 = os.path.join(out, CPACS3), os.path.join(out, CPACS2)
    probs = validate.idref_problems(validate.parse_safe(x3).getroot())
    if probs:
        return False, "CPACS 3.5.1 IDREF/uID integrity: %s %s" % (probs[0]["kind"], probs[0]["path"])
    if not os.path.isfile(x2):
        return False, "CPACS 2 intermediate missing (value oracle not possible)"
    with open(os.path.join(out, "cpacs3_repairs.json"), encoding="utf-8") as f:
        record = json.load(f)
    vo = oracle.check(x3, x2, record)
    if not vo["ok"]:
        m = vo["mismatches"][0]
        return False, "CPACS 3.5.1 value oracle: %d mismatches, first at %s" % (vo["mismatch_count"], m["path"])
    return True, None


def check_case(case, ref, out, returncode, ref_dir, tier):
    """Verdict of one run directory against the reference texts in ref_dir. Returns a JSON-able dict with "verdict"
    (PASS or FAIL), "first_difference" and the individual checks."""
    res = {"case": case, "tier": tier, "checks": {}, "first_difference": None}
    first = []

    def note(name, ok, why):
        res["checks"][name] = bool(ok)
        if not ok and why:
            first.append(why)

    note("exit_code", returncode == ref["exit"], "exit code %s != reference %s" % (returncode, ref["exit"]))
    produced = sorted(f for f in OUTPUTS if os.path.isfile(os.path.join(out, f)))
    expected = sorted(ref["files"])
    note("file_set", produced == expected, "output files %s != reference %s" % (produced, expected))
    sweeps = outcome = None
    summary = os.path.join(out, "run_summary.json")
    if os.path.isfile(summary):
        with open(summary, encoding="utf-8") as f:
            run = json.load(f)
        sweeps, outcome = run.get("calcAuto_iteration_lines"), run.get("outcome")
    note("sweep_counts", sweeps == ref["sweeps"], "iterations of each calculation %s != reference %s" % (
        sweeps, ref["sweeps"]))
    if tier == 1:
        for fn in expected:
            p = os.path.join(out, fn)
            note("sha256 " + fn, os.path.isfile(p) and sha256_file(p) == ref["files"][fn],
                 "%s is not byte-identical to the reference" % fn)
    else:
        v = verify.verify_case(out, ref_dir, ref["exact_keys"], returncode, ref["exit"], sweeps, ref["sweeps"],
                               files=OUTPUTS[:4], outcome=outcome, ref_outcome=ref.get("outcome"))
        if "termination" in v["checks"]:
            note("termination", v["checks"]["termination"], "termination %s != reference %s" % (
                outcome, ref.get("outcome")))
        roe = v["files"].get(verify.RESULT_ON_ERROR, {})
        if roe.get("values_compared") is False:          # not converging; values are information
            res["values_compared"] = False
            res["not_converging"] = {"rule": v.get("not_converging_rule"), "values_compared": False,
                                     "info_max_rel_dev": roe.get("info_max_rel_dev"),
                                     "info_outside_platform_v2": roe.get("info_outside_platform_v2"),
                                     "info_note": INFO_NOTE}
        if "statuses.csv" in expected:
            ok = v["checks"].get("statuses", False)
            why = None
            if not ok and os.path.isfile(os.path.join(out, "statuses.csv")):
                with open(os.path.join(out, "statuses.csv"), encoding="utf-8", newline="") as f1, \
                        open(os.path.join(ref_dir, "statuses.csv"), encoding="utf-8", newline="") as f2:
                    why = "statuses.csv " + _first_line_difference(f1.read(), f2.read())
            note("statuses.csv", ok, why or "statuses.csv missing")
        for fn, e in sorted(v["files"].items()):
            bad = e.get("not_ok") or []
            why = "%s: %s" % (fn, e.get("verdict")) if not bad else "%s: %s (occurrence %s) %s" % (fn, *bad[0])
            if e.get("parse_errors"):
                why = "%s: unparsable line %s" % (fn, e["parse_errors"][0])
            if e.get("values_compared") is False:        # records only, no platform_v2 claim
                note("records %s (values not compared)" % fn, e.get("verdict") == "PASS", why)
            else:
                note("platform_v2 " + fn, e.get("verdict") == "PASS", why)
        if CPACS3 in expected and CPACS3 in produced:
            ok, why, n = compare_cpacs3(os.path.join(out, CPACS3), os.path.join(ref_dir, CPACS3))
            note("platform_v2 " + CPACS3, ok, "%s: %s" % (CPACS3, why))
            res["cpacs3_elements"] = n
    if CPACS3 in expected and CPACS3 in produced:
        ok, why = check_cpacs3_integrity(out)
        note("cpacs3 integrity and value oracle", ok, why)
    res["verdict"] = "PASS" if all(res["checks"].values()) else "FAIL"
    res["first_difference"] = first[0] if first else None
    return res


def byte_mismatches_only(res):
    """True when a tier-1 result failed and every failed check is a byte comparison ("sha256 <file>")."""
    failed = [k for k, ok in res["checks"].items() if not ok]
    return bool(failed) and all(k.startswith("sha256 ") for k in failed)


def evaluate(case, ref, out, returncode, ref_dir, tier, mode):
    """Verdict of one case and the tier that decided it. tier: the starting tier from choose_tier; mode:
    the --tier value ("auto", "1" or "2"). A tier-2 result and a passing tier-1 result stand. A failing tier-1 result
    is compared under tier 2 as well; in auto mode, when its only failures are byte mismatches, the tier-2 result
    decides (PASS (tier 2: equal within 1e-10, not byte-identical), or FAIL) and the tier-1 result is kept under
    "tier1". Otherwise (--tier 1, or an exact check failed) tier 1 decides and the tier-2 verdict is a diagnosis.
    Adds "decided_by_tier" and "decision" (why)."""
    r = check_case(case, ref, out, returncode, ref_dir, tier)
    if tier == 2:
        r["decided_by_tier"] = 2
        if r.get("not_converging"):
            r["decision"] = NOT_CONVERGING if r["verdict"] == "PASS" else NOT_CONVERGING_FAIL
        else:
            r["decision"] = "tier 2: " + ("equal within 1e-10" if r["verdict"] == "PASS" else
                                          "not equal within 1e-10, or an exact check differs")
        return r
    if r["verdict"] == "PASS":
        r["decided_by_tier"] = 1
        r["decision"] = "tier 1: byte-identical to the reference build"
        return r
    t2 = check_case(case, ref, out, returncode, ref_dir, 2)
    bytes_only = byte_mismatches_only(r)
    if mode == "auto" and bytes_only:
        t2["tier1"] = {"verdict": r["verdict"], "first_difference": r["first_difference"], "checks": r["checks"]}
        t2["decided_by_tier"] = 2
        if t2.get("not_converging"):
            t2["decision"] = NOT_CONVERGING if t2["verdict"] == "PASS" else \
                "FAIL (tier 2, after a tier-1 byte mismatch): " + NOT_CONVERGING_FAIL[len("tier 2: "):]
        else:
            t2["decision"] = FALLBACK_PASS if t2["verdict"] == "PASS" else \
                "FAIL (tier 2, after a tier-1 byte mismatch): not equal within 1e-10, or an exact check differs"
        return t2
    r["tier2_diagnosis"] = t2["verdict"]
    r["tier2_first_difference"] = t2["first_difference"]
    r["decided_by_tier"] = 1
    if mode == "1":
        r["decision"] = "tier 1 (--tier 1, strict): " + ("not byte-identical" if bytes_only else "an exact check "
                                                         "differs")
    else:
        r["decision"] = "tier 1: an exact check differs (%s); not re-evaluated under tier 2" % ", ".join(
            k for k, ok in sorted(r["checks"].items()) if not ok and not k.startswith("sha256 "))
    return r


def case_detail(r):
    """The text after the case name on a PASS/FAIL line."""
    if r["verdict"] == "PASS":
        took = ("%.1f s" % r["seconds"]) if r.get("seconds") is not None else ""
        if r.get("not_converging"):                     # no platform_v2 claim, no deviation figure
            return ("(not converging: values after divergence not compared) " + took).strip()
        return ("(tier 2: equal within 1e-10, not byte-identical) " + took).strip() if "tier1" in r else took
    if "tier1" in r:
        return "%s; tier 2: FAIL, %s" % (r["tier1"]["first_difference"], r.get("first_difference"))
    extra = r.get("first_difference") or "failed"
    if r.get("tier2_diagnosis"):
        extra += " (tier-2 comparison: %s)" % r["tier2_diagnosis"]
    return extra


def extract_reference(case, ref, texts, dest):
    os.makedirs(dest)
    for fn in ref["files"]:
        with open(os.path.join(dest, fn), "wb") as f:
            f.write(texts["%s/%s" % (case, fn)])
    return dest


def remove_tree(path, attempts=5, delay=0.5, rmtree=shutil.rmtree):
    """Remove a temporary directory; on Windows a file may still be open for a moment (virus scanners, indexers), so
    retry, then give up and leave it. Returns True when the directory is gone."""
    for i in range(attempts):
        try:
            rmtree(path)
        except FileNotFoundError:
            return True
        except OSError:
            if i + 1 < attempts:
                time.sleep(delay)
            continue
        if not os.path.exists(path):
            return True
    return not os.path.exists(path)


# -- command ----------------------------------------------------------------------------------------------------------
class _Printer(object):
    def __init__(self, quiet):
        self.quiet = quiet

    def __call__(self, line, always=False):
        if always or not self.quiet:
            sys.stdout.write(line + "\n")
            sys.stdout.flush()


def main(cases=None, tier="auto", keep=None, quiet=False, jobs=0, data_dir=None, edition=None):
    """Run the self-test of one edition (None: the default one) or of "all"; returns the exit status (0 pass, 1 fail,
    2 usage). The temporary work directory (no --keep) is removed in every case, also when the self-test is
    interrupted (Ctrl-C) or fails. On Ctrl-C, after that cleanup, raises Interrupted with the line that says what
    happened. With "all" the editions run one after the other, and each has its own folder in --keep."""
    made = []
    progress = {"done": 0}
    _STOPPING.clear()
    names = list(editions.EDITIONS) if edition == "all" else [editions.get(edition).name]
    try:
        if keep:
            keep = os.path.abspath(keep)
            if os.path.exists(keep) and (not os.path.isdir(keep) or os.listdir(keep)):
                raise UsageError("--keep %s must be a new or empty directory" % keep)
            progress["keep"] = keep
        folders = [keep and (os.path.join(keep, n) if len(names) > 1 else keep) for n in names]
        progress["folders"] = [f for f in folders if f]
        status = EXIT_PASS
        for i, (name, folder) in enumerate(zip(names, folders)):
            status = max(status, _main(cases, tier, folder, quiet, jobs, data_dir, made, progress, name, len(names) - i - 1))
        return status
    except KeyboardInterrupt:
        left = [d for d in made if os.path.isdir(d) and not remove_tree(d)]
        del made[:]
        raise Interrupted(interrupted_text(progress, left)) from None
    finally:
        for d in made:
            if os.path.isdir(d):
                remove_tree(d)


def interrupted_text(progress, left):
    """The line printed when the self-test is interrupted. progress: what _main had reached
    ("total" cases to run, "done" cases finished, "keep" folder); left: temporary directories that could not be
    removed."""
    total, done = progress.get("total"), progress.get("done", 0)
    if not total:
        text = "interrupted before any case was run"
    elif done < total:
        text = ("interrupted after %d of %d case%s; the running cases were stopped and no further case was started"
                % (done, total, "" if total == 1 else "s"))
    else:
        text = "interrupted after all %d case%s had run" % (total, "" if total == 1 else "s")
    keep = progress.get("keep")
    if keep:
        complete = all(os.path.isfile(os.path.join(f, "selftest_summary.json")) for f in progress.get("folders") or [keep])
        text += "; the outputs so far are kept in %s%s" % (keep, "" if complete else
                                                           " (incomplete; no selftest_summary.json)")
    elif left:
        text += ("; the temporary work directory %s could not be removed (a file is still in use); it can be deleted "
                 "later" % ", ".join(left))
    elif progress.get("work"):
        text += "; the temporary work directory was removed"
    return text


def _main(cases, tier, keep, quiet, jobs, data_dir, made, progress, edition, later):
    """The self-test of one edition. later: the number of editions that follow."""
    t0 = time.time()
    ed = editions.get(edition)
    say = _Printer(quiet)
    data_dir = data_dir or DATA_DIR
    if tier not in ("1", "2", "auto"):
        raise UsageError("--tier must be 1, 2 or auto")
    try:
        refs = load_references(data_dir, ed.name)
    except (OSError, ValueError) as e:
        raise UsageError("packaged self-test data not readable in %s (%s); reinstall aerotess" % (data_dir, e))
    selected = resolve_cases(cases, refs["cases"])
    if keep:
        os.makedirs(keep, exist_ok=True)
        work = keep
    else:
        work = tempfile.mkdtemp(prefix="aerotess_selftest_")
        made.append(work)
        progress["work"] = work
    env = environment(ed.name)
    t, why = choose_tier(tier, env.get("numpy"))
    say("aerotess selftest: AeroTESS %s, edition %s" % (__version__, ed.name), always=True)
    say("  Python %s (%s) on %s; numpy %s; lxml %s%s" % (
        env["python"], env["implementation"], env["platform"], env.get("numpy") or "NOT IMPORTABLE",
        env.get("lxml") or "NOT IMPORTABLE", " (libxml2 %s)" % env["libxml2"] if env.get("libxml2") else ""),
        always=True)
    say("  package: %s" % env["package"])
    say("  tier %d: %s" % (t, why), always=True)

    install = {}
    digest, n = source_digest(ed.name)
    install["frozen_source"] = {"ok": digest == ed.digest, "digest": digest, "files": n}
    texts, problems = packaged_texts(reference_folder(data_dir, ed.name), refs)
    install["packaged_references"] = {"ok": not problems, "problems": problems}
    install["numpy"] = {"ok": bool(env.get("numpy")), "error": env.get("numpy_error")}
    install["lxml"] = {"ok": bool(env.get("lxml")), "error": env.get("lxml_error")}
    install_ok = all(v["ok"] for v in install.values())
    msgs = []
    if not install["frozen_source"]["ok"]:
        msgs.append("source digest %s != %s (the installed files of %s are not those of the edition)" % (
            digest, ed.digest, ed.package))
    msgs += problems
    for mod in ("numpy", "lxml"):
        if not install[mod]["ok"]:
            msgs.append("%s cannot be imported (%s); repair with: python -m pip install --force-reinstall %s" % (
                mod, install[mod]["error"], mod))
    say("  installation: %s" % ("ok (source digest, packaged references, numpy, lxml)" if install_ok else
                                "FAIL: " + "; ".join(msgs)), always=True)

    results = {}
    runnable = []
    for case in selected:
        missing = [fn for fn in refs["cases"][case]["files"] if "%s/%s" % (case, fn) not in texts or any(
            ("%s/%s" % (case, fn)) in p for p in problems)]
        if not env.get("numpy") or not env.get("lxml"):
            results[case] = {"case": case, "verdict": "SKIP", "reason": "numpy or lxml cannot be imported"}
        elif missing:
            results[case] = {"case": case, "verdict": "FAIL", "first_difference": "packaged reference %s/%s is "
                             "missing or altered" % (case, missing[0]), "checks": {}}
        else:
            runnable.append(case)
    for case in selected:
        if case in results:
            r = results[case]
            say("%-4s  %-30s %s" % (r["verdict"], short_name(case), r.get("reason") or r.get("first_difference")),
                always=True)
    if runnable:
        n_jobs = jobs if jobs and jobs > 0 else max(1, min(4, os.cpu_count() or 1))
        say("  running %d case%s with %d parallel job%s in %s ..." % (
            len(runnable), "" if len(runnable) == 1 else "s", n_jobs, "" if n_jobs == 1 else "s", work))

        def one(case):
            ref = refs["cases"][case]
            try:
                code, out, rec = run_case(case, ref, data_dir, work, edition=ed.name)
                if code is None:
                    r = {"case": case, "verdict": "FAIL", "first_difference": rec["error"], "checks": {}}
                else:
                    ref_dir = extract_reference(case, ref, texts, os.path.join(work, case, "reference"))
                    r = evaluate(case, ref, out, code, ref_dir, t, tier)
                    if r["verdict"] == "FAIL" and code not in (0, 3):
                        r["stderr_tail"] = rec.get("stderr_tail")
                r["seconds"] = rec.get("seconds")
                r["returncode"] = code
            except Exception as e:                      # a crash of the check itself is a failure, not a traceback
                r = {"case": case, "verdict": "FAIL", "first_difference": "self-test error: %s: %s" % (
                    type(e).__name__, e), "checks": {}}
            return r

        progress["total"] = progress["done"] + len(runnable) + later * len(selected)
        with concurrent.futures.ThreadPoolExecutor(max_workers=n_jobs) as ex:
            futs = {ex.submit(one, c): c for c in runnable}
            try:
                for fut in concurrent.futures.as_completed(futs):
                    r = fut.result()
                    results[r["case"]] = r
                    progress["done"] += 1
                    say("%-4s  %-30s %s" % (r["verdict"], short_name(r["case"]), case_detail(r)),
                        always=r["verdict"] != "PASS")
                    if r.get("stderr_tail"):
                        say("      " + r["stderr_tail"].strip().splitlines()[-1][:200], always=True)
            except BaseException:                        # Ctrl-C: start no further case, stop the running ones
                ex.shutdown(wait=False, cancel_futures=True)
                stop_children()
                raise

    counts = {k: sum(1 for r in results.values() if r["verdict"] == k) for k in ("PASS", "FAIL", "SKIP")}
    ok = install_ok and counts["PASS"] == len(selected)
    seconds = round(time.time() - t0, 1)
    decided = {str(k): sum(1 for r in results.values() if r.get("decided_by_tier") == k) for k in (1, 2)}
    after_mismatch = sum(1 for r in results.values() if "tier1" in r)
    parts = ["tier %s: %d" % (k, n) for k, n in sorted(decided.items()) if n]
    if after_mismatch:
        parts[-1] += " (%d after a tier-1 byte mismatch)" % after_mismatch
    doc = {"label": "AeroTESS self-test summary", "verdict": "PASS" if ok else "FAIL", "tier": t,
           "tier_reason": why, "tier_mode": tier, "decided_by_tier": decided,
           "tier2_after_tier1_byte_mismatch": after_mismatch, "environment": env, "installation": install,
           "cases": [results[c] for c in selected], "counts": counts, "seconds": seconds, "work_dir": work}
    if keep:
        with open(os.path.join(keep, "selftest_summary.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, indent=1, sort_keys=True, default=str)
            f.write("\n")
    else:
        made.remove(work)                                # removed here; main() does not try again
        if not remove_tree(work):
            say("  note: could not remove the temporary directory %s (a file is still in use); it can be deleted "
                "later" % work, always=True)
    say("summary: %d passed, %d failed, %d skipped of %d case%s; edition %s; installation %s; %s%.0f s -> %s" % (
        counts["PASS"], counts["FAIL"], counts["SKIP"], len(selected), "" if len(selected) == 1 else "s", ed.name,
        "ok" if install_ok else "FAIL", ("decided by " + ", ".join(parts) + "; ") if parts else "", seconds,
        "PASS" if ok else "FAIL"), always=True)
    if keep:
        say("  outputs and selftest_summary.json kept in %s" % keep, always=True)
    return EXIT_PASS if ok else EXIT_FAIL
