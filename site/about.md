# About

## Author

Rodrigo Castellanos, Universidad Carlos III de Madrid.

## Find it

- Package: [pypi.org/project/aerotess](https://pypi.org/project/aerotess)
- Source, examples and the sources of this site: [github.com/AeroAI-UC3M/aerotess](https://github.com/AeroAI-UC3M/aerotess)

## Cite it

> Castellanos, R. (2026). *AeroTESS: Aeronautical Tool for Engineering Sizing and Synthesis* (version @{version}) [Computer software].
> https://github.com/AeroAI-UC3M/aerotess

Always give the version, because the results can change with it. The command `aerotess --version` shows it.

## Licence

AeroTESS is free software under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). You may use, change and share it, also in commercial work, if you keep the
licence and the notices. It comes without any warranty.

## Changes

**0.2.0** (@{date}): new names for the result files, the input block and the package; `aerotess view`; warnings for values that are not used, for fuel that does not fit in the
tanks and for a tail area without aspect ratio. The results are those of 0.1.2. The [change log](https://github.com/AeroAI-UC3M/aerotess/blob/main/CHANGELOG.md) has a table of the old and the new names.

**0.1.2** (29 December 2026): first public version.

## Reproducibility

AeroTESS gives the same results as the program it comes from, within a relative difference of 0.000 000 000 1 in the reference cases. With the same type of computer and
the same version of numpy, repeated runs are equal to the last digit. So you can *reproduce* a result. This does not say that the *models* are right: for that, read
[Limitations](limitations.md).

## Acknowledgements

The calculation core of AeroTESS is built on VAMPzero 0.8.1b0, developed at the German Aerospace Center (DLR) and licensed under the Apache License 2.0. The version used here
served for years in aircraft design courses at Universidad Carlos III de Madrid. Its copyright notices are kept in the source files, together with a list of the changes. DLR took no
part in the development of AeroTESS and does not support it.
