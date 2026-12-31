"""Compare the equations printed on the page "Model: tails, centre of gravity and stability" with results of the program.

    python check_model_stability.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
The position of the wing is found step by step; only its condition is tested, with a margin of 0.001.
Not covered: areas, spans or aspect ratios of the tails given as input.
"""
import re
import sys
from math import atan, cos, degrees, pi, radians, sqrt, tan

TOL = 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def tank(x_root, chord, half, taper, sweep, inner, outer):
    """x position of the area centre of a tank between two span positions."""
    at = lambda y: (x_root + tan(radians(sweep)) * y, chord * (1 - y / (half / 2) * (1 - taper)))
    (xa, ca), (xb, cb) = at(inner), at(outer)
    return xa + (ca ** 2 - cb ** 2 + (xb + cb - xa) * (ca + 2 * cb)) / (3 * (ca + cb))


def loading(v):
    """Most forward and most rearward centre of gravity over all loading states."""
    rows, abreast = int(v["fuselage.nRow"]), int(v["fuselage.nPaxR"])
    seat, cargo, empty = v["payload.mSinglePax"], v["payload.mCargo"], v["aircraft.oEM"]
    limit = v["aircraft.mTOM"] - empty
    x_rows = [v["fuselage.lcockpit"] + i * v["fuselage.lcabin"] / rows for i in range(rows)]
    names = ("outerWT", "innerWT", "centerWT", "TT")
    x_tank = [v["fuel.posCoG" + n] for n in names]
    full = [v["fuel.mFuelMAX" + n] for n in names]
    base = v["aircraft.posCoGOEM"] * empty + v["fuselage.posCoG"] * cargo
    cabins, people = [[0.0] * rows], [0.0] * rows
    for turn in range((abreast + 1) // 2):
        for i in range(rows):
            people = people[:]
            people[i] += 2.0 if turn < abreast // 2 else 1.0
            cabins.append(people)
    result = {1: [], -1: []}
    for side in result:
        for people in cabins:
            cabin = [p * seat for p in people[::side]]
            for filled in range(5):
                for order in ((0, 1, 2, 3), (3, 2, 1, 0)):
                    fuel = [m if i < filled else 0.0 for i, m in enumerate(full)]
                    for i in order:
                        excess = sum(cabin) + sum(fuel) - limit
                        if excess <= 0:
                            break
                        fuel[i] = 0.0 if excess > full[i] else fuel[i] - excess
                    moment = base + sum(m * x for m, x in zip(cabin, x_rows)) + sum(m * x for m, x in zip(fuel, x_tank))
                    result[side].append(moment / (empty + cargo + sum(cabin) + sum(fuel)))
    return min(result[1]), max(result[-1])


def expected(v):
    d = {}
    f, w, e, h, t, a, u = (lambda name, p=p: v[p + name] for p in
                           ("fuselage.", "wing.", "engine.", "htp.", "vtp.", "aircraft.", "fuel."))
    tn = lambda angle: tan(radians(angle))
    # tail volume and area
    d["htp.cHT"] = 0.3 + 0.7 * f("lfus") * f("dfus") ** 2 / (w("refArea") * w("cMAC"))
    d["vtp.cVT"] = 0.0325 + 0.3375 * f("lfus") * f("dfus") ** 2 / (w("refArea") * w("span"))
    d["htp.refArea"] = h("cHT") * w("cMAC") * w("refArea") / h("lHT")
    d["vtp.refArea"] = t("cVT") * w("span") * w("refArea") / t("lVT")
    d["htp.lHT"] = h("xMAC") + 0.25 * h("cMAC") - w("xMAC") - 0.25 * w("cMAC")
    d["vtp.lVT"] = t("xMAC") + 0.25 * t("cMAC") - w("xMAC") - 0.25 * w("cMAC")
    # shape
    ttail = h("location") != 1
    d["htp.aspectRatio"], d["vtp.aspectRatio"] = w("aspectRatio") / 2, w("aspectRatio") / 6
    d["vtp.taperRatio"], d["vtp.cRoot"] = 0.35, 2 * t("refArea") / (t("span") * 1.35)
    if ttail:
        d["htp.cRoot"] = t("cTip")
        d["htp.taperRatio"] = 2 * h("refArea") / (h("cRoot") * h("span")) - 1
        d["htp.xRoot"] = t("xRoot") + t("span") * tn(t("phiLE"))
        d["htp.zRoot"] = t("zRoot") + t("span")
    else:
        d["htp.taperRatio"], d["htp.cRoot"] = 0.3, 2 * h("refArea") / (h("span") * 1.3)
        d["htp.xRoot"], d["htp.zRoot"] = f("lfus") - h("cRoot"), f("dfus") / 4
    d["vtp.xRoot"], d["vtp.zRoot"] = f("lfus") - t("cRoot"), 0.3 * f("dfus")
    for p, g in (("htp.", h), ("vtp.", t)):
        tr = g("taperRatio")
        d[p + "phi25"] = w("phi25") + 5
        d[p + "span"], d[p + "cTip"] = sqrt(g("aspectRatio") * g("refArea")), tr * g("cRoot")
        d[p + "phiLE"] = degrees(atan(tn(g("phi25")) + (1 - tr) / (g("aspectRatio") * (1 + tr))))
        d[p + "cMAC"] = 2 / 3 * g("cRoot") * (1 + tr + tr ** 2) / (1 + tr)
        d[p + "yMAC"] = g("span") / 12 * (1 + 2 * tr) / (1 + tr)
    d["htp.xMAC"] = h("xRoot") + (tn(h("phiLE")) + tn(h("dihedral"))) * h("yMAC")
    d["vtp.xMAC"] = t("xRoot") + tn(t("phiLE")) * t("yMAC")
    # neutral point
    for p, g in (("wing.", w), ("htp.", h)):
        d[p + "cLalpha"] = 2 * pi * g("aspectRatio") / (g("aspectRatio") + 2)
    s = 1 / cos(radians(w("phi25"))) ** 2 - a("machCR") ** 2
    root, x = sqrt(4 + w("aspectRatio") ** 2 * s), h("xMAC") - w("xMAC25")
    d["htp.detadalpha"] = (4 + w("span") ** 2 * s / (8 * x ** 2)) / (2 + root)
    q = h("refArea") / w("refArea") * h("cLalpha") / w("cLalpha") * (1 - h("detadalpha"))
    d["aircraft.posNP"] = w("xMAC") + 0.5 * w("cMAC") + q / (1 + q) * h("lHT")
    # masses: positions
    d["fuselage.posCoG"] = f("xRoot") + f("lfus") * (0.47 if (e("xEngine") - f("xRoot")) / f("lfus") > 0.75 else 0.435)
    d["systems.posCoG"], d["payload.posCoG"] = f("xRoot") + 0.35 * f("lfus"), f("posCoG")
    d["engine.posCoG"] = e("xEngine") + 0.3 * e("lEngine")
    y = 0.35 * w("span") / 2
    c = w("cRoot") - y * tn(w("phiLE")) + y * tn(w("phiTE"))
    d["wing.posCoG"] = w("xMAC") + tn(w("phiLE")) * (y - w("yMAC")) + 0.565 * c
    for p, g, share, shift in (("htp.", h, 0.38, 0.0), ("vtp.", t, 0.55, 0.25 * t("cMAC") + t("yMAC") * tn(t("phiLE")))):
        y = share * g("span") / 2
        c = g("cRoot") - y * tn(g("phiLE")) + y * tn(g("phiTE"))
        d[p + "posCoG"] = g("xRoot") - shift + tn(g("phiTE")) * y + 0.42 * c
    half, body = w("span") / 2, f("dfus") / 2
    shape = (w("xRoot"), w("cRoot"), half, w("taperRatio"), w("phiLE"))
    d["fuel.posCoGcenterWT"] = tank(*shape, 0.0, body)
    d["fuel.posCoGinnerWT"] = tank(*shape, body, 0.59 * half)
    d["fuel.posCoGouterWT"] = tank(*shape, 0.59 * half, 0.84 * half)
    d["fuel.posCoGTT"] = tank(h("xRoot"), h("cRoot"), h("span") / 2, h("taperRatio"), h("phiLE"), 0.0, h("span") / 2)
    parts = [("fuselage.mFuselage", f("posCoG")), ("aircraft.oIM", f("posCoG")), ("systems.mSystems", v["systems.posCoG"]),
             ("wing.mWing", w("posCoG")), ("htp.mHtp", h("posCoG")), ("vtp.mVtp", t("posCoG")), ("engine.mEngine", e("posCoG"))]
    moment = sum(v[k] * x for k, x in parts)
    gear = [("landingGear.mLandingGear", v["landingGear.xLandingGear"]), ("landingGear.mNoseGear", v["landingGear.xNoseGear"])]
    d["aircraft.posCoGOEM"] = (moment + v["pylon.mPylon"] * e("posCoG") + sum(v[k] * x for k, x in gear)) / a("oEM")
    d["aircraft.posCoG"] = ((moment + v["fuel.mFM"] * w("posCoG") + v["payload.mPayload"] * f("posCoG"))
                            / (a("mTOM") - v["pylon.mPylon"] - v["landingGear.mLandingGear"]))
    d["aircraft.posCoGMIN"], d["aircraft.posCoGMAX"] = loading(v)
    # landing gear and engine
    d["landingGear.xLandingGear"] = a("posCoGMAX") + 0.1 * w("cMAC")
    d["landingGear.yLandingGear"], d["landingGear.xNoseGear"] = 0.1844 * w("span") / 2, 1.13 * f("dfus")
    d["landingGear.zLandingGear"] = -f("dfus") / 2 - max(1.0, (f("lfus") - f("ltail") - v["landingGear.xLandingGear"]) * tn(12.5))
    if e("location") == 1:
        d["engine.yEngine"] = 0.3 * w("span") / 2
        c = w("cRoot") - (w("etaEngine") * w("span") / 2 - w("yFuselage")) * tn(w("phiLE"))
        if w("etaEngine") > w("etaKink"):
            c += (w("etaEngine") - w("etaKink")) * w("span") / 2 * tn(w("phiTE"))
        d["engine.xEngine"] = w("xRoot") + (e("yEngine") - w("yFuselage")) * tn(w("phiLE")) - 0.1 * c - 0.66 * e("lEngine")
    else:
        d["engine.yEngine"] = 0.7 * e("dEngine") + f("dfus") / 2
        d["engine.xEngine"] = f("xRoot") + f("lcockpit") + f("lcabin") - 0.66 * e("lEngine")
    return d


def wing_in_place(v):
    return 0.30 - 0.001 < (v["aircraft.posCoGMAX"] - v["wing.xMAC"]) / v["wing.cMAC"] < 0.32 + 0.001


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
        if not wing_in_place(v):
            bad.append("rear centre of gravity not between 30 and 32 % of the mean chord")
        failed += bool(bad)
        print("%s: %s, largest accepted difference %.1e" % (path, "DIFFERENT: " + "; ".join(bad) if bad else "all equal", worst))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
