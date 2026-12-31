"""Compare the equations printed on the page "Model: masses and fuel" with results of the program.

    python check_model_masses.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
If the segments do not add up to the mission fuel, the take-off mass was given: then mFM = mTOM - oEM - mPayload
is checked and the cruise fuel is not compared (without a range it is not defined).
"""
import re
import sys
from math import cos, exp, log, pi, radians, sin, sqrt

G, TOL = 9.81, 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def segment(v, ends, gamma, sfc, time, clip=False):
    """Mean thrust of the two ends (mass, speed, density) times time and consumption."""
    s, ar, total = v["wing.refArea"], v["wing.aspectRatio"], 0.0
    for mass, speed, rho in ends:
        q = 0.5 * rho * speed ** 2
        cl = mass * G / (q * s) * cos(gamma)
        if clip and not 0.0 <= cl <= 3.0:
            cl = 0.5
        cd = v["aircraft.cD0"] + cl * v["wing.cDMINoffset"] + cl ** 2 / (pi * ar * v["aircraft.oswald"])
        total += q * s * cd + mass * sin(gamma) * G
    return time / 3600 * total / 2 * sfc


def cruise(v, mass, distance, q, speed, wave, available=float("inf")):
    s, ar, fuel = v["wing.refArea"], v["wing.aspectRatio"], 0.0
    while distance >= 0 and available > 0:
        cl = mass * G / (q * s)
        cd = wave + v["aircraft.cD0"] + cl * v["wing.cDMINoffset"] + cl ** 2 / (pi * ar * v["aircraft.oswald"])
        step = 1e4 / speed / 3600 * cd * q * s * v["engine.sfcCR"]
        mass, available, fuel, distance = mass - step, available - step, fuel + step, distance - 1e4
    return fuel


