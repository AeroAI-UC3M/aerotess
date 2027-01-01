# Modifications to VAMPzero 0.8.1b0 in this directory

This directory, the package `aerotess.corrected`, holds the calculation of the edition `corrected` of AeroTESS. It is **VAMPzero 0.8.1b0** by the German Aerospace Center (DLR), distributed under the Apache License, Version 2.0 (`LICENSE` at the repository root), with the attribution in `NOTICE`. The AeroTESS project (UC3M, 2026) modified it: it runs under Python 3, it has the new names of AeroTESS, and **formulas and parts of the software are corrected**. Its results are not those of VAMPzero. The unchanged calculation is the edition `legacy` in `aerotess.core`; what was done there is described in `aerotess/core/MODIFICATIONS.md` and holds here too.

The DLR copyright and licence headers are kept as they appear in the original files. Every file whose content differs from the original carries one added comment line right after its header block:

`# Modified by the AeroTESS project (UC3M): Python 3 and corrections, see src/aerotess/corrected/MODIFICATIONS.md`

The AeroTESS project is responsible for the corrections, not DLR.

## Corrections of the physics (`_physics.py` and the files that call it)

"Choice" in the last column means that the original is not wrong as a formula and that another model was taken.

| id | what the original does | what this edition does | source |
|---|---|---|---|
| D43 | `aircraft.oswald`: the viscous term K·CD0 lacks the factor π·A | K·CD0·π·A with the aspect ratio of the wing | Nita and Scholz 2012, Eq. 39b |
| D46, D46b | the thrust of the engine falls with the temperature of a hot day (ISA+15 K: engine 11.6 % larger) | no loss with temperature, in both directions of the calculation (flat-rated engine) | EASA type certificate data sheets A.015, A.110, A.172; choice |
| D48 | `wing.flap.dCLmaxTO` (`flap.dCLmaxTO` in the results file) = 0.6, without a source | 0.77 (0.64 of the landing value) | Raymer, 6th ed., p. 415; Jenkinson 1999, pp. 167–169; choice |
| D47, D47b | the factors for speeds (1.3; 1.2; 1.1) belong to an older definition of the stall speed than the lift coefficients | 1.23, 1.13 and 1.04 with the 1-g stall speed | 14 CFR 25 since Amendment 25-108 |
| D49 | `aircraft.mLM`: a range in metres divided by 1854 | divided by 1 854 000 m | Torenbeek 1982, p. 275, Eq. 8-2 |
| D8 | the nose gear is missing in the empty mass | main and nose gear | Roskam, Part V, pp. 81–82 |
| D50 | the factors for low and high wings in the masses of the gear are exchanged | 1.0 low wing, 1.08 high wing. **No effect in this edition:** D64 replaces the law, and the mass of the gear is the same for a low and a high wing | Roskam, Part V, Table 5.1 |
| D1 | climb and descent: true airspeed = indicated airspeed · σ, and a wrong mean | divided by √σ; mean of the two speeds | Raymer, 6th ed., p. 969 |
| D2 | `aircraft.priceFuel`: price per litre times density | divided by the density | units |
| D3 | `aircraft.costCap`: mass of all engines times their number | mass of all engines; the same in `aircraft.costAircraftMaintenance` | definition of `engine.mEngine` |
| D4 | dynamic pressure 0.05·ρ·S·V² in the take-off distances | 0.5·ρ·S·V² | definition |
| D5 | `aircraft.posNP` adds the quarter chord twice | once | Raymer, 6th ed., Eq. 16.9 |
| D6 | position of the mean chord with b/12 for every surface | b/6 for wing and tailplane, b/3 for fin and strut | Raymer, 6th ed., Fig. 4.17 |
| D8b | centre of gravity: the nose gear is in the mass but not in the moments | left out like the main gear | consequence of D8 |
| D9 | take-off fuel with the thrust of one engine | all engines | definition |
| D42 | take-off fuel with the consumption of the cruise | consumption at take-off by bypass ratio | ICAO engine emissions databank, issue 27 (regression) |
| D10 | centres of gravity of the fuel: the half span is halved again | full span | signature of the function |
| D13, D40 | drag of the flaps with a length per area, half the span and fixed angles | 0.0074·(area of the flaps/wing area)·(angle − 10°); the angles are inputs | Raymer, 6th ed., Eq. 12.61 |
| D20 | T-tail: the tailplane has no mass; laws fitted to six aircraft | conventional laws; the fin times 1 + 0.15·Sh/Sv | Torenbeek 1982, p. 282 |
| D35 | aspect ratios of the tails: 2·b²/S, from values that come from themselves | b²/S, and only if area and span are given; otherwise the default value | derivation |
| D36, D37, D38, D39 | positions of the tails: trailing edge for leading edge, half the height, an offset subtracted twice, dihedral added to a length | the geometry | Jenkinson 1999, p. 148; geometry |
| D41 | drag of the extended gear with the mass of the gear | with the take-off mass, take-off flaps | Mair and Birdsall, as given by Sun et al. 2018, Eq. 7 |
| D51 | sweep of the fin with the formula of a wing with two sides | twice the aspect ratio of the fin in it | derivation |
| D54, D69 | lift coefficient for roll, and cruise time for a given fuel, with the Oswald factor of the wing alone | the one of the aircraft | as in the other drag polars |
| D55 | `engine.mDotEngine`: a relation for take-off used with the cruise thrust | air flow at sea level by thrust and bypass ratio, corrected to cruise | regression with data of 28 engines |
| D56 | the search for the decision speed steps over the solution; the ground run has the lift of the lift-off | bisection; lift coefficient 0.7 until lift-off | numerics; choice |
| D57 | costs count the reserve fuel as burnt; 57.7 for 57.5 | mission fuel without reserve; 57.5 | sources of the cost model |
| D58 | `aircraft.twTOP25`: the pressure ratio of the airport as density ratio | density ratio | definition |
| D59 | CPACS export of strut-braced wings: angle at the strut interpolated from 0 | from the incidence of the root | geometry |
| D61 | `engine.sfcCLIMB` = 0.04 kg/(N h) for every engine | mean of the values at 1 500 ft and at cruise | Mattingly, Eq. 3.54 (trend) |
| D62 | no contingency fuel | 5 % of the trip fuel, or 5 min of holding if that is more; the share is an input | EASA, AMC1 CAT.OP.MPA.181(c) |
| D63 | `engine.sfcCR` of the bare engine | divided by 0.96 for the installation | Torenbeek 1982, p. 153; choice |
| D64 | a gear law that counts the fittings a second time | 1.8·10⁻³·mLM^1.278, 90 % main and 10 % nose gear | LTH, as in the original program; choice |
| D65 | `aircraft.oIM`: the law holds for two or three classes and is used for all; more than three give 0 kg | one class: 0.845 of the seats; more than three: the law of three; with a line | choice |
| D66 | `fuselage.mStructure`: the factor for a fuselage that is not round is 1 | the factor, with height and width as inputs | LTH UL-442.0(T) |
| D67 | `aircraft.twTOP25`: thrust ratio proportional to 1/(take-off field) | a relation with an offset | Takahashi 2025, Eq. 13 (regression) |
| xRoot | the wing stops anywhere between two limits | one target, 30 % of the mean chord | description in the original code; choice |
| BPR | without a bypass ratio: 4.0, or a relation with the engine diameter that does not hold (D7) | the input is required | – |

