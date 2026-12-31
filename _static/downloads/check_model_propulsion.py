"""Compare the equations printed on the page "Model: propulsion" with results of the program.

    python check_model_propulsion.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
Not covered: an imported engine map; a value replaced by its limit (mass flow 10, propulsive efficiency 0.9).
"""
import re
import sys
from math import exp, sqrt

G, TOL = 9.81, 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def expected(v):
    d = {}
    e = lambda name: v["engine." + name]
    n, bpr, opr, tet = e("nEngine"), e("bypassRatio"), e("OPR"), e("TET")
    # take-off thrust
    share = v["atmosphere.pAP"] / 101325 * (1 - 2 * (v["atmosphere.TAP"] - 288.15) / 288.15)
    d["engine.thrustTOISA"] = e("thrustTO") / share
    if abs(v["aircraft.twTO"] * v["aircraft.mTOM"] * G / n / e("thrustTO") - 1) < 1e-3:      # not given as a fixed value
        d["engine.thrustTO"] = v["aircraft.twTO"] * v["aircraft.mTOM"] * G / n
    # cruise thrust
    mass = 0.96 * (v["aircraft.oEM"] + v["payload.mPayload"] + v["fuel.mFM"]) - v["fuel.mFuelCLIMB"]
    d["engine.thrustCR"] = mass * G / v["aircraft.loDCR"] / n
    # cruise consumption
    t = e("thrustCR") / 1000
    d["engine.mDotEngine"] = (1.81 * t + (173 * opr - 3990) / (t - 224) + 3.74 * bpr * sqrt(t)
                              - 135 / (t - 266) - 4230 / (t - 448) - 50.2)
    speed = v["atmosphere.TASCR"]
    d["engine.etaProp"] = 2 * speed / (e("thrustCR") / e("mDotEngine") + 2 * speed)
    d["engine.etaTransm"] = (1 + bpr) / (1 + bpr / (e("etaFan") * e("etaTurb")))
    r, tau = opr ** (0.4 / 1.4), tet / v["atmosphere.TCR"]
    work = (r - 1) / e("etaCompr")
    d["engine.etaTherm"] = (e("etaTurb") * tau * (1 - 1 / r) - work) / (tau - work - 1)
    d["engine.sfcCR"] = 3600 * speed / (42.8e6 * e("etaProp") * e("etaTransm") * e("etaTherm"))
    d["engine.sfcCLIMB"], d["engine.sfcLOI"] = 0.04, 0.041
    # size
    d["engine.dEngine"] = 0.15 * sqrt(e("thrustTO") / 1000) * exp(0.04 * bpr)
    d["engine.lEngine"] = 0.49 * (e("thrustTO") / 1000) ** 0.4 * v["aircraft.machCR"] ** 0.2
    return d


def main(paths):
    failed = 0
    for path in paths:
        v = load(path)
        worst, bad = 0.0, []
        for key, value in expected(v).items():
            diff = abs(value - v[key]) / max(abs(v[key]), 1e-12) if value != v[key] else 0.0
            worst = max(worst, diff if diff <= TOL else 0.0)
            if diff > TOL:
                bad.append("%s %.4g instead of %.4g" % (key, v[key], value))
        failed += bool(bad)
        print("%s: %s, largest accepted difference %.1e" % (path, "DIFFERENT: " + "; ".join(bad) if bad else "all equal", worst))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
