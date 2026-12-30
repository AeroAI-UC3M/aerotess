# Modifications to VAMPzero 0.8.1b0 in this directory

This directory, the package `aerotess.core`, holds the calculation core of AeroTESS. It is **VAMPzero 0.8.1b0** by the German Aerospace Center (DLR). It is distributed under the Apache License, Version 2.0 (`LICENSE` at the repository root), with the attribution in `NOTICE`. The AeroTESS project (UC3M, 2026) modified it so that it runs under Python 3 and, since AeroTESS 0.2, gave it new names: the package `VAMPzero` is now `aerotess.core`, and the texts, file names and identifiers that held the old name hold the new one. No scientific formula was changed, and every result is the one obtained with the old names.

The DLR copyright and licence headers are kept as they appear in the original files. Every file whose content differs from the original carries one added comment line right after its header block:

`# Modified by the AeroTESS project (UC3M) for Python 3: see src/aerotess/core/MODIFICATIONS.md`

That line is the only manual change. Everything else was produced by the rule-based generator described below and is recorded line by line in the patch ledgers.

## Provenance

| item | value |
|---|---|
| original distribution | wheel `VAMPzero-0.8.1b0-py2-none-any.whl`, SHA-256 `c6312a1107a80099d86d91162a899be040245fbf1688cebfd8c3645a725e7ae3` (recovered from UC3M teaching use; not redistributed) |
| original source files | the 619 `VAMPzero/**.py` members of the wheel |
| generator | `experimental/py3exp/make_tree.py . --variant LEGACY` (AT-0007/0008/0013/0015/0037) |
| edition | **legacy** = F1DOE + the new names (DEC-0132). F1DOE = F1DO + the export-layer rules (DEC-0040): VAMPzero's own CPACS 2 export, `resultExport` and the TiXI toolspecific writer run under Python 3 |
| generator manifest digest | `e1901f136fef90be8c1fe3d583cd938eafc20773d0c0c49290beafda27b8903b` (`TREE_MANIFEST.json` of the generated tree; AT-0037) |
| frozen by | `analysis/AT-0037/freeze_source.py`; per-file record `analysis/AT-0037/frozen_source_legacy.tsv` |
| previous freeze | edition F1DOE, AT-0015 (AeroTESS 0.1.x, `src/VAMPzero/`): generator digest `3ccab7b8…540e`, frozen digest `ab299472…2e2a`, record `analysis/AT-0015/frozen_source_F1DOE.tsv` |

**Edition chain.** Each edition is the previous one plus versioned rules:
- V0: SYNTAX, STDLIB-API, NUMPY-API and PY2-SEMANTICS rules (AT-0007). Ledger: `experimental/py3exp/PATCH_LEDGER.md`.
- F1: adds the global Python 2 arithmetic semantics (AT-0008). Ledger: `experimental/py3exp/variants/F1/`.
- F1D: adds lazy imports of I/O, GUI, documentation and plotting modules (AT-0008). Ledger: `experimental/py3exp/variants/F1D/`.
- F1DO: adds the CPython 2.7 dict order at `Handler/Component.py` `converge` (AT-0013). Ledger: `experimental/py3exp/variants/F1DO/PATCH_LEDGER.{md,csv}`, with all 1 610 changes.
- F1DOE: adds the export-layer rules (AT-0015, `experimental/py3exp/rules/variants/F1DOE/`). Ledger: `experimental/py3exp/variants/F1DOE/PATCH_LEDGER.{md,csv}`, with all 2 951 changes. The rules touch only the export modules (`Lib/CPACS/Export/**`), the generateDS bindings (`Lib/CPACS/cpacs.py`), the TiXI wrapper (`Lib/TIXI/tixi.py`), the helper module, and the bodies of `cpacsExport`, `exporter` and `resultExport`. Every other statement of every calculation module is identical to F1DO; `experimental/py3exp/tests/test_f1doe_export.py` checks this on the ASTs. The solver outputs (exit codes, sweeps, `statuses.csv`, `PRpoints.csv`, `ResultOnError.m`) are byte-identical to F1DO in the 14 test cases (`analysis/AT-0015/verify_f1doe/`).
- LEGACY: adds the new names, applied last (AT-0037, `experimental/py3exp/rules/overlays/names/`). Ledger: `experimental/py3exp/variants/LEGACY/PATCH_LEDGER.{md,csv}`, with all 4 665 changes. The Python tokens of the two editions are the same, one by one, except the 1 732 tokens that hold a name (`analysis/AT-0037/proof_source.py`), and the outputs of 64 cases are the same except the names in them (`analysis/AT-0037/proof_results.py`).

## Files

