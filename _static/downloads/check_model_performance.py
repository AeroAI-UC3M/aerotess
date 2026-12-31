"""Compare the equations printed on the page "Model: performance and field lengths" with results of the program.

    python check_model_performance.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
The result file does not say which values were given. A field length that does not follow from its own equation is therefore
taken as an input, and the equations that use it in this case must then hold.
Not covered: a mission calculated from a given fuel mass; wing area and landing field length both given.
"""
import re
import sys
from math import exp, pi, radians, sqrt, tan

G, R, TOL = 9.81, 287.05, 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def take_off(v, rho, thrust):
    """Take-off field length: search over the decision speed V1."""
    mass, area, n = v["aircraft.mTOM"], v["wing.refArea"], v["engine.nEngine"]
    lift, k = v["aircraft.cLTO"], pi * v["aircraft.oswald"] * v["wing.aspectRatio"]
    base = v["aircraft.cD0"] + v["landingGear.dCDextendedLG"] + v["flap.dCDTO"]
    failed, one_out, q = v["engine.dCDOEI"], (n - 1) / n, 0.05 * rho * area
    vs = sqrt(2 * mass * G / (rho * lift * area))
    v2 = 1.2 * vs

    def acceleration(speed, factor, engines, extra):
        cl = lift / factor ** 2
        cd = base + extra + cl ** 2 / k
        force = engines * thrust * (1 - 0.0015 * speed)
        return (force - 0.03 * (mass * G - cl * q * speed ** 2) - cd * q * speed ** 2) / mass

    c2 = lift / 1.2 ** 2
    gradient = one_out * thrust * (1 - 0.0015 * v2) / (mass * G) - (base + failed + c2 ** 2 / k) / c2
    a0, a2 = (thrust - 0.03 * mass * G) / mass, acceleration(v2, 1.2, one_out, failed)
    v1, steps, length, gap = vs, 0, 0.0, 51.0
    while abs(gap) > 1 and steps < 100 and v1 < 1.2 * vs:
        a1, a1f = acceleration(v1, 1.1, 1, 0), acceleration(v1, 1.1, one_out, failed)
        s1 = v1 ** 2 / (2 * (0.3 * a0 + 0.7 * a1))
        vb = v1 + 4 * a1f
        s2 = (vb ** 2 - v1 ** 2) / (2 * a1f)
        s3 = vb ** 2 / (2 * 0.35 * G)
        s4 = (v2 ** 2 - v1 ** 2) / (2 * (0.3 * a1f + 0.7 * a2))
        s5 = 10.668 / gradient
        length, gap = s1 + s2 + s3, s2 + s3 - s4 - s5
        v1, steps = v1 + 0.5, steps + 1
    return length


def expected(v):
    d = {}
    a, w, e, s = (lambda name, p=p: v[p + name] for p in ("aircraft.", "wing.", "engine.", "atmosphere."))
    close = lambda x, y: abs(x - y) <= TOL * abs(y)
    # air at the airport and in cruise
    h, dt = s("hAP"), s("deltaT")
    d["atmosphere.TAP"] = 288.15 - 0.0065 * h + dt
    d["atmosphere.rhoAP"] = 1.225 * (1 - 0.0065 * h / 288.15) ** (G / (R * 0.0065) - 1) / (1 + dt / 288.15)
    d["atmosphere.pAP"] = s("rhoAP") * R * s("TAP")
    h = s("hCR")
    if h < 11000:
        d["atmosphere.TCR"] = 288.15 - 0.0065 * h
        d["atmosphere.rhoCR"] = 1.225 * (1 - 0.0065 * h / 288.15) ** (G / (R * 0.0065) - 1)
    else:
        d["atmosphere.TCR"] = 216.65
        d["atmosphere.rhoCR"] = 0.3637 * exp(-G * (h - 11000) / (R * 216.65))
    d["atmosphere.TASCR"] = a("machCR") * sqrt(1.4 * R * s("TCR"))
    d["atmosphere.qCR"] = 0.5 * s("rhoCR") * s("TASCR") ** 2
    # landing
    speed = 3.6 * 1.3 * sqrt(2 * a("wsL") * G / (s("rhoAP") * a("cLL")))
    length = 0.3048 * 0.3 * (0.539956803 * speed) ** 2
    if close(length, a("sLFL")):
        d["aircraft.vAPPR"] = speed
        d["aircraft.wsTO"] = a("mTOM") / w("refArea")
        d["aircraft.wsL"] = a("wsTO") * a("mLM") / a("mTOM")
    else:
        d["aircraft.wsL"] = (sqrt(a("sLFL") / 0.345569) / 1.3) ** 2 * a("cLL") * s("rhoAP") / (2 * G)
        d["aircraft.wsTO"] = a("wsL") * a("mTOM") / a("mLM")
    d["aircraft.wsMAX"] = max(a("wsL"), a("wsTO"))
    # thrust-to-weight ratio
    n, drag = e("nEngine"), a("cD0") + v["flap.dCDTO"] + e("dCDOEI")
    for name, factor, gear, slope in (("twFAR25121a", 1.1, v["landingGear.dCDextendedLG"], {2: 1e-5, 3: 0.003, 4: 0.005}),
                                      ("twFAR25121b", 1.2, 0.0, {2: 0.024, 3: 0.027, 4: 0.03})):
        cl = a("cLTO") / factor ** 2
        d["aircraft." + name] = n / (n - 1) * ((drag + gear) / cl + cl / (pi * w("aspectRatio") * a("oswald")) + slope[int(n)])
    d["aircraft.twTOP25"] = 2.34 * a("wsTO") * 101325 / (s("pAP") * a("cLTO") * a("sTOFL"))
    needed = [round(a("twFAR25121a"), 3), round(a("twFAR25121b"), 3)]
    if not close(take_off(v, s("rhoAP"), n * e("thrustTO")), a("sTOFL")):
        needed.append(round(a("twTOP25"), 3))
    d["aircraft.twTO"] = max(needed)
    # take-off field length on a standard day at sea level
    d["aircraft.sTOFLISA"] = take_off(v, 1.225, n * e("thrustTOISA"))
    # mission
    low = s("sigmaFL15")
    for name, top, height, angle, ias in (("CLIMB", s("sigmaCR"), s("hCR"), a("gammaCLIMB"), a("IASCLIMB")),
                                          ("DESCENT", s("sigmaCR"), s("hCR"), a("gammaDESCENT"), a("IASDESCENT")),
                                          ("CLIMBAlternate", s("sigmaFL160"), 4876.8, a("gammaCLIMB"), a("IASCLIMB"))):
        mean = ias * top + ias * low / 2
        d["aircraft.time" + name] = (height - 457.2) / tan(radians(angle)) / mean
        if name != "CLIMBAlternate":
            d["aircraft.dist" + name] = a("time" + name) * mean
    d["aircraft.distCR"] = a("desRange") - a("distCLIMB") - a("distDESCENT")
    d["aircraft.timeCR"] = a("distCR") / s("TASCR")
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
                bad.append("%s %.6g instead of %.6g" % (key, v[key], value))
        failed += bool(bad)
        print("%s: %s, largest accepted difference %.1e" % (path, "DIFFERENT: " + "; ".join(bad) if bad else "all equal", worst))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
