"""Compare the equations printed on the page "Model: aerodynamics" with results of the program.

    python check_model_aerodynamics.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
Not covered: designs with an imported polar, where wing.oswald and wing.cDMINoffset come from that polar.
"""
import re
import sys
from math import cos, exp, log10, pi, radians, sqrt

G, TOL = 9.81, 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def friction(d, v, part, length, k2=6.348e-6):
    """Reynolds number and the laminar and turbulent friction coefficients of one part."""
    m = v["aircraft.machCR"]
    re_ = v["atmosphere.TASCR"] * length / v["atmosphere.nyCR"]
    cut = min(re_, 38.21 * (length / 6.34e-6) ** 1.053, 44.62 * (length / k2) ** 1.053 * m ** 1.16)
    d[part + ".reynoldsNr"] = re_
    d[part + ".cfLAM"] = 1.328 / sqrt(re_)
    d[part + ".cfTURB"] = 0.455 / (log10(cut) ** 2.58 * (1 + 0.144 * m ** 2) ** 0.65)


def drag_area(v, part):
    cf = 0.1 * v[part + ".cfLAM"] + 0.9 * v[part + ".cfTURB"]
    return cf * v[part + ".formFactor"] * v[part + ".wetArea"]


def expected(v):
    d = {}
    s, ar, lam = v["wing.refArea"], v["wing.aspectRatio"], v["wing.taperRatio"]
    tc, phi, m = v["wing.tcAVG"], radians(v["wing.phi25"]), v["aircraft.machCR"]
    w, n = v["aircraft.mTOM"], v["engine.nEngine"]
    # cruise air
    h = v["atmosphere.hCR"]
    if h < 11000:
        t = 288.15 - 0.0065 * h
        rho = 1.225 * (t / 288.15) ** (G / (287.05 * 0.0065) - 1)
    else:                                                       # up to 20000 m
        t = 216.65
        rho = 0.3637 * exp(-G * (h - 11000) / (287.05 * t))
    d["atmosphere.TCR"], d["atmosphere.rhoCR"] = t, rho
    d["atmosphere.TASCR"] = m * sqrt(1.4 * 287.05 * t)
    d["atmosphere.nyCR"] = 1.458e-6 * t ** 1.5 / (t + 110.4) / rho
    # lift
    e_wing = cos(0.422 + 0.154 * radians(v["wing.twist"]) - 0.0126 * ar - 0.53 * lam
                 - 0.199 * ar * v["wing.etaKink"] * phi)
    d["wing.oswald"] = e_wing
    mz_fuel = v["aircraft.oEM"] + v["payload.mPayload"] + v["fuel.mFM"]
    q = 0.5 * v["atmosphere.rhoCR"] * v["atmosphere.TASCR"] ** 2
    d["aircraft.cLCR"] = (0.96 * mz_fuel - v["fuel.mFuelCLIMB"] - 0.5 * v["fuel.mFuelCR"]) * G / (q * s)
    d["wing.cLMAX"] = (0.997 - 0.117 * lam) * (v["wingrootairfoil.clMAX"] + v["wingtipairfoil.clMAX"]) / 2 * cos(phi)
    d["aircraft.cLMAX"] = v["wing.cLMAX"] / 1.075
    d["aircraft.cLTO"] = v["aircraft.cLMAX"] + v["flap.dCLmaxTO"]
    d["aircraft.cLL"] = v["aircraft.cLMAX"] + v["flap.dCLmaxL"]
    d["aircraft.cLROLL"] = pi * ar * v["wing.oswald"] * 0.025 / 2
    # friction drag
    parts = ["wing", "htp", "vtp"] + (["strut"] if v["strut.refArea"] else [])
    root = {"wing": "wingrootairfoil", "strut": "strutrootairfoil", "htp": "htpairfoil", "vtp": "vtpairfoil"}
    for part in parts:
        t_c = v[part + ".tcAVG"]
        friction(d, v, part, v[part + ".cMAC"])
        d[part + ".formFactor"] = ((1 + 0.6 / v[root[part] + ".ctm"] * t_c + 100 * t_c ** 4)
                                   * 1.34 * m ** 0.18 * cos(radians(v[part + ".phi25"])) ** 0.28)
        d[part + ".wetArea"] = v[part + ".expArea"] * (1.977 + 0.52 * t_c)
        d[part + ".cD0c"] = drag_area(v, part) + (0.0005 * s if part == "strut" else 0.0)
    l, dia = v["fuselage.lfus"], v["fuselage.dfus"]
    f = l / dia
    friction(d, v, "fuselage", l, 6.34e-6)
    d["fuselage.formFactor"] = min(max(1 + 60 / f ** 3 + f / 400, 0.0), 2.0)
    d["fuselage.wetArea"] = pi * l * dia
    d["fuselage.dragArea"] = 3.83 * radians(6) ** 2.5 * pi * dia ** 2 / 4
    d["fuselage.cD0c"] = drag_area(v, "fuselage") + v["fuselage.dragArea"]
    le, de = v["engine.lEngine"], v["engine.dEngine"]
    friction(d, v, "engine", le)
    d["engine.formFactor"] = 1 + 0.35 * de / le
    d["engine.wetArea"] = pi * le * de * n
    d["engine.cD0c"] = drag_area(v, "engine")
    d["aircraft.cD0"] = sum(v[p + ".cD0c"] for p in ("wing", "htp", "vtp", "fuselage", "engine", "strut")) / s
    # wave drag
    c = cos(phi)
    d["wing.machDD"] = 0.95 / c - tc / c ** 2 - min(v["aircraft.cLCR"] / 1.075, 1.0) / (10 * c ** 3)
    d["wing.machCrit"] = v["wing.machDD"] - (0.1 / 80) ** (1 / 3)
    d["wing.cDw"] = 20 * max(m - v["wing.machCrit"], 0.0) ** 4
    # drag due to lift
    kf = 1 - 2 * (dia / v["wing.span"]) ** 2
    e = 1 / (1 / (v["wing.oswald"] * kf) + 0.38 * v["aircraft.cD0"])        # known error: pi*AR is missing
    d["aircraft.oswald"] = e if 0 <= e <= 1 else 0.9
    k = 1 / (pi * ar * v["aircraft.oswald"])
    polar = lambda cl: v["aircraft.cD0"] + cl * v["wing.cDMINoffset"] + k * cl ** 2
    d["aircraft.cDCR"] = polar(v["aircraft.cLCR"]) + v["wing.cDw"]
    d["aircraft.loDCR"] = v["aircraft.cLCR"] / v["aircraft.cDCR"]
    d["aircraft.loDLOI"] = sqrt(pi * ar * v["aircraft.oswald"] / v["aircraft.cD0"]) / 2
    # flaps, gear, failed engine
    d["flap.refArea"] = (0.4469510166 * v["wing.span"] + 0.08452485413 * s - 4.486871837) / 2
    bf = (v["flap.spanInnerFlap"] + v["flap.spanOuterFlap"]) / v["wing.span"]
    d["flap.dCDTO"] = 0.0023 * bf * 30 / v["flap.refArea"]                    # known error: divided by an area
    d["flap.dCDL"] = 0.0023 * bf * 65 / v["flap.refArea"]                     # known error: divided by an area
    c = 0.00093 if w <= 100000 else 0.00157
    d["landingGear.dCDextendedLG"] = c * v["landingGear.mLandingGear"] ** 0.73 / s    # known error: mass of the gear
    d["engine.dCDOEI"] = 0.3 * (pi * de ** 2 / 4) / s
    d["aircraft.cDTO"] = polar(v["aircraft.cLTO"]) + v["flap.dCDTO"] + v["landingGear.dCDextendedLG"]
    d["aircraft.cDL"] = polar(v["aircraft.cLL"]) + v["flap.dCDL"] + v["landingGear.dCDextendedLG"]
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
