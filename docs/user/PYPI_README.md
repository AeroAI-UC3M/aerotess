![AeroTESS](https://raw.githubusercontent.com/AeroAI-UC3M/aerotess/main/assets/logo/AeroTESS_pypi.png)

# AeroTESS

**Aeronautical Tool for Engineering Sizing and Synthesis**

AeroTESS sizes conventional transport aircraft at the conceptual level, from the command line. From a few requirements
(range, payload, cruise speed, field length, wing shape, engine) it computes masses, geometry, drag, thrust,
performance and operating cost, iterates until the design closes, and writes the result as text and as a CPACS 3.5.1
file. It is made for teaching and research.

- **Documentation:** <https://aeroai-uc3m.github.io/aerotess/> (tutorial also in Spanish)
- **Source and examples:** <https://github.com/AeroAI-UC3M/aerotess>

The formulas start from those of an older program (see Acknowledgements), converted to Python 3. AeroTESS holds them in two
*editions*: `corrected`, the default, repairs the errors that were found; `legacy` keeps the formulas as they were and gives the
numbers of the original program.

**Since version 0.3 the same command gives other numbers.** `--edition legacy` gives those of the versions before.

## Read this before you use a result

- **The known errors of the formulas are repaired** in the edition `corrected`.
  [The corrected edition](https://aeroai-uc3m.github.io/aerotess/corrected-edition.html) lists every change with its reason, its
  source and its effect.
- **The results were compared with 33 real airliners.** On average the masses came out close to the real ones, but single aircraft
  are far off. The numbers, and how the comparison was made, are on the page
  [Comparison with real aircraft](https://aeroai-uc3m.github.io/aerotess/comparison.html).
- **This is a comparison, not a validation.** AeroTESS is suitable for learning a sizing method and for comparing alternatives.
  It must not be used for real design decisions.
- **The engine thrust is the weakest result.** It can be far too low or far too high. Give the real thrust if you know it
  (`engine.thrustTOISA`).
- Read the warnings of every run. The [limitations](https://aeroai-uc3m.github.io/aerotess/limitations.html) page says what the
  program does not do well, and which inputs need care.

## Install

Python 3.12 to 3.14 (3.13 recommended) on Windows, macOS or Linux, in a virtual environment:

```sh
python -m pip install aerotess
aerotess --version
aerotess selftest
```

`aerotess selftest` is the installation check: it runs the packaged cases and compares the results with packaged
references. It ends with `-> PASS` and exit status 0 when the installation is correct (1–3 minutes;
`aerotess selftest --cases A,DC01` takes less than a minute). On the reference build (Apple-silicon Mac with numpy 2.5.4) the results
are byte-identical to the references; on every other computer the numbers must agree within a relative
difference of 1e-10, and the summary line says `decided by tier 2`, which is expected. If the `aerotess` command is not
found, use `python -m aerotess` (Windows: `py -m aerotess`).

To update an older version: `python -m pip install --upgrade aerotess`.

## Run

```sh
aerotess run path/to/toolInput.xml --out results
aerotess view results
aerotess export results
```

The run ends with a line such as `aerotess: converged after 415 iterations; outputs in results (edition corrected, 3.8 s)`.
With `--edition legacy` it uses the formulas of the older program. The second command shows the aircraft in the browser: 3D shape, three-view drawing, main results and payload-range diagram.
The third one writes its shape for [other programs](https://aeroai-uc3m.github.io/aerotess/export.html): STEP, OpenVSP, STL, Nastran, Abaqus and Gmsh. It is a shape for early design, without pylons, fairings, control surfaces and structure.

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

Units are SI (metres, kilograms, newtons); angles are in degrees. The bypass ratio of the engine is required. Outputs in `results`: `aerotess.m` (all parameters),
`statuses.csv`, `PRpoints.csv`, the logs, `run_summary.json`, `toolOutput_cpacs3.xml` (CPACS 3.5.1) and
`cpacs3_repairs.json` (what the CPACS conversion added or left out). Exit status: 0 converged, 2 refused input or
file-system error, 3 not converged (`ResultOnError.m`), 4 overflow, 5 calculation or export error (one line names the
kept run log; nothing published), 130 interrupted (Ctrl-C). A warning names every input that was not used (unknown name,
value that is not a number, unknown status, wrong place in the file). `aerotess --help` lists the options.

## Use from Python

```python
import aerotess

r = aerotess.run("design.xml", "results")
print(r.outcome, r["aircraft.mTOM"], r.warnings)

base = aerotess.read_input("design.xml")
study = aerotess.run_many({a: base.changed({"wing.aspectRatio": a}) for a in (9, 10, 11)}, "study")
```

Every design runs in a process of its own with `aerotess run`, so the numbers are those of the command line. A design that fails is a result with a message and
does not stop the study. [Use AeroTESS from Python](https://aeroai-uc3m.github.io/aerotess/python.html) explains the rest. From another
language, call the command as a separate process, one per design, each with its own output folder.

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

Version 0.4 keeps every number of 0.3. It adds `aerotess export` and the Python interface, and the wing in the CPACS file stands at its right place.
Version 0.3 makes `corrected` the default edition, so the numbers change; it also has five new inputs, more warnings and a
comparison with real aircraft. Version 0.2 gave new names to the result files, the input block and the calculation package. The [change log](https://github.com/AeroAI-UC3M/aerotess/blob/main/CHANGELOG.md) has the details.

## Licence

Apache License 2.0. The files `LICENSE` and `NOTICE` in the package give the terms and the copyright notices, and
`aerotess/core/MODIFICATIONS.md` and `aerotess/corrected/MODIFICATIONS.md` list the modifications of the calculation core. Dependencies: numpy (BSD-3-Clause and others) and lxml (BSD-3-Clause).

## Author

Rodrigo Castellanos, Universidad Carlos III de Madrid.

## Acknowledgements

The calculation core of AeroTESS is built on VAMPzero 0.8.1b0, developed at the German Aerospace Center (DLR) and
licensed under the Apache License 2.0, in the version used for years in aircraft design courses at Universidad Carlos
III de Madrid. Its copyright notices are kept in the source files. AeroTESS, not DLR, is responsible for the corrections. DLR took no part in the development of AeroTESS and
does not support it.
