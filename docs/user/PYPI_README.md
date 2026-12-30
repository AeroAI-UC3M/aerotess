![AeroTESS](https://raw.githubusercontent.com/AeroAI-UC3M/aerotess/main/assets/logo/AeroTESS_pypi.png)

# AeroTESS

**Aeronautical Tool for Engineering Sizing and Synthesis**

AeroTESS sizes conventional transport aircraft at the conceptual level, from the command line. From a few requirements
(range, payload, cruise speed, field length, wing shape, engine) it computes masses, geometry, drag, thrust,
performance and operating cost, iterates until the design closes, and writes the result as text and as a CPACS 3.5.1
file. It is made for teaching and research.

- **Documentation:** <https://aeroai-uc3m.github.io/aerotess/> (tutorial also in Spanish)
- **Source and examples:** <https://github.com/AeroAI-UC3M/aerotess>

The models are those of an older program (see Acknowledgements), converted to Python 3 and otherwise unchanged,
**including their errors**. On the reference build, AeroTESS reproduces the original Python 2.7 program within a relative
tolerance of 1e-10 for the documented benchmark cases (not bit for bit).

## Read this before you use a result

AeroTESS reproduces a historical set of models. It is suitable for learning a sizing method and for comparing
alternatives. It is **not validated against real aircraft** and must not be used for
real design decisions. Known errors of the model, all still present:

- The Oswald factor lacks a term, so the cruise lift-to-drag ratio is too high and the fuel too low. In the example
  case, the correct formula lowers the lift-to-drag ratio by 7 % and raises the fuel by 10 %.
- The mean aerodynamic chord is placed at half its lateral position: the wing is too far aft and the tails are too large.
- True airspeed in climb and descent, the nose-gear mass, take-off fuel, flap drag, landing-gear drag, the neutral
  point, the fuel price and the engine capital cost are also computed wrongly.
- The errors partly cancel in the total mass. A plausible take-off mass does not show that the rest is right.
- The fuel consumption in cruise is about 20 % too high; the low consumption in climb and the missing contingency fuel
  hide a part of it.
- A technology `factor` is applied twice to calculated values, and a missing `engine.bypassRatio` or cruise Mach number
  is replaced without a warning.

The [limitations](https://aeroai-uc3m.github.io/aerotess/limitations.html) page has the full list.

**Comparison with real aircraft.** This version, with its known errors, was run for 23 airliners of Airbus and Boeing. The result is
an indication, not a validation. With the engine thrust computed by the program, fewer than half of the designs converged. The
computed thrust is the weakest result: for most of the aircraft it is clearly higher than the real one. The table is on the
[limitations](https://aeroai-uc3m.github.io/aerotess/limitations.html) page.

Give the real thrust if you know it (`engine.thrustTOISA` and `engine.thrustTO`). A run that does not converge is common, and the
input is not necessarily wrong.

## Install

Python 3.12 to 3.14 (3.13 recommended) on Windows, macOS or Linux, in a virtual environment:

```sh
python -m pip install aerotess
aerotess --version
aerotess selftest
```

`aerotess selftest` is the installation check: it runs the packaged cases and compares the results with packaged
references. It ends with `-> PASS` and exit status 0 when the installation is correct (1–3 minutes;
`aerotess selftest --cases A,DC01` takes less than a minute). On the reference build (Apple-silicon Mac) the results
are byte-identical to the references; on every other computer the numbers are compared within the tolerance policy
`platform_v2`, and the summary line says `decided by tier 2`, which is expected. If the `aerotess` command is not
found, use `python -m aerotess` (Windows: `py -m aerotess`).

To update an older version: `python -m pip install --upgrade aerotess`.

## Run

```sh
aerotess run path/to/toolInput.xml --out results
aerotess view results
```

The second command shows the aircraft in the browser: 3D shape, three-view drawing, main results and payload-range diagram.

The input is a CPACS file with a `/cpacs/toolspecific/aerotess` block. Input files of version 0.1, with the block `vampZero`, still work; the program prints one line with the new name.
A minimal input:

```xml
<cpacs><toolspecific><aerotess><components>
  <component><name>aircraft</name><disciplines><discipline><name>Performance</name><parameters>
    <parameter><name>desRange</name><value>4100000</value></parameter>
    <parameter><name>sTOFL</name><value>2400</value></parameter>
    <parameter><name>machCR</name><value>0.785</value></parameter>
    <parameter><name>altCR</name><value>11000</value></parameter>
  </parameters></discipline></disciplines></component>
  <component><name>payload</name><disciplines><discipline><name>Mass</name><parameters>
    <parameter><name>paxSeats</name><value>175</value></parameter>
  </parameters></discipline></disciplines></component>
  <component><name>wing</name><disciplines><discipline><name>Geometry</name><parameters>
    <parameter><name>refArea</name><value>125</value></parameter>
    <parameter><name>aspectRatio</name><value>9.5</value></parameter>
    <parameter><name>phi25</name><value>25</value></parameter>
  </parameters></discipline></disciplines></component>
  <component><name>engine</name><disciplines><discipline><name>Propulsion</name><parameters>
    <parameter><name>nEngine</name><value>2</value></parameter>
    <parameter><name>bypassRatio</name><value>5.5</value></parameter>
  </parameters></discipline></disciplines></component>
</components></aerotess></toolspecific></cpacs>
```

Units are SI (metres, kilograms, newtons); angles are in degrees. Outputs in `results`: `aerotess.m` (all parameters),
`statuses.csv`, `PRpoints.csv`, the logs, `run_summary.json`, `toolOutput_cpacs3.xml` (CPACS 3.5.1) and
`cpacs3_repairs.json` (what the CPACS conversion added or left out). Exit status: 0 converged, 2 refused input or
file-system error, 3 not converged (`ResultOnError.m`), 4 overflow, 5 calculation or export error (one line names the
kept run log; nothing published), 130 interrupted (Ctrl-C). A warning names every input that was not used (unknown name,
value that is not a number, unknown status, wrong place in the file). `aerotess --help` lists the options.

## Use from another program

Call the command as a separate process, one per design. Processes can run in parallel, each with its own output folder;
threads cannot, because a run changes the working directory of its process. There is no stable Python interface yet.

```python
import subprocess, sys
p = subprocess.run([sys.executable, "-m", "aerotess", "run", "design.xml", "--out", "results"])
converged = p.returncode == 0
```

## What is verified where

Each release is checked on the reference build (macOS on Apple silicon) and on Windows and Linux machines with a
self-contained check kit; the release notes state what was run on which platform.

## Limitations of the software

- In designs that do not converge (exit status 3), the values written to `ResultOnError.m` after the iteration has
  diverged carry no meaning and may differ under Python 3.14.
- Not every part of the original program is available: importing a CPACS aircraft model or an engine deck (TiGL/TiXI)
  is refused; the CPACS 3.5.1 file leaves out data that the calculation does not provide (listed in `cpacs3_repairs.json`).
- `aerotess run` reads the input as data and never executes it. The package still contains parts of the original
  program that evaluate text (`eval`, `exec`); the command does not use them. Do not call them with untrusted files.

## Changes

Version 0.2 gives new names to the result files, the input block and the calculation package. The calculation and every
number are those of version 0.1. The [change log](https://github.com/AeroAI-UC3M/aerotess/blob/main/CHANGELOG.md) has a table of the old and the new names.

## Licence

Apache License 2.0. The files `LICENSE` and `NOTICE` in the package give the terms and the copyright notices, and
`aerotess/core/MODIFICATIONS.md` lists the modifications of the calculation core. Dependencies: numpy (BSD-3-Clause and others) and lxml (BSD-3-Clause).

## Author

Rodrigo Castellanos, Universidad Carlos III de Madrid.

## Acknowledgements

The calculation core of AeroTESS is built on VAMPzero 0.8.1b0, developed at the German Aerospace Center (DLR) and
licensed under the Apache License 2.0, in the version used for years in aircraft design courses at Universidad Carlos
III de Madrid. Its copyright notices are kept in the source files. DLR took no part in the development of AeroTESS and
does not support it.
