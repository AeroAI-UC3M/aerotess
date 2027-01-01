# Output

A run writes its results into the folder that you give after `--out`. The files appear together at the end, when the run has finished.

## The files

| file | content |
|---|---|
| `aerotess.m` | **all the results**, one per line: `wing.span=…;`. It is plain text and follows the MATLAB syntax. In the edition `corrected`, the line `tool.edition` names the edition |
| `statuses.csv` | for each quantity, where its value comes from: `fix` (kept: your inputs, and a few values that the program sets itself), `calc` (computed) or `init` (a start value that was not computed). `occurrence` counts the quantities that have the same name |
| `PRpoints.csv` | the four corners of the payload-range diagram, ranges in km and payloads in kg |
| `toolOutput_cpacs3.xml` | the aircraft in the format CPACS 3.5.1: geometry, engines and masses |
| `cpacs3_repairs.json` | what the conversion to CPACS added, changed or left out |
| `run_summary.json` | how the run went: version, edition, input, how each input was read, the warnings, number of iterations |
| `aerotess.log`, `aerotess_console.log` | the messages of the calculation. You seldom need them |
| `ResultOnError.m` | only when the design does not converge. **Its numbers have no meaning** |
| `export/` | only after the command `aerotess export`: the shape for [other programs](export.md), `aircraft.step`, `aircraft.vspscript`, `aircraft.stl`, `aircraft.bdf`, `aircraft.inp` and `aircraft.geo` |

What each quantity means, and its unit, is in the [parameter browser](parameters.md).

## Read the results in a program

In Python, in the environment of AeroTESS:

```python
import aerotess

results = aerotess.Results("first")
print(results["aircraft.mTOM"])
```

[Use AeroTESS from Python](python.md) shows more. In another Python, a few lines are enough:

```python
from pathlib import Path

results = {}
for line in Path("first/aerotess.m").read_text(encoding="latin-1").splitlines():
    name, equals, value = line.strip().rstrip(";").partition("=")
    if equals:
        results[name] = value

print(float(results["aircraft.mTOM"]))
```

Each line is also a MATLAB assignment: `aircraft.mTOM=…;` fills the field `mTOM` of the structure `aircraft`.

## The payload-range diagram

It shows how much payload the finished aircraft can carry over which distance. For the aircraft of the tutorial, `PRpoints.csv` gives:

```text
@{console:payload_range}
```

1. **Range 0**, full payload.
2. **Point A**: full payload, and fuel up to the maximum take-off mass (or until the tanks are full).
3. **Point B**: full tanks. The payload is what the maximum take-off mass still allows.
4. **Point C**: full tanks, no payload. This is the ferry range.

"Full payload" is the payload of your input, not a structural limit. Point A is not exactly your design range, because the program computes these points in a second step, with the masses
frozen.

**If the mission fuel does not fit in the tanks**, a warning says that the diagram is *cut to the tanks*. The points A, B and C then hold only the fuel that fits. Point A lies before your design range, and point B carries
more payload than your design. These three points do not belong to your design: give the wing more area, or the tanks more volume with `fuel.mFuelMAX`, and run it again.

If only this second step fails, you still get the design: the run ends with status 0 and a warning, and without `PRpoints.csv`. `run_summary.json` says what failed.

## How a run ends

A program can read the *exit status* of a run, a number that each command returns.

| exit status | meaning | what is written |
|---:|---|---|
| 0 | converged | all the results |
| 2 | the input was refused, or a file or a package is missing | nothing |
| 3 | the design did not converge ([what to do](tutorial.md#when-a-design-does-not-converge)) | `ResultOnError.m`, `run_summary.json` and the logs |
| 4 | a number became too large to compute with | `run_summary.json` and the logs |
| 5 | an error in the calculation or in the CPACS export | nothing; the line names a log file |
| 130 | you stopped it with Ctrl-C | nothing |

**Status 0 means that the numbers stopped changing, not that the design is good.** [Check it](tutorial.md#check-the-result) every time.

To start AeroTESS from a Python script, use [its interface](python.md). From another language, call the command once for each design. Several runs can work at the same time, each with its own output folder. The
[range study](tutorial.md#study-the-range) of the tutorial shows how.

## What the CPACS file contains

- the outer shape of the fuselage, the wing, the two tails and, if there is one, the strut;
- the engine positions, with length and diameter, and the engine pylons;
- flaps, slats and ailerons;
- the masses and the centre of gravity;
- the number of seats and the cruise Mach number.

It leaves out what the calculation does not provide in the form that CPACS 3.5.1 requires: the inner structure and the fuel tanks, the spoilers, the landing gear and the
aerodynamic tables. `cpacs3_repairs.json` lists every item. CPACS also asks for a maximum *ramp* mass, the mass at the gate. AeroTESS does not compute it, so the file repeats the take-off mass there and says so.

The wing stands where the calculation has it. This is so since version 0.4 and in the edition `corrected`; in older files, and in those of `legacy`, it stands [in another place](limitations.md#err-drawn-wing).

You can open the file with the programs in [See your aircraft](viewer.md). For programs that do not read CPACS, use [`aerotess export`](export.md).
