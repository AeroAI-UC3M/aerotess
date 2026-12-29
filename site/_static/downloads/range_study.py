"""Range study with AeroTESS: the same aircraft for one design range after another.

Needs first_aircraft.xml and check_masses.py in the same folder, and matplotlib.
Writes the folder range_study with one run per range, range_study.csv and range_study.png.
"""
import csv
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import matplotlib

matplotlib.use("Agg")                       # draw into a file, without a window
import matplotlib.pyplot as plt

from check_masses import read_results

RANGES_KM = [2000, 2500, 3000, 3500, 4000, 4500, 5000, 5500, 5600, 6000, 6500, 7000, 7500, 8000]
NAMES = {"aircraft.mTOM": "take-off mass", "aircraft.oEM": "operating empty mass", "fuel.mFM": "mission fuel"}
COLOURS = ["#2a44b8", "#ec6a1e", "#0f8f7a"]
FOLDER = Path("range_study")


def run(range_km):
    """Write the input for one range, run it, return its masses (None if it does not converge)."""
    base = Path("first_aircraft.xml").read_text(encoding="utf-8")
    text = re.sub(r"(<name>desRange</name><value>)[^<]*", rf"\g<1>{range_km * 1000}", base)
    input_file = FOLDER / f"{range_km}.xml"
    input_file.write_text(text, encoding="utf-8")
    out = FOLDER / str(range_km)
    command = [sys.executable, "-m", "aerotess", "run", str(input_file), "--out", str(out), "--quiet"]
    if subprocess.run(command).returncode != 0:
        return None
    results = read_results(out)
    return [results[name] for name in NAMES]


if __name__ == "__main__":
    if FOLDER.exists():
        sys.exit("The folder range_study exists already: delete it or rename it first.")
    FOLDER.mkdir()
    with ThreadPoolExecutor(4) as pool:      # four runs at the same time
        rows = [(km, masses) for km, masses in zip(RANGES_KM, pool.map(run, RANGES_KM)) if masses]

    with open("range_study.csv", "w", newline="", encoding="utf-8") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(["range_km"] + [name + "_kg" for name in NAMES])
        table.writerows([km] + [round(m) for m in masses] for km, masses in rows)

    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    kilometres = [km for km, masses in rows]
    for i, (label, colour) in enumerate(zip(NAMES.values(), COLOURS)):
        tonnes = [masses[i] / 1000 for km, masses in rows]
        ax.plot(kilometres, tonnes, "o-", color=colour, linewidth=2, markersize=6, markeredgecolor="white")
        ax.annotate(label, (kilometres[-1], tonnes[-1]), xytext=(10, 0), textcoords="offset points", va="center")
    ax.axvline(5550, color="#666666", linewidth=1.5, linestyle=(0, (6, 4)), zorder=0)
    ax.annotate("5 550 km", (5550, 0), xycoords=("data", "axes fraction"), xytext=(5, 6),
                textcoords="offset points", color="#444444")
    ax.set(xlabel="design range, km", ylabel="mass, t", ylim=(0, None), xlim=(1800, 9900))
    ax.set_xticks(range(2000, 8001, 1000))
    ax.grid(axis="y", color="#e4e4e4", linewidth=1)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig("range_study.png", dpi=150)
    print(f"{len(rows)} of {len(RANGES_KM)} designs converged; see range_study.csv and range_study.png")