## Numerical changes

| id | change |
|---|---|
| 1a, 1b, 1c | while iterating: take-off mass at most 20 times the payload, thrust-to-weight ratio at most 0.7, fuel of each segment at most 10 times the payload. A calculation that ends on a bound has not converged and says so |
| 1d | the thrust-to-weight ratio is not rounded to three digits |
| D24, D17R | a factor is applied once, also where a calculation stores its own result or returns nothing |

## Messages

| id | change |
|---|---|
| LWING | a line that names every quantity outside the range of the law for the mass of the wing |
| LCLASS | a line above 8 000 km of design range if the number of cabin classes is not given |

## Corrections of the software (`_software.py` and the files that call it)

| id | change |
|---|---|
| D17 | a factor acts once and only on a calculated value; a value that the user gives is taken as it is |
| D18, D23 | a comparison with a part of a string; calls that always failed |
| D27, D28, D30, D33 | export of the shape to CPACS: slats that reached beyond the tip; wings and tails with a level of detail that the export cannot write are left out with a warning; chords of the control surfaces |
| R11 | text of the input is never executed as code |

## The drawing in the CPACS file (since version 0.4 of AeroTESS)

These two changes are in the export of the shape. **The calculation is that of version 0.3 of AeroTESS: every number of `aerotess.m`, `statuses.csv` and `PRpoints.csv` is the same.** Two versions of the edition
have therefore the same results, and what the comparison with real aircraft says of the one holds for the other.