def expected(v):
    d = {}
    w, s, ar = v["aircraft.mTOM"], v["wing.refArea"], v["wing.aspectRatio"]
    tc, phi = v["wing.tcAVG"], radians(v["wing.phi25"])
    l, dia, n = v["fuselage.lfus"], v["fuselage.dfus"], v["engine.nEngine"]
    t_isa, seats = v["engine.thrustTOISA"], v["payload.paxSeats"]
    mz = v["aircraft.oEM"] + v["payload.mPayload"]
    # 2 sums and landing mass
    parts = ("wing.mWing", "strut.mStrut", "htp.mHtp", "vtp.mVtp", "fuselage.mFuselage", "landingGear.mLandingGear",
             "engine.mEngine", "pylon.mPylon", "systems.mSystems", "aircraft.oIM")
    d["aircraft.oEM"] = sum(v[k] for k in parts)
    d["aircraft.mZFW"] = mz
    d["aircraft.mTOM"] = mz + v["fuel.mFM"]
    d["aircraft.mLM"] = mz + (0.2 + 0.9 * exp(-v["aircraft.desRange"] / 1854)) * (w - mz)
    d["fuselage.mFuselage"] = v["fuselage.mStructure"] + v["fuselage.mFurn"]
    # 3 structure
    if v["strut.mStrut"]:
        eta, c, tw = v["strut.etaStrut"], v["strut.depth"], v["wing.twist"]
        d["wing.mWing"] = ((1.144e-4 * ar ** 2 * w - 76.91 * ar) / (ar * tc * eta - tw * eta - 7.698e-3 * ar)
                           + 39.35 * s + 130.2 * phi * tc * s)
        d["strut.mStrut"] = (0.02061845578 * phi * w + 87.70552679 * eta * c * sqrt(ar * s)
                             + s * eta * c * sqrt(ar * s) - 21790.78072 * phi * tc * eta)
    else:
        f = (353.9 * ar * (w / s) ** 0.1699 * cos(2.178 * tc * log(ar))
             / (cos(phi) * exp(1.96e-7 * phi * ar ** 3.452 / tc ** 2.918)))
        d["wing.mWing"] = 0.0123 * f * s - 0.42 * f
    k = 1.0 if v["engine.location"] else 1.2 ** 0.367
    r = l / dia
    d["fuselage.mStructure"] = 12.7 * (l * dia) ** 1.2982 * (1 - (-0.008 * r ** 2 + 0.1664 * r - 0.8501)) * k
    if v["htp.location"]:
        th = v["htp.tcAVG"]
        d["htp.mHtp"] = 12.908 * v["htp.refArea"] ** 1.1868 * (1 + (0.1 - th) / th)
        d["vtp.mVtp"] = 25.056 * v["vtp.refArea"] ** 1.0033
    else:
        d["htp.mHtp"] = 0.0                                     # known error: the result is lost
        d["vtp.mVtp"] = 6.8662 * v["vtp.refArea"] ** 1.3649
    kw = 1.0 if v["wing.location"] else 1.08                    # known error: factors exchanged
    d["landingGear.mLandingGear"] = kw * (18.1 + 0.131 * w ** 0.75 + 0.019 * w + 2.23e-5 * w ** 1.5)
    d["landingGear.mNoseGear"] = kw * (9.1 + 0.082 * w ** 0.75 + 2.97e-6 * w ** 1.5)
    if v["engine.location"]:
        d["pylon.mPylon"] = n * 0.2648 * t_isa ** 0.6517
    else:
        d["pylon.mPylon"] = n * v["engine.mEngine"] * 0.066 * 0.7 * v["engine.dEngine"]
    # 4 engines, systems, cabin
    d["engine.mEngine"] = n * 0.2953 * t_isa ** 0.8063
    d["systems.mSystems"] = 42.059 * (l * dia) ** 0.9414
    d["fuselage.mFurn"] = 200 + 3.35 * (l * dia) ** 1.3368
    d["aircraft.oIM"] = 32.907 * seats ** 1.021 if v["fuselage.nClasses"] <= 2 else 35.782 * seats ** 1.1141
    # 5 fuel
    fuel = lambda name: v["fuel.mFuel" + name]
    mf, gamma = v["fuel.mFM"], radians(v["aircraft.gammaCLIMB"])
    s15, s160 = v["atmosphere.sigmaFL15"], v["atmosphere.sigmaFL160"]
    r15, r160, rcr = v["atmosphere.rhoFL15"], v["atmosphere.rhoFL160"], v["atmosphere.rhoCR"]
    ias, vcr = v["aircraft.IASCLIMB"], v["atmosphere.TASCR"]
    d["fuel.mFuelTO"] = 120 / 3600 * v["engine.thrustTO"] * v["engine.sfcCR"]
    m = mz + mf - fuel("TO")
    d["fuel.mFuelCLIMB"] = segment(v, ((m, ias * s15, r15), (m - fuel("CLIMB"), vcr, rcr)), gamma,
                                   v["engine.sfcCLIMB"], v["aircraft.timeCLIMB"], clip=True)
    d["fuel.mFuelCR"] = cruise(v, m - fuel("CLIMB"), v["aircraft.distCR"], v["atmosphere.qCR"], vcr, v["wing.cDw"])
    left = mf - fuel("TO") - fuel("CLIMB") - fuel("CR") - fuel("DESCENT")
    m = max(mz + left, mz)
    d["fuel.mFuelDESCENT"] = segment(v, ((m, v["aircraft.IASDESCENT"] * s15, r15), (m + fuel("DESCENT"), vcr, rcr)),
                                     0.0, v["engine.sfcLOI"], v["aircraft.timeDESCENT"])
    d["fuel.mFuelCLIMBAlternate"] = segment(
        v, ((m, ias * s15, r15), (max(m - fuel("CLIMBAlternate"), mz), ias * s160, r160)), gamma,
        v["engine.sfcCLIMB"], v["aircraft.timeCLIMBAlternate"])
    q160 = v["atmosphere.qFL160"]
    left -= fuel("CLIMBAlternate")
    d["fuel.mFuelALT"] = cruise(v, mz + left, 370000.0, q160, v["atmosphere.TASFL160"], 0.0, left)
    cl = (mz + fuel("LOI")) * G / (q160 * s)
    cd = v["aircraft.cD0"] + cl * v["wing.cDMINoffset"] + cl ** 2 / (pi * ar * v["aircraft.oswald"])
    d["fuel.mFuelLOI"] = mz * (exp(1800 * 0.04 / 3600 * G / (cl / cd)) - 1)
    d["fuel.mFuelRES"] = fuel("CLIMBAlternate") + fuel("ALT") + fuel("LOI")
    d["fuel.mFM"] = fuel("TO") + fuel("CLIMB") + fuel("CR") + fuel("DESCENT") + fuel("RES")
    if abs(d["fuel.mFM"] - mf) > TOL * mf:
        d["fuel.mFM"] = w - mz
        del d["fuel.mFuelCR"]
    lam, tr, tt = v["wing.taperRatio"], v["wingrootairfoil.tc"], v["wingtipairfoil.tc"]
    d["fuel.mFuelMAX"] = (775 * 2 / 3 * v["wing.span"] / 2 * 0.32 * v["wing.cRoot"] ** 2 * tr
                          * (1 + lam ** 2 * tt / tr + lam * sqrt(tt / tr)))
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
