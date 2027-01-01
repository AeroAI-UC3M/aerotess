#!/usr/bin/env python3
"""Build the documentation site of AeroTESS as static files.

    python build_site.py OUT [--keep-runs DIR]

OUT must not exist. Use a Python environment made from site/requirements-site.txt and site/requirements-aerotess.txt.
The build runs the installed aerotess (the version in VERSION, from an installed package, never from a source tree), writes
the results into the pages, draws the figures and the viewer pages from those runs, and calls Sphinx. No result is typed in a page:
the pages hold markers such as @{first:aircraft.mTOM|0}, replaced here (see _ext/aerotess_site.py). The sources are not changed:
everything happens in a temporary folder. The same inputs and the same environment give the same bytes.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import concurrent.futures
import datetime
import importlib
import importlib.metadata
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

VERSION = "0.4.0"
LEGACY = "legacy_"                                     # the runs with this prefix use --edition legacy, all others the default edition
HERE = Path(__file__).resolve().parent
SECONDS = re.compile(r"(?<=[(,] )\d+(?:\.\d+)? s(?=\))|(?<=\()\d+(?:\.\d+)? s(?=\))")             # the duration of a run differs every time


def layout():
    """(site sources, folder of the examples, folder of the logos): in the public repository this script lies in site/."""
    if (HERE / "conf.py").is_file():
        return HERE, HERE.parent / "examples", HERE.parent / "assets/logo"
    root = HERE.parent.parent
    return root / "public/site", root / "public/examples", root / "docs/assets/logo"


def release_date():
    """The day of the publication, from release.json beside the pages: the only place that holds it."""
    return datetime.date.fromisoformat(json.loads((layout()[0] / "release.json").read_text(encoding="utf-8"))["date"])


def package_folder():
    """The folder of the installed package; stops for another version or for a source tree on the path."""
    if importlib.metadata.version("aerotess") != VERSION:
        raise SystemExit("aerotess %s is needed, found %s" % (VERSION, importlib.metadata.version("aerotess")))
    folder = Path(importlib.util.find_spec("aerotess").origin).parent
    if "site-packages" not in folder.parts:
        raise SystemExit("aerotess is not an installed package: %s" % folder)
    return folder


def change(text, **values):
    """The example input with other values; a parameter that is not in it is added to the engine."""
    for name, value in values.items():
        text, n = re.subn(r"(<name>%s</name><value>)[^<]*" % name, r"\g<1>%s" % value, text)
        if n != 1:
            raise SystemExit("the example input has %d parameters %s" % (n, name))
    return text


def with_tail_mass(text, mass):
    """The T-tail input with a fixed mass of the horizontal tail, which the program loses."""
    head, tail, rest = text.partition("<name>htp</name>")
    if not tail or "</disciplines>" not in rest or "mHtp" in text:
        raise SystemExit("the T-tail input has changed")
    return head + tail + rest.replace("</disciplines>", "<discipline><name>Mass</name><parameters><parameter><name>mHtp</name><value>%d</value>"
                                      "<status>fix</status></parameter></parameters></discipline></disciplines>" % mass, 1)


def inputs(examples, package):
    """{run: input text}: the runs whose results the pages show."""
    first = (examples / "first_aircraft.xml").read_text(encoding="utf-8")
    cases = package / "selftest_data/cases"
    out = {"first": first, "second": change(first, aspectRatio=11), "too_small": change(first, paxSeats=300, desRange=6000000),
           "larger_wing": change(first, paxSeats=300, desRange=6000000, refArea=220),
           "misspelled": first.replace("<name>aspectRatio</name>", "<name>aspectratio</name>")}
    for run, case in (("case_a", "CASE_UC3MX_2018"), ("dc07", "DC07_strut"), ("dc08", "DC08_ttail")):
        found = sorted((cases / case / "ToolInput").glob("*.xml"))
        out[run] = found[0].read_text(encoding="utf-8")
    out.update({LEGACY + run: out[run] for run in ("first", "second", "larger_wing", "case_a", "dc07", "dc08")})
    out[LEGACY + "dc08_mass"] = with_tail_mass(out["dc08"], 620)
    return out


def command(args, cwd, expect=(0,)):
    epoch = datetime.datetime.combine(release_date(), datetime.time(), datetime.timezone.utc)        # the date stamped where a tool wants one
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1", SOURCE_DATE_EPOCH="%d" % epoch.timestamp(), MPLCONFIGDIR=str(cwd / ".mpl"))
    env.pop("PYTHONPATH", None)
    p = subprocess.run([sys.executable] + args, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8")
    if p.returncode not in expect:
        raise SystemExit("%s: exit %d\n%s%s" % (" ".join(args), p.returncode, p.stdout[-3000:], p.stderr[-3000:]))
    return p


def results(folder):
    out = {}
    for line in (folder / "aerotess.m").read_text(encoding="latin-1").splitlines():
        name, equals, value = line.strip().rstrip(";").partition("=")
        if equals:
            out[name] = value
    return out


def do_runs(work, texts):
    """Run every input (named run.xml, into the folder run). Returns {run: {exit, console, results}}."""
    def one(run):
        source = "first_aircraft.xml" if run == "first" else run + ".xml"
        if run != "first":
            (work / source).write_text(texts[run], encoding="utf-8")
        edition = ["--edition", "legacy"] if run.startswith(LEGACY) else []
        p = command(["-m", "aerotess", "run", source, "--out", run] + edition, work, expect=(0, 3))
        converged = p.returncode == 0
        # the warnings (error stream) come before the last two lines; the line of a slow run ("still calculating", every 20 s) depends on the computer
        console = "".join(line for line in (p.stderr + p.stdout).splitlines(True) if "still calculating" not in line)
        names, corners = [r.split(";") for r in (work / run / "PRpoints.csv").read_text(encoding="utf-8").splitlines()] if converged else ([], [])
        return run, {"exit": p.returncode, "console": SECONDS.sub("… s", console).strip(),
                     "corners": dict(zip(names, map(float, corners))),
                     "results": results(work / run) if converged else {}}
    with concurrent.futures.ThreadPoolExecutor(max(2, min(8, (os.cpu_count() or 2) - 2))) as pool:
        return dict(pool.map(one, texts))


PYTHON_PAGE = ("first", "name", "input", "failed", "legacy", "export")         # the code blocks of python.md, in their order


def python_page(site, work):
    """What the code blocks of the page on the Python interface print, run one after the other as a reader does it: {python_NAME: text}."""
    blocks = re.findall(r"(?ms)^```python\n(.*?)^```$", (site / "python.md").read_text(encoding="utf-8"))
    if len(blocks) != len(PYTHON_PAGE):
        raise SystemExit("python.md has %d code blocks, not %d" % (len(blocks), len(PYTHON_PAGE)))
    folder = work / "python_page"
    folder.mkdir()
    shutil.copy(work / "first_aircraft.xml", folder)
    blocks[1] = "try:\n    %s\nexcept KeyError as error:\n    print('UnknownName:', error)\n" % blocks[1].strip()        # an interactive session prints it like this
    (folder / "page.py").write_text("".join("print('=== %s')\n%s\n" % pair for pair in zip(PYTHON_PAGE, blocks)), encoding="utf-8")
    printed = command(["page.py"], folder).stdout.replace(str(folder) + os.sep, "")
    parts = re.split(r"(?m)^=== (\w+)\n", printed)[1:]
    return {"python_" + name: text.rstrip() for name, text in zip(parts[::2], parts[1::2])}


def derived(runs, study, after_step):
    """Values that the pages show and that are computed from the runs. after_step: the run of the study just above 5 550 km."""
    def f(run, name):
        return float(runs[run]["results"][name])
    out = {}
    for name in ("aircraft.mTOM", "aircraft.oEM", "fuel.mFM", "aircraft.loDCR", "engine.thrustTOISA", "aircraft.DOC"):
        out["editions." + name] = 100 * (f("case_a", name) / f(LEGACY + "case_a", name) - 1)              # from legacy to corrected
    for run in ("case_a", LEGACY + "case_a"):
        out[run + ".point_a"] = runs[run]["corners"]["RangeA"]
    for run in ("first", "second", "larger_wing", "case_a", "dc07", "dc08"):
        out[run + ".sum"] = f(run, "aircraft.oEM") + f(run, "payload.mPayload") + f(run, "fuel.mFM")
        out[run + ".thrust_to_weight"] = f(run, "engine.nEngine") * f(run, "engine.thrustTO") / (f(run, "aircraft.mTOM") * 9.81)
        out[run + ".thrust_to_weight_isa"] = f(run, "engine.nEngine") * f(run, "engine.thrustTOISA") / (f(run, "aircraft.mTOM") * 9.81)
        out[run + ".tank_use"] = 100 * f(run, "fuel.mFM") / f(run, "fuel.mFuelMAX")
        out[run + ".empty_fraction"] = f(run, "aircraft.oEM") / f(run, "aircraft.mTOM")
    for name in ("aircraft.mTOM", "aircraft.oEM", "fuel.mFM", "wing.mWing", "aircraft.loDCR", "wing.span"):
        out["change." + name] = f("second", name) - f("first", name)
        out["change_percent." + name] = 100 * (f("second", name) / f("first", name) - 1)
    lines = [r.split(",") for r in study.splitlines()[1:]]
    out["study.count"], tank = len(lines), f("first", "fuel.mFuelMAX")
    masses = {int(r[0]): [float(v) for v in r[1:]] for r in lines}
    out["study.step"] = masses[5600][0] - masses[5500][0]
    out["study.before"] = (masses[5500][0] - masses[5000][0]) / 5               # per 100 km
    out["study.first_over_tank"] = min(km for km, m in masses.items() if m[2] > tank)
    out["study.last_in_tank"] = max(km for km, m in masses.items() if m[2] <= tank)
    out["passenger_before"] = f("first", "payload.mSinglePax")
    out["passenger_after"] = float(after_step["payload.mSinglePax"])
    out["cabin_before"], out["cabin_after"] = f("first", "fuselage.lcabin"), float(after_step["fuselage.lcabin"])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--keep-runs", type=Path, help="copy the runs of the build to this new folder")
    a = ap.parse_args(argv)
    if a.out.exists():
        raise SystemExit("%s exists" % a.out)
    site, examples, logos = layout()
    package = package_folder()
    with tempfile.TemporaryDirectory(prefix="aerotess_site_") as tmp:
        tmp = Path(os.path.realpath(tmp))
        work, src = tmp / "work", tmp / "src"
        work.mkdir()
        shutil.copytree(site, src, ignore=shutil.ignore_patterns("__pycache__", "_build", "_generated", "build_site.py", "requirements-*.txt"))
        downloads, generated = src / "_static/downloads", src / "_generated"
        generated.mkdir()
        (src / "_static/viewer").mkdir()

        # 1. at the same time: the runs, the range study exactly as the reader gets it, and the list of the parameters
        texts = inputs(examples, package)
        for script in ("check_masses.py", "range_study.py", "aspect_ratio_study.py"):
            shutil.copy(downloads / script, work)
        (work / "first_aircraft.xml").write_text(texts["first"], encoding="utf-8")
        (work / "parameters").mkdir()
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            jobs = [pool.submit(do_runs, work, texts), pool.submit(command, ["range_study.py"], work),
                    pool.submit(command, [str(src / "_ext/aerotess_parameters.py"), str(work / "first_aircraft.xml"), str(work / "parameters"),
                                          str(generated / "parameters.html"), str(generated / "parameters.json")], work)]
            runs, printed, _ = [job.result() for job in jobs]
        for run, r in runs.items():
            if r["exit"] != (3 if run == "too_small" else 0):
                raise SystemExit("%s ended with status %d" % (run, r["exit"]))
            edition = json.loads((work / run / "run_summary.json").read_text(encoding="utf-8"))["edition"]
            if edition != ("legacy" if run.startswith(LEGACY) else "corrected"):
                raise SystemExit("%s used the edition %s" % (run, edition))
        console = {run: r["console"] for run, r in runs.items()}
        console["range_study"] = printed.stdout.rstrip()
        console["check_masses"] = command(["check_masses.py", "first"], work).stdout.rstrip()
        summary = json.loads((work / "misspelled/run_summary.json").read_text(encoding="utf-8"))
        if len(summary["warnings"]) != 1 or "wing.aspectratio" not in console["misspelled"].splitlines()[0]:
            raise SystemExit("the misspelled input has the warnings %s" % summary["warnings"])
        console["payload_range"] = (work / "first/PRpoints.csv").read_text(encoding="utf-8").rstrip()
        console["aspect_ratio"] = command(["aspect_ratio_study.py"], work).stdout.rstrip()
        console.update(python_page(site, work))
        console["export"] = command(["-m", "aerotess", "export", "first"], work).stdout.rstrip()
        study = (work / "range_study.csv").read_text(encoding="utf-8")
        after_step = results(work / "range_study/5600")
        shutil.copy(work / "range_study.png", src / "_static/range_study.png")
        shutil.copy(examples / "first_aircraft.xml", downloads)
        for logo, name in (("AeroTESS_principal.svg", "logo-light.svg"), ("AeroTESS_principal_fondo_oscuro.svg", "logo-dark.svg"),
                           ("AeroTESS_icono.svg", "favicon.svg")):
            shutil.copy(logos / logo, src / "_static" / name)
        for run, name in (("case_a", "case_a.xml"), ("dc07", "high_wing_strut.xml"), ("dc08", "t_tail.xml")):
            shutil.copy(work / (run + ".xml"), downloads / name)

        # 2. the viewer pages and the parameter browser
        view = importlib.import_module("aerotess.view")
        names = json.loads((src / "_ext/viewer_pages.json").read_text(encoding="utf-8"))
        for run, page in names.items():
            html = view.build_page(work / run, title=page["title"], note=page["note"])
            (src / "_static/viewer" / (run + ".html")).write_text(html, encoding="utf-8", newline="\n")
        for name in ("params.css", "params.js"):
            shutil.copy(src / "_ext" / name, src / "_static" / name)

        # 3. the values for the pages
        day = release_date()
        data = {"version": VERSION, "date": "%d %s" % (day.day, day.strftime("%B %Y")), "year": str(day.year), "runs": {k: r["results"] for k, r in runs.items()}, "calc": derived(runs, study, after_step),
                "console": console, "study": study}
        (generated / "values.json").write_text(json.dumps(data, indent=1, sort_keys=True), encoding="utf-8")

        # 4. Sphinx
        command(["-m", "sphinx", "-b", "html", "-W", "--keep-going", "-q", "-d", str(tmp / "doctrees"), str(src), str(tmp / "html")], work)
        html = tmp / "html"
        for name in (".buildinfo", ".buildinfo.bak", "objects.inv"):
            (html / name).unlink(missing_ok=True)
        for p in html.rglob("*.map"):                                       # source maps of the theme: not needed
            p.unlink()
        (html / ".nojekyll").touch()
        if a.keep_runs:
            shutil.copytree(work, a.keep_runs, ignore=shutil.ignore_patterns(".mpl"))
            shutil.copy(generated / "values.json", a.keep_runs)
            shutil.copy(generated / "used.json", a.keep_runs)
            shutil.copy(generated / "parameters.json", a.keep_runs)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(html, a.out)
    n = [p for p in a.out.rglob("*") if p.is_file()]
    print("%s: %d files, %.1f MB" % (a.out, len(n), sum(p.stat().st_size for p in n) / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(main())
