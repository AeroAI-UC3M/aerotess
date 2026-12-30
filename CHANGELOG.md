# Changes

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