| id | what the original does | what this edition does |
|---|---|---|
| D70 | The calculation finds the mean chord, the centre of gravity and the tails with a wing that is swept from the centre line of the aircraft. The drawn wing has a rectangle inside the fuselage and starts its sweep at the side of the fuselage, from the same point: it stands too far forward, by up to 3.2 m for a large airliner | the wing is drawn where the quarter point of its mean chord is `wing.xMAC25`; the strut and the engines under the wing move with it. Engines at the rear, tails and fuselage stay |
| D75 | the whole wing is turned by its angle of incidence of 4 degrees about its foremost point. With sweep this also changes the dihedral, by up to 3.4 degrees | the angle stands in the sections of the wing; the drawn dihedral is `wing.dihedral` |

Not changed: the area of the drawn wing, its span, its thickness and its twist. The position of the wing in the calculation itself is a wing without the rectangle (known limitation D71).

## Known limitations

- Five places in the areas of the tails for take-off, cruise and landing (`htp.refAreaTakeOff`, `htp.refAreaCruise`, `htp.refAreaLanding`, `vtp.refAreaTakeOff`) still take the Oswald factor of the wing alone. They are outputs. Only `vtp.refAreaLanding` reads one of them (`vtp.refAreaTakeOff`), and it is an output too: no mass and no thrust depends on them.
- The mass of the landing gear does not depend on the position of the wing (D50, D64). A high wing usually has shorter main gear legs or gear in the fuselage; if you know the mass, compare it with `landingGear.mLandingGear`.
- The payload-range diagram cuts its second point if the calculated tanks are smaller than the fuel of the mission; the program then says that the fuel does not fit. The masses of the design do not depend on it.
- The regressions (D42, D55, D61, D67) hold for the engines and aircraft that they were made with.

## Digests of this directory

Digest rule: SHA-256 over the lines `<sha256 of the file>  <path relative to src/>\n`, sorted by path, for the 624 `.py` files (127 unchanged, 492 modified, 5 new: `_physics.py`, `_software.py`, `_py3exp_compat.py`, `Lib/TIXI/_tixi_adapter.py`, `Lib/CPACS/Export/Wing/place.py`). This file and `__pycache__` folders are excluded.

| tree | digest |
|---|---|
| this directory (with the notice lines) | `352995ef6b3b18e98d30b24bb0f7ace7d519f697911f9159962e029b0db3a578` |
| this directory with the notice lines removed (= generated tree) | `28a923ebb5ce90074b384541a6d8b5a68ad608b1554fe7434ae9a7d18ee6bcf2` |
| record of the generated tree | `53e373edb681a36753b1af0737ba5c757a05381e97e0139b149a510d47e177ec` |

The notice line changes no code: without it, every file is the generated one, byte by byte.
