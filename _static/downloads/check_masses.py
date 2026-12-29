"""Read the results of one AeroTESS run and check them.   python check_masses.py first"""
import sys
from pathlib import Path


def read_results(folder):
    """{name: value} from VAMPzero.m; its lines read  name=value;"""
    results = {}
    for line in Path(folder, "VAMPzero.m").read_text(encoding="latin-1").splitlines():
        name, equals, value = line.strip().rstrip(";").partition("=")
        if equals:
            try:
                results[name] = float(value)
            except ValueError:
                results[name] = value
    return results


if __name__ == "__main__":
    r = read_results(sys.argv[1])
    total = r["aircraft.oEM"] + r["payload.mPayload"] + r["fuel.mFM"]
    print(f"empty + payload + fuel   {total:10.1f} kg")
    print(f"take-off mass            {r['aircraft.mTOM']:10.1f} kg")

    thrust = r["engine.nEngine"] * r["engine.thrustTO"]
    print(f"thrust-to-weight ratio   {thrust / (r['aircraft.mTOM'] * 9.81):10.3f}")
    print(f"wing loading             {r['aircraft.mTOM'] / r['wing.refArea']:10.1f} kg/m2")
    print(f"fuel needed / tank size  {r['fuel.mFM'] / r['fuel.mFuelMAX']:10.2f}")
