# Changes

## 0.4.0 (2027-01-01)

**Every number is that of 0.3.0; the wing in the CPACS file is drawn at its right place.**

- `aerotess export FOLDER` writes the shape of the aircraft for other programs: STEP, OpenVSP, STL, Nastran, Abaqus and Gmsh. [Use the aircraft in other programs](https://aeroai-uc3m.github.io/aerotess/export.html) says what is in the files and what is not.
- From Python: `aerotess.run`, `aerotess.read_input`, `aerotess.run_many`, `aerotess.Results`. The numbers are those of the command line. [Use AeroTESS from Python](https://aeroai-uc3m.github.io/aerotess/python.html).
- In the CPACS file of `corrected`, the wing stands where the calculation has it, and it has its dihedral. The strut and the engines on the wing move with it. In files of 0.3.0 the wing stood up to 3.2 m too far forward: run a design again before you draw or export it.
- `aerotess view` says how far the wing stands from its place in an older file, and on the screen when the aircraft has more engines than the file or a fuselage that is not round.
- Pressing Ctrl-C twice, very quickly, no longer leaves a hidden folder next to the results.
- The warning for an input in the component `landinggear` says how to write it: `LandingGear`.
- `legacy` has not changed.
- To update: `python -m pip install --upgrade aerotess`.

## 0.3.0 (2026-12-31)

**The same command gives other numbers than 0.2.0.** `aerotess run` uses the new edition `corrected`, in which the errors found in the formulas of the original program are repaired. The numbers of 0.2.0 are still there, unchanged: `aerotess run design.xml --out results --edition legacy`.
In Case A, the first aircraft of the page [Examples](https://aeroai-uc3m.github.io/aerotess/examples.html), the take-off mass falls by 4.1 %, the empty mass by 5.9 %, the mission fuel by 3.7 % and the engine thrust by 27.1 %.

- `corrected`, the default: the same method and, but for the points below, the same inputs, with 37 changes. [The corrected edition](https://aeroai-uc3m.github.io/aerotess/corrected-edition.html) explains each one, with its source and its effect.
- `legacy`: the models of 0.2.0 with every known error. All numbers in `aerotess.m` are identical to 0.2.0.
- Compared with 33 real airliners. With `corrected`, all of them converge. The engine thrust is the weakest result. This is [a comparison, not a validation](https://aeroai-uc3m.github.io/aerotess/comparison.html).
- **`engine.bypassRatio` is required** in `corrected`. Without it the run stops with exit status 2.
- In `corrected`, a `factor` next to a value that you give is not used, and the program says so. On a computed value the factor acts once, not twice.
- New inputs, all optional and only for `corrected`: `fuel.fContingency`, `fuselage.height` with `fuselage.width`, `wing.flap.deltaTO`, `wing.flap.deltaL`.
- `aerotess selftest` checks `corrected`; `aerotess selftest --edition all` checks both editions.
- New warnings: for results that are not possible, for a calculation that does not end, for wrong settings and for a payload-range diagram that is cut to the tanks.
- `aerotess.log` has a limit: at most 20 MB for the design and 5 MB for each point of the diagram.
- With the wing shapes 2 and 4 (`wing.LoD`) no CPACS file is written any more, because it was not valid.
- To update: `python -m pip install --upgrade aerotess`.

## 0.2.0 (2026-12-30)

New names for files, input and package, and four small functions. **The results are those of 0.1.2**: the calculation did not change, and every number is the same.

| | 0.1.2 | 0.2.0 |
|---|---|---|
| results | `VAMPzero.m` | `aerotess.m` |
| name of the tool in the results | `tool.parameter='VAMPzero'` | `tool.parameter='AeroTESS'` |
| logs | `VAMPzero.log`, `VAMPzero_console.log` | `aerotess.log`, `aerotess_console.log` |
| input block | `/cpacs/toolspecific/vampZero` | `/cpacs/toolspecific/aerotess` |
| name in the messages and in the CPACS file | VAMPzero, AeroTess | AeroTESS |
| package of the calculation core | `VAMPzero` | `aerotess.core` |
| edition in `aerotess --version` | F1DOE (VAMPzero 0.8.1b0) | legacy |

- Input files of version 0.1, with the block `vampZero`, still work; the program prints one line with the new name. A file with both blocks is refused.
- A script that reads a result file must use its new name.
- `aerotess view FOLDER` shows a result in the browser: 3D shape, three-view drawing, main results and payload-range diagram. It also reads the results of 0.1.
- `aerotess run` prints a warning for each input that it did not use: an unknown name, a value that is not a number, an unknown status, a line at a wrong place. It also warns when the
  input block is missing, when the calculation replaces a fixed value, when the mission fuel does not fit in the
  tanks, and, before the run, when the area of a tail is given without its aspect ratio.
- If only the payload-range diagram fails, the design is written all the same, with a warning.
- The comparison with real aircraft in the documentation is new: the earlier one used field lengths and engine data that were partly wrong.
- To update: `python -m pip install --upgrade aerotess`.

## 0.1.2 (2026-12-29)

First public version.

- Sizing of conventional transport aircraft from the command line: `aerotess run`.
- Results as text and as a CPACS 3.5.1 file.
- `aerotess selftest` checks an installation with 13 packaged cases.
- Python 3.12, 3.13 and 3.14 on Windows, macOS and Linux.
- The models are those of an older program (see [Acknowledgements](README.md#acknowledgements)), with their known errors. The documentation lists them.