| class | files | meaning |
|---|---:|---|
| unchanged | 128 | byte-identical to the wheel member |
| modified | 491 | rule-based changes (ledger) plus the one notice line |
| new | 2 | generated modules written by the AeroTESS project, not DLR code, without a notice line (they modify no original file): `aerotess/core/_py3exp_compat.py` (helpers; header "generated helper; not DLR code") and `aerotess/core/Lib/TIXI/_tixi_adapter.py` (pure-Python emulation of the seven TiXI 2.2.4 calls used by the export; header "generated module ... not DLR code") |
| **total** | **621** | |

## Rule categories (applied changes; LEGACY ledger)

| category | rules | changes | what it does |
|---|---:|---:|---|
| SYNTAX | 3 | 48 | Python 2 syntax rewritten to the identical Python 3 form: `except X, e` becomes `except X as e`; `print` statements become calls; `exec` statements become calls |
| STDLIB-API | 9 | 352 | `cmp()` provided by the helper module; in the export layer: `types.ListType` (= `list`), `iteritems`, `basestring`, `str.encode` returning text as in Python 2 (343 sites in the bindings), the `unicode` name and `c_char_p` bytes in the TiXI wrapper |
| NUMPY-API | 10 | 14 | names removed from NumPy (`np.complex`, `numpy.lib.function_base.interp`, `scipy.polyfit`) replaced by the same objects under their current names; `scipy.interpolate.interp1d` in the control-surface export replaced by a helper that evaluates linear interpolation as SciPy 1.1.0 did (scipy is not needed) |
| PY2-SEMANTICS | 2 | 2 | two integer divisions written as `//`, the operator Python 2 applied there |
| PY2-SEMANTICS-GLOBAL | 15 | 2 430 | operators replaced by helpers that reproduce CPython 2.7 (`/` on integers, `**` and `pow`, `round`, `math.ceil` and `math.floor`, and the dict iteration order in `converge`); in the export layer also the Python 2 text of floats (`str(x)` and `'%s' % x`: 12 significant digits) |
| IO-DECOUPLE | 1 | 103 | imports of off-calculation modules (CPACS/TiXI/TiGL I/O, GUI, plots, mind maps, documentation) moved into the functions that use them, so the calculation runs without those libraries |
| IO-ADAPTER | 2 | 2 | the TiXI DLL replaced by the generated pure-Python module (lxml) |
| NAMES | 12 | 1 714 | the old name of the program replaced by the new one: the package and its imports, file names, the block of the input file, messages, descriptions in the CPACS files, comments and docstrings, and nine other identifiers. The copyright and licence headers of DLR are not touched |
| **total** | **54** | **4 665** | |

Another 112 Python 2 hazard sites (15 `record` rules, `experimental/py3exp/rules/90_recorded.json`, and 15 `range()` sites of the export modules) are *recorded, not transformed*: each is listed in the ledger with its hazard code and reason. `range()` with float arguments is not transformed (rules PY2G-02 and EXPG-08; Python 2.7.15 raises TypeError there as Python 3 does, DEC-0029).

311 files were rewritten through the AST (`ast.unparse`). In those files the comments and layout of the code body are not kept. `make_tree.py` checks that undoing the listed sites gives back an AST identical to the original. The DLR licence headers are module docstrings, so they are kept: all 500 original files that carry the DLR header text still carry it.

## Digests of this directory

Digest rule: SHA-256 over the lines `<sha256 of the file>  <path relative to src/>\n`, sorted by path, for the 621 `.py` files. This file and `__pycache__` folders are excluded.

| tree | digest |
|---|---|
| generated LEGACY tree (`make_tree.py`) | `4212d36a18fa4f9657f9859b40f9cfc6245440d8b1f1ec39fa28c8e9c1f93218` |
| this directory (with the notice lines) | `dc571ed411f4a2162d35641bdac99ac68bbdf25bfc87c807756e8d487049d402` |
| this directory with the notice lines removed | `4212d36a18fa4f9657f9859b40f9cfc6245440d8b1f1ec39fa28c8e9c1f93218` (= generated) |

The notice line changes no code: without it, every file is the generated one, byte by byte.

## What was not changed

- **Scientific models and formulas:** none changed. Known legacy model defects are kept as they are (project risk register D7, D17–D20).
- **TiXI/TiGL import (`cpacsImport`), plots, mind maps, GUI:** the code is still present but is not used by the AeroTESS command line. The CPACS 2 export is used, as an internal intermediate for the CPACS 3.5.1 output (DEC-0030, DEC-0040).
- **Copyright headers:** the text of the header of each of the 500 files that carry one is that of the wheel (`freeze_source.py` compares them).

Numerical equivalence with Python 2.7.15 (Level C within `platform_v2`, session AV-20261030) is documented in `provenance/levelc/AV-20261030/F1DO/LEVELC_SUMMARY_v1.3.md`; it was established with the old names.
