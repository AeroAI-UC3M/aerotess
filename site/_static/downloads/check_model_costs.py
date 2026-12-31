"""Compare the equations printed on the page "Model: operating costs" with results of the program.

    python check_model_costs.py legacy_results/aerotess.m [...]

The page describes the edition legacy: make the result with `aerotess run design.xml --out legacy_results --edition legacy`.

Standard library only. Exit status 1 if any equation differs by more than TOL (relative). A quantity that the input fixes is reported
as different: its value does not come from the equation.
"""
import re
import sys
from math import ceil, sqrt

TOL = 2e-5


def load(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if re.search(r"^tool\.edition='corrected'", text, re.M):
        raise SystemExit("%s: this result is of the edition corrected. The page describes the edition legacy: run the design with "
                         "--edition legacy" % path)
    return {k: float(v) for k, v in re.findall(r"^([\w.]+)=([-+0-9.eE]+);", text, re.M)}


def expected(v):
    d = {}
    a = lambda name: v["aircraft." + name]
    n, engines, seats = v["engine.nEngine"], v["engine.mEngine"], v["payload.paxSeats"]
    empty, take_off, fuel, load_ = a("oEM"), a("mTOM"), v["fuel.mFM"], v["payload.mPayload"]
    km, hours = a("desRange") / 1000, a("tFlight")
    put = lambda name, value: d.__setitem__("aircraft." + name, value)
    # times and flights per year
    put("tFlight", (a("timeCLIMB") + a("timeCR") + a("timeDESCENT")) / 3600)
    put("tBlock", hours + 0.35)
    put("flightCycles", (8760 - 2748.8) / (hours + 1.83))
    # fixed costs
    put("aFactor", 0.05 * (1 - 0.1 / 1.05 ** 14) / (1 - 1 / 1.05 ** 14))
    share = engines * n
    put("costCap", (1150 * (empty - share) + 2500 * share) * (a("aFactor") + 0.005) / (hours * a("flightCycles")))
    put("costCrew", 5 * (60000 * ceil(seats / 50) + 300000) / (hours * a("flightCycles")))
    put("C1", a("costCap") + a("costCrew"))
    # costs of the flight
    put("priceFuel", 1.94 / 3.78541 * 0.804)
    put("USDexchangeEURO", 0.716)
    put("costFuel", 0.716 * a("priceFuel") * fuel / hours)
    put("costLanding", 0.01 * take_off / hours)
    put("costGround", 0.1 * load_ / hours)
    put("costNavigation", km * sqrt(take_off / 50000) / hours)
    labour = lambda mass: 150 * ((0.655 + 0.01 * mass) * hours + 0.254 + 0.01 * mass)
    engine = lambda tonnes: n * (1.5 * tonnes + 30.5 * hours + 10.6)
    t = empty / 1000
    put("costMaintenance", (t * (0.21 * hours + 13.7) + 57.7 + labour(t) + engine(0.0001019 * v["engine.thrustTOISA"])) / hours)
    put("C2", a("costFuel") + a("costLanding") + a("costGround") + a("costNavigation") + a("costMaintenance"))
    put("DOC", a("C1") + a("C2"))
    # second account
    put("utilization", (8760 - 2750) / (1 + 1.83 / hours))
    flights = a("utilization") / a("tBlock")
    put("priceAircraft", 1370 * empty)
    put("costDepreciation", a("priceAircraft") * 0.06 * (1 - 0.1 / 1.1 ** 14) / (1 - 1 / 1.1 ** 14) / hours / flights)
    put("costInsurance", 0.01 * a("priceAircraft") / hours / flights)
    put("costInterest", 0.0)
    put("COO", a("costDepreciation") + a("costInsurance") + a("costInterest"))
    europe = 17596411 * 1.08 / (64418742 * 1.096)
    put("costEmissionTrade", (1 - 0.82 / 117.5) * 20 * europe * 3.15 * fuel / 1000 / hours)
    put("COC", a("costCrew") + a("costFuel") + a("costNavigation") + a("costLanding") + a("costGround")
        + a("costMaintenance") + a("costEmissionTrade"))
    put("costAircraftMaintenance", (t * (0.21 * hours + 13.7) + 57.5 + labour(t)) / hours)
    put("costEngineMaintenance", engine(v["engine.thrustTO"] / 9810) / hours)
    put("nPilot", 4 if a("tBlock") >= 12 else 2)
    put("nCabinCrew", int(seats / 50) + 1 if seats > 19 else 0)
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
