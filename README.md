<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/AeroTESS_principal_fondo_oscuro.svg">
    <img src="assets/logo/AeroTESS_principal.svg" alt="AeroTESS" width="460">
  </picture>
</p>

# AeroTESS

**Aeronautical Tool for Engineering Sizing and Synthesis**

AeroTESS sizes conventional transport aircraft at the conceptual level, from the command line. You give a few requirements (range,
seats, cruise speed, field length, wing shape, engine). It computes masses, geometry, drag, thrust, performance and operating cost,
repeats the calculation until the numbers agree with each other, and writes the result as text and as a CPACS 3.5.1 file. It is
made for teaching and research.

- **Documentation:** <https://aeroai-uc3m.github.io/aerotess/> (tutorial also in Spanish)
- **Package:** <https://pypi.org/project/aerotess>

## Read this before you use a result

The formulas are those of an older program, with the errors that were found in them repaired: see
[The corrected edition](https://aeroai-uc3m.github.io/aerotess/corrected-edition.html). The results were
[compared with 33 real airliners](https://aeroai-uc3m.github.io/aerotess/comparison.html), but AeroTESS is **not validated**, and the engine
thrust is its weakest result. Use it to learn a sizing method and to compare alternatives, not for real design decisions.
[Limitations](https://aeroai-uc3m.github.io/aerotess/limitations.html) says what it does not do well.

**Since version 0.3 the same command gives other numbers.** `--edition legacy` gives those of the versions before, with the errors.

## Three commands to start

You need Python 3.12, 3.13 or 3.14. Work in a virtual environment (see *Install* in the documentation).

```sh
python -m pip install aerotess
aerotess selftest --cases A,DC01
aerotess run examples/first_aircraft.xml --out first
```

The input file is in this repository: [examples/first_aircraft.xml](examples/first_aircraft.xml). To look at the aircraft in your
browser:

```sh
aerotess view first
```

## What is in this repository

| folder | content |
|---|---|
| `src/` | the source of version 0.4.0, the same files as in the package on PyPI |
| `examples/` | a first input, and the example case with its CPACS file |
| `assets/logo/` | the logos and the icon |
| `site/` | the sources of the documentation and the script that builds it |

The test suite is not in the repository yet. `aerotess selftest` checks an installation.

## Licence

Apache License 2.0: see [LICENSE](LICENSE) and [NOTICE](NOTICE). To cite AeroTESS, use [CITATION.cff](CITATION.cff).

## Author

Rodrigo Castellanos, Universidad Carlos III de Madrid.

## Acknowledgements

The calculation core of AeroTESS is built on VAMPzero 0.8.1b0, developed at the German Aerospace Center (DLR) and licensed under the
Apache License 2.0. Its copyright notices are kept in the source files, and `MODIFICATIONS.md` in
`src/aerotess/core/` and `src/aerotess/corrected/` lists the changes. AeroTESS is responsible for the corrections, not DLR. DLR
took no part in the development of AeroTESS and does not support it.
