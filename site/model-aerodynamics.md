# Model: aerodynamics

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Oswald factor](corrected-edition.md#fix-oswald-factor): `aircraft.oswald`
- [Best lift in the take-off run](corrected-edition.md#fix-best-lift): `aircraft.cLROLL`
- [Drag of the flaps](corrected-edition.md#fix-flap-drag): `flap.dCDTO`, `flap.dCDL`
- [Drag of the landing gear](corrected-edition.md#fix-gear-drag): `landingGear.dCDextendedLG`
- [Flap lift at take-off](corrected-edition.md#fix-flap-lift): `flap.dCLmaxTO`

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} calculates lift and drag. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-in-lift-and-drag), and those of the whole program in
[Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_aerodynamics.py <_static/downloads/check_model_aerodynamics.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_aerodynamics.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

## How to read this page

**Names.** Each quantity has the name used in the input and output files, for example `aircraft.cD0`. The equations use the short symbols of the tables. Angles are entered in degrees; an equation that needs radians says so. `log10` is the decimal logarithm.

**Drag area.** The parts of the aircraft have a drag area in m2 (`cD0c`), although the output calls it a coefficient. Divided by the wing area it gives the drag coefficient of the part. One drag count is 0.0001.

**One flight condition.** Friction and wave drag are calculated for the cruise only. The same zero-lift drag is used at take-off, in climb and in landing.

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Checked in a second source** | The source named by the program was not available. The comparison was made with another publication, which is named. |
| **Not checked** | The program names a source that could not be obtained. |
| **Not stated** | The program gives no source. |

The program cites early editions of Raymer (1989 and 1992). The pages below are those of the 6th edition (2018).

## Cruise air

```
h < 11000 m:             T = 288.15 - 0.0065 * h
                         rho = 1.225 * (T/288.15)^(g/(287.05 * 0.0065) - 1)
11000 to 20000 m:        T = 216.65
                         rho = 0.3637 * exp( -g * (h - 11000) / (287.05 * T) )
V   = M * sqrt(1.4 * 287.05 * T)
nu  = 1.458e-6 * T^1.5 / (T + 110.4) / rho
q   = 0.5 * rho * V^2
```

| Symbol | Parameter | Unit |
|---|---|---|
| h | `atmosphere.hCR`, cruise altitude | m |
| M | `aircraft.machCR`, cruise Mach number | - |
| T | `atmosphere.TCR` | K |
| rho | `atmosphere.rhoCR` | kg/m3 |
| V | `atmosphere.TASCR`, true airspeed | m/s |
| nu | `atmosphere.nyCR`, kinematic viscosity | m2/s |

g = 9.81 m/s2.

**Valid for** the standard atmosphere, without a temperature deviation in cruise.

**Source.** Not stated. The equations are those of the ISO standard atmosphere, with Sutherland's formula for the viscosity.

## Lift

### Cruise lift coefficient, `aircraft.cLCR`

**What it calculates.** The lift coefficient in the middle of the cruise.

```
cLCR = (0.96 * (mOE + mPL + mF) - mCL - 0.5 * mCR) * g / (q * S)
```

| Symbol | Parameter | Unit |
|---|---|---|
| mOE, mPL, mF | `aircraft.oEM`, `payload.mPayload`, `fuel.mFM` | kg |
| mCL, mCR | `fuel.mFuelCLIMB`, `fuel.mFuelCR` | kg |
| S | `wing.refArea` | m2 |

**Source.** Not stated. The factor 0.96 takes 4 % of the take-off mass away for taxi and take-off, before the climb fuel is subtracted.

### Maximum lift, clean, `wing.cLMAX` and `aircraft.cLMAX`

```
wing.cLMAX     = (0.997 - 0.117 * lambda) * (clr + clt)/2 * cos(phi)
aircraft.cLMAX = wing.cLMAX / 1.075
```

| Symbol | Parameter | Unit |
|---|---|---|
| lambda | `wing.taperRatio` | - |
| clr, clt | `wingrootairfoil.clMAX`, `wingtipairfoil.clMAX` | - |
| phi | `wing.phi25`, quarter-chord sweep | rad |

**Valid for** quarter-chord sweep of 0 to 35 deg. The factor for the taper ratio is a straight line through the two values of the source, 0.95 at 0.4 and 0.88 at 1.0.

**Source.** Roskam, Part II (2018), p. 168, Eqs 7.1 to 7.3. Checked. The source gives a trim factor of 1.05 for long and 1.1 for short tail arms; the program uses the mean.

**Note.** `clMAX` of the airfoils is 1.6 unless you give another value. No source is stated. The source derives it from thickness and Reynolds number (p. 169, Fig. 7.1).

### Maximum lift with flaps, `aircraft.cLTO` and `aircraft.cLL`

```
cLTO = aircraft.cLMAX + dTO          take-off
cLL  = aircraft.cLMAX + dL           landing
```

| Symbol | Parameter | Value in the program |
|---|---|---|
| dTO | `flap.dCLmaxTO` | 0.6 |
| dL | `flap.dCLmaxL` | 1.2 |

**What they mean.** Maximum lift coefficients of the trimmed aircraft at a load factor of 1 g. The field lengths and the climb requirements are based on them. If you enter your own values, use values at 1 g, not values from an older stall-speed definition.

**Source.** Not stated.

**[Known error](limitations.md#err-takeoff-lift), [corrected](corrected-edition.md#fix-flap-lift).** The value for take-off is too small. Raymer (p. 415) and Jenkinson et al. (p. 167) give 60 to 80 % of the landing value; the program uses 50 %. In the flight-test data of Torenbeek (1982), p. 220, Table 7-1, landing and take-off differ by 0.42 on average for 19 jet transports, against 0.60 in the program. The computed take-off thrust becomes too high.

**Note.** Both values are the same for every aircraft. Flap type, flap span and flap angle have no influence. Give your own values if you know the high-lift system.

### Lift coefficient in the take-off run, `aircraft.cLROLL`

```
cLROLL = pi * AR * ew * mu / 2          mu = 0.025
```

| Symbol | Parameter | Unit |
|---|---|---|
| AR | `wing.aspectRatio` | - |
| ew | `wing.oswald` | - |
| mu | rolling friction coefficient | - |

**What it calculates.** The lift coefficient with the lowest sum of drag and rolling friction. It is used in one of the take-off requirements for the horizontal tail.

**Source.** Brüning, Hafer and Sachs, *Flugleistungen*, vol. 2, p. 291. Not checked. The equation follows from the parabolic drag polar: the derivative of `cD - mu*cL` with respect to cL is zero.

**[Known error](limitations.md#err-roll-lift), [corrected](corrected-edition.md#fix-best-lift).** The equation belongs to the drag of the whole aircraft, so it needs `aircraft.oswald`, not the factor of the wing alone.

## Friction drag

### Reynolds number and friction coefficients

For the wing, both tails, the strut, the fuselage and the engines:

```
Re   = V * lc / nu
cfl  = 1.328 / sqrt(Re)
Rem  = min( Re,  38.21 * (lc/k)^1.053,  44.62 * (lc/k)^1.053 * M^1.16 )
cft  = 0.455 / ( log10(Rem)^2.58 * (1 + 0.144*M^2)^0.65 )
cf   = 0.1 * cfl + 0.9 * cft
```

| Symbol | Parameter | Unit |
|---|---|---|
| lc | reference length: `cMAC` for wing, tails and strut; `fuselage.lfus`; `engine.lEngine` | m |
| Re | `reynoldsNr` of the part | - |
| Rem | Reynolds number limited by the surface roughness | - |
| k | roughness height of smooth paint, 6.34e-6 (the program has 6.348e-6 in the third term, except for the fuselage) | m |
| cfl, cft | `cfLAM`, `cfTURB` | - |

The share of laminar flow, `nLam`, is 0.1 for every part.

**Source.** Raymer, 6th ed., p. 418 (Eq. 12.25), pp. 420-422 (Eqs 12.26 to 12.29) and Table 12.5. Checked.

**Notes**

- The source uses the third term for transonic and supersonic flight only. The program takes the lowest of the three, so the third one always decides below Mach 0.87. This matters only when the roughness limit is lower than the Reynolds number.
- The source recommends 10 % of laminar flow for wing and tails of a conventional metal airliner, but 5 % for the fuselage (p. 419, Table 12.4).

### Form factors, `formFactor`

```
wing, tails, strut:  FF = (1 + 0.6/xm * tc + 100 * tc^4) * 1.34 * M^0.18 * cos(phi)^0.28
fuselage:            FF = 1 + 60/f^3 + f/400                 f = l / d
engine:              FF = 1 + 0.35 * dE / lE
```

| Symbol | Parameter | Unit |
|---|---|---|
| tc | `tcAVG` of the part, average thickness ratio | - |
| xm | `ctm` of the airfoil, position of the maximum thickness; 0.3 unless given | - |
| phi | `phi25` of the part | rad |
| l, d | `fuselage.lfus`, `fuselage.dfus` | m |
| lE, dE | `engine.lEngine`, `engine.dEngine` | m |

The fuselage value is limited to the range 0 to 2.

**Valid for** speeds below drag divergence.

**Source.** Raymer, 6th ed., pp. 422-423, Eqs 12.30 and 12.32. Checked. The fuselage equation is the one of earlier editions; the 6th edition quotes it in a footnote on p. 422 and replaces it with `0.9 + 5/f^1.5 + f/400`. The two agree closely for airliner fuselages.

**Notes**

- The source uses the sweep of the line of maximum thickness. The program uses the quarter-chord sweep.
- The source gives 0.3 for the position of the maximum thickness of low-speed airfoils and about 0.5 for high-speed airfoils. The default of 0.3 gives a higher drag.

### Wetted areas, `wetArea`

```
wing, tails, strut:  Aw = Se * (1.977 + 0.52 * tc)
fuselage:            Aw = pi * d * l
engines:             Aw = pi * dE * lE * n
```

| Symbol | Parameter | Unit |
|---|---|---|
| Se | `expArea`, area outside the fuselage | m2 |
| n | `engine.nEngine` | - |

**Valid for** thickness ratios of 0.05 and more.

**Source.** Wing and tails: Raymer, 6th ed., p. 204, Eq. 7.12. Checked. Fuselage and engines: plain cylinders, no source stated. Nose and tail of a fuselage taper, so the cylinder is too large.

### Drag area of the parts, `cD0c`

```
wing, tails, engine:  cD0c = cf * FF * Aw
fuselage:             cD0c = cf * FF * Aw + 3.83 * u^2.5 * pi*d^2/4
strut:                cD0c = cf * FF * Aw + 0.0005 * S
```

u is the upsweep of the rear fuselage. The program uses 6 deg (0.1047 rad) for every aircraft.

**Source.** Raymer, 6th ed., p. 417, Eq. 12.24 (sum of the parts), and p. 428, Eq. 12.36 (upsweep). Checked. The five counts for the strut joint: not stated.

### Zero-lift drag, `aircraft.cD0`

```
cD0 = ( sum of cD0c of wing, tails, fuselage, engines and strut ) / S
```

**What is left out.** The source also has these terms, which the program does not use:

- **Interference.** The source multiplies nacelles close to the wing by 1.3 to 1.5 and conventional tails by 1.04 to 1.05 (p. 425).
- **Gaps** at rudder and elevator: 10 % more form drag (p. 423).
- **Leaks and small parts** such as antennas and lights: 2 to 5 % of the parasite drag of jet transports (p. 431, Table 12.8).

The cylinder used for the fuselage acts in the opposite direction.

## Wave drag

### Drag divergence, `wing.machDD`, and wave drag, `wing.cDw`

```
Mdd  = 0.95/cos(phi) - tc/cos(phi)^2 - cl/(10 * cos(phi)^3)
Mcr  = Mdd - (0.1/80)^(1/3)
cDw  = 20 * (M - Mcr)^4          for M above Mcr, otherwise 0
```

| Symbol | Parameter | Unit |
|---|---|---|
| tc | `wing.tcAVG` | - |
| phi | `wing.phi25` | rad |
| cl | `aircraft.cLCR` / 1.075, at most 1 | - |
| Mdd, Mcr | `wing.machDD`, `wing.machCrit` | - |

**What it calculates.** The Mach number at which the drag starts to rise steeply, and the wave drag of the wing in cruise.

**Valid for** transonic transport wings with supercritical airfoils. The constant 0.95 stands for this technology; the source gives 0.87 for older NACA 6-series airfoils.

**Source.** Mason, *Configuration Aerodynamics*, chapter 7 (2006), pp. 7-18 and 7-19, Eqs 7-4, 7-6 and 7-8. Checked.

**Notes**

- The result depends strongly on the constant 0.95, and the source says so. For comparison, it gives 0.89 for the Boeing 747 and 0.955 for the Boeing 777. You cannot change the constant in the input.
- The source applies the equations to strips of the wing with their own thickness, lift and half-chord sweep. The program uses one average section.
- Wave drag starts at Mcr, which is always 0.108 below Mdd. A comment in the program says that it starts at Mdd. The equation above is what the program does.

## Drag due to lift

### Oswald factor of the wing, `wing.oswald`

```
ew = cos( 0.422 + 0.154*tw - 0.0126*AR - 0.53*lambda - 0.199*AR*eta*phi )
```

| Symbol | Parameter | Unit |
|---|---|---|
| tw | `wing.twist` | rad |
| AR, lambda | `wing.aspectRatio`, `wing.taperRatio` | - |
| eta | `wing.etaKink`, position of the kink as a share of the half span | - |
| phi | `wing.phi25` | rad |

**What it calculates.** The span efficiency of the wing alone, without friction.

**Valid for** the domain of the study behind it (Böhnke 2015, p. 98, Table 4.2): low wing with two trapezoids, sweep -40 to 40 deg, aspect ratio 5 to 25, taper ratio 0.1 to 1.0, twist -5 to 5 deg, kink at 0.2 to 0.4.

**Source.** The program names the thesis of Böhnke (2015). **Not confirmed:** the published thesis has a different equation (p. 102, Eq. 4.32), fitted to results of the same kind. The two give similar values for airliner wings. Compared with the calculated points in the appendix of the thesis (pp. 173-174), both have a similar accuracy.

**Note.** The original method can also take the factor and the offset `wing.cDMINoffset` from a calculated polar (`aeroPerformanceMap`). AeroTESS does not read such polars: it refuses the input file (exit status 2). Without such a polar the offset is zero.

(oswald-aircraft)=
### Oswald factor of the aircraft, `aircraft.oswald`

```
kf = 1 - 2 * (d/b)^2
e  = 1 / ( 1/(ew * kf) + 0.38 * cD0 )
```

| Symbol | Parameter | Unit |
|---|---|---|
| d | `fuselage.dfus` | m |
| b | `wing.span` | m |

A result outside 0 to 1 is replaced by 0.9.

**Source.** Niţă and Scholz (2012), p. 9, Eqs 39b and 40. Checked; the program departs from it.

**[Known error](limitations.md#err-oswald), [corrected](corrected-edition.md#fix-oswald-factor).** In the source the second term contains the factor pi * AR: `0.38 * cD0 * pi * AR`. The program leaves it out. The Oswald factor comes out too high, the drag due to lift too low, and the cruise fuel too low.

**Note.** The source also has a factor for the influence of the Mach number (p. 10, Eq. 41). The program sets it to 1 and calculates the wave drag separately.

## Drag in cruise

### Drag, `aircraft.cDCR`, and lift-to-drag ratio, `aircraft.loDCR`

```
cDCR  = cD0 + cDw + cLCR * offset + cLCR^2 / (pi * AR * e)
loDCR = cLCR / cDCR
```

`offset` is `wing.cDMINoffset`, normally zero.

**Source.** Raymer, 6th ed., p. 396, Eq. 12.4 (parabolic polar). Checked. Because of the [error in the Oswald factor](#oswald-aircraft), the lift-to-drag ratio is too high.

### Best lift-to-drag ratio, `aircraft.loDLOI`

```
loDLOI = 0.5 * sqrt( pi * AR * e / cD0 )
```

**What it calculates.** The highest lift-to-drag ratio of the parabolic polar, without wave drag. It is a result for information; the default fuel calculation does not use it.

**Source.** Voit-Nitschmann, *Einführung in die Luftfahrttechnik*, University of Stuttgart (2003), p. 57. Not checked. The equation follows from the polar with zero offset.

## Drag at take-off and landing

### Flap drag, `flap.dCDTO` and `flap.dCDL`

```
dCDTO = 0.0023 * bf/b * 30 / Sf
dCDL  = 0.0023 * bf/b * 65 / Sf
Sf    = (0.4469510166 * b + 0.08452485413 * S - 4.486871837) / 2
```

| Symbol | Parameter | Unit |
|---|---|---|
| bf | `flap.spanInnerFlap` + `flap.spanOuterFlap` | m |
| Sf | `flap.refArea`, flap area of one side | m2 |

30 and 65 are the flap angles in degrees at take-off and landing. They are fixed.

**Source.** Flap drag: the program names Raymer, 1st ed. (1989), p. 286. Not checked. The 6th edition (p. 452, Eq. 12.61) has another equation: `0.0074 * (cf/c) * (Sfl/S) * (angle - 10)` for slotted flaps, where Sfl is the wing area in front of the flaps. Flap area: not stated; the program notes a range of 122 to 845 m2 of wing area and 34 to 80 m of span.

**[Known errors](limitations.md#err-flap-drag), [corrected](corrected-edition.md#fix-flap-drag)**

- The result is divided by the flap area in m2. It is a coefficient already, so the flap drag comes out far too low. It also depends on the unit of area.
- The landing angle of 65 deg is too high. Jet transports use 30 to 55 deg in landing and 10 to 30 deg at take-off (Torenbeek 1982, p. 220, Table 7-1).

### Landing gear drag, `landingGear.dCDextendedLG`

```
dCDG = c * mG^0.73 / S          c = 0.00093 up to 100 t of take-off mass, 0.00157 above
```

mG is `landingGear.mLandingGear`, the mass of the main gear, in kg.

**Source.** Gollnick, *Flugzeugentwurf I*, lecture notes. Checked in a second source: Jenkinson et al. (1999), p. 173. That book gives 0.00093 for twin-wheel gears and 0.00157 for bogie gears with several wheels, not a limit of 100 t.

**[Known error](limitations.md#err-gear-drag), [corrected](corrected-edition.md#fix-gear-drag).** The equation needs the landing mass of the aircraft, not the mass of the gear. The text of the second source is ambiguous: it names both. With the mass of the gear, the drag comes out about ten times too small. Compare Torenbeek (1982), p. 550, Eq. G-66: `7.0e-4 * mTOM^0.785 / S`, before a reduction for the lift of the flaps.

### Drag of a failed engine, `engine.dCDOEI`

```
dCDE = 0.3 * (pi * dE^2 / 4) / S
```

**Source.** Gollnick, *Flugzeugentwurf I*, lecture notes. Checked in a second source: Raymer, 6th ed., p. 432, Eq. 12.40, which gives 0.3 times the front area of a windmilling jet engine.

**Note.** The drag of the rudder that balances the failed engine is not included.

### Total drag, `aircraft.cDTO` and `aircraft.cDL`

```
cDTO = cD0 + dCDTO + dCDG + cLTO * offset + cLTO^2 / (pi * AR * e)
cDL  = cD0 + dCDL  + dCDG + cLL  * offset + cLL^2  / (pi * AR * e)
```

**What they are for.** Both are results for information. No other method uses them. They apply at maximum lift, with the landing gear down. The climb requirements and the field lengths build their own sums from the same parts, at their own lift coefficients. The flap drag in landing appears only in `aircraft.cDL`.

**Source.** Raymer, 6th ed., p. 396, Eq. 12.4. Checked.

**Note.** Deflected flaps also change the lift distribution and increase the drag due to lift (Raymer, 6th ed., p. 452, Eq. 12.62). The program does not include this.

## Known errors in lift and drag

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `aircraft.oswald` | [factor pi * AR missing in the second term](limitations.md#err-oswald) | Oswald factor and lift-to-drag ratio too high, fuel too low | [corrected](corrected-edition.md#fix-oswald-factor) |
| `flap.dCLmaxTO` | [50 % of the landing value instead of 60 to 80 %](limitations.md#err-takeoff-lift) | computed take-off thrust too high | [corrected](corrected-edition.md#fix-flap-lift) |
| `aircraft.cLROLL` | [Oswald factor of the wing instead of the aircraft](limitations.md#err-roll-lift) | a few per cent too high; in most designs a result for information | [corrected](corrected-edition.md#fix-best-lift) |
| `flap.dCDTO`, `flap.dCDL` | [divided by the flap area](limitations.md#err-flap-drag) | flap drag far too low | [corrected](corrected-edition.md#fix-flap-drag) |
| `flap.dCDL` | [flap angle of 65 deg](limitations.md#err-flap-drag) | only in `aircraft.cDL` | [corrected](corrected-edition.md#fix-flap-drag) |
| `landingGear.dCDextendedLG` | [mass of the landing gear instead of the landing mass](limitations.md#err-gear-drag) | gear drag about ten times too small | [corrected](corrected-edition.md#fix-gear-drag) |

## References

- Böhnke, D. (2015). *A Multi-Fidelity Workflow to Derive Physics-Based Conceptual Design Methods.* Doctoral thesis, Technische Universität Hamburg-Harburg; DLR Forschungsbericht 2015-09.
- Brüning, G., Hafer, X., Sachs, G. (1993). *Flugleistungen: Grundlagen, Flugzustände, Flugabschnitte.* Springer. Page not available for this check.
- Gollnick, V. *Flugzeugentwurf I.* Lecture notes. Not available for this check.
- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold.
- Mason, W. H. (2006). *Configuration Aerodynamics*, chapter 7: Transonic Aerodynamics of Airfoils and Wings. Lecture notes, Virginia Tech.
- Niţă, M., Scholz, D. (2012). *Estimating the Oswald Factor from Basic Aircraft Geometrical Parameters.* Deutscher Luft- und Raumfahrtkongress 2012.
- Raymer, D. P. (2018). *Aircraft Design: A Conceptual Approach*, 6th ed. AIAA.
- Roskam, J. (2018). *Airplane Design, Part II: Preliminary Configuration Design and Integration of the Propulsion System.* DARcorporation, Lawrence, Kansas.
- Torenbeek, E. (1982). *Synthesis of Subsonic Airplane Design.* Delft University Press.
- Voit-Nitschmann, R. (2003). *Einführung in die Luftfahrttechnik.* Lecture notes, University of Stuttgart. Not available for this check.
