# Related software

AeroTESS works alone. These free programs help you to go further with its CPACS file.

| name | what it is | where |
|---|---|---|
| **CPACS** | a common, open format for aircraft data. A program that writes it and another that reads it can work together without a private agreement | [website](https://dlr-sl.github.io/cpacs-website), [source](https://github.com/DLR-SL/CPACS) |
| **TiGL** | a library that builds the outer shape from a CPACS file and measures it. Its viewer, TiGLCreator, is described in [See your aircraft](viewer.md) | [source](https://github.com/DLR-SC/tigl) |
| **TiXI** | a library to read and write CPACS files from several programming languages | [source](https://github.com/DLR-SC/tixi) |

All three are developed at the German Aerospace Center (DLR), and they are independent of AeroTESS. AeroTESS does not need them.

[Use the aircraft in other programs](export.md) shows how to take a design to OpenVSP, Gmsh, SU2 and CAD programs, without CPACS.

AeroTESS writes CPACS 3.5.1. A program for an older version of the format may refuse the file or warn you.
