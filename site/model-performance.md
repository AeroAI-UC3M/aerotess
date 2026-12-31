# Model: performance and field lengths

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Margins over the stall speed](corrected-edition.md#fix-stall-margins): `aircraft.vAPPR`, `aircraft.sLFL`, `aircraft.wsL`, `aircraft.twFAR25121a`, `aircraft.twFAR25121b`
- [Air density at the airport](corrected-edition.md#fix-air-density): `aircraft.twTOP25`
- [Thrust from the take-off field length](corrected-edition.md#fix-field-length-thrust): `aircraft.twTOP25`
- [Rounding of the thrust-to-weight ratio](corrected-edition.md#fix-rounding): `aircraft.twTO`
- [Calculated take-off field length](corrected-edition.md#fix-calculated-field-length): `aircraft.sTOFLISA`
- [Speed in climb and descent](corrected-edition.md#fix-climb-speed): `aircraft.timeCLIMB`, `aircraft.timeDESCENT`, `aircraft.timeCLIMBAlternate`
- [Cruise with a given fuel](corrected-edition.md#fix-cruise-time): `aircraft.desRange`
- [Bounds in the first steps](corrected-edition.md#fix-bounds): only while the program iterates

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} turns requirements into wing area and thrust: runway lengths, climb after an engine failure, and the flight profile. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-in-performance), and those of the whole program in
[Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_performance.py <_static/downloads/check_model_performance.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_performance.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

## How to read this page

**Names.** Each quantity has the name used in the input and output files, for example `aircraft.sLFL`. The equations use the short symbols of the tables. g is 9.81 m/s² everywhere.

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Not checked** | The program names a source that could not be obtained. |
| **Not stated** | The program gives no source. |

## Which value sizes what

| You give | The program calculates |
|---|---|
| landing field length `aircraft.sLFL` | the wing area |
| wing area, or span and aspect ratio | the landing field length |
| take-off field length `aircraft.sTOFL` | the thrust, from the highest of [three requirements](#thrust-to-weight-ratio) |
| no take-off field length | the thrust, from the two climb requirements only, and then the take-off field length |
| design range `aircraft.desRange` | the fuel |

**Give either the wing area or the landing field length, not both.** The program accepts both without a warning, and the results then contradict each other ([more](limitations.md#care-too-many-inputs)).

**Always give** `aircraft.machCR` and `aircraft.altCR`. Without a Mach number the program calculates with zero. Without an altitude it uses 11 155 m ([more](limitations.md#care-mach-altitude)).

## Air

The program uses the International Standard Atmosphere. The equations for heights above 11 000 m are valid up to 20 km.

```
below 11000 m:    T   = 288.15 - 0.0065*h
                  rho = 1.225 * (1 - 0.0065*h/288.15)^(g/(287.05*0.0065) - 1)
above 11000 m:    T   = 216.65
                  rho = 0.3637 * exp(-g*(h - 11000)/(287.05*216.65))

at the airport:   T   is raised by dT
                  rho is divided by 1 + dT/288.15
in cruise:        V = M*sqrt(1.4*287.05*T)      q = 0.5*rho*V^2
```

| Symbol | Parameter | Value if not given |
|---|---|---|
| h | `atmosphere.hAP` at the airport, `aircraft.altCR` in cruise, m | 0 at the airport |
| dT | `atmosphere.deltaT`, temperature above standard, K | **15** |

**Note.** The airport is hot unless you say otherwise: 30 °C at sea level. Field lengths in manufacturers' data are usually given for a standard day. For a comparison with them, set `atmosphere.deltaT` to 0. Cruise always uses standard air.

## Landing

### Approach speed and landing field length, `aircraft.sLFL`

```
Vs    = sqrt( 2*WSL*g / (rho*CLL) )
vAPPR = 1.3 * Vs * 3.6
sLFL  = 0.3048 * 0.3 * (0.539956803 * vAPPR)^2
```

| Symbol | Parameter | Unit |
|---|---|---|
| WSL | `aircraft.wsL`, landing mass divided by wing area | kg/m² |
| CLL | `aircraft.cLL`, maximum lift coefficient for landing | - |
| rho | `atmosphere.rhoAP` | kg/m³ |
| vAPPR | `aircraft.vAPPR`, approach speed | km/h |

**What it calculates.** The runway length that the rules require for a jet transport on a dry runway. The landing distance itself is 60 % of it.

**Source.** Roskam, Part I, p. 111, Eqs 3.15 and 3.16. Checked. The source gives the length in feet for a speed in knots; the other two constants convert the units.

**[Known error](limitations.md#err-stall-margins), [corrected](corrected-edition.md#fix-stall-margins).** The factor 1.3 belongs to an older definition of the stall speed, the lowest speed seen in the stall manoeuvre. The lift coefficient of the program belongs to a stall in level flight, with a load factor of 1. For that stall speed the present rules use 1.23 (14 CFR 25.125). The approach speed is therefore about 6 % too high and the landing field length about 12 % too long.

**[Known error](limitations.md#err-landing-mass), [corrected](corrected-edition.md#fix-landing-mass), in the input.** The landing mass in WSL is a little too low, 2 % in Case A of the [Examples](examples.md). This acts in the other direction.

### Wing area from the landing field length

If `aircraft.sLFL` is given, the equations are solved for the wing loading:

```
WSL  = ( sqrt(sLFL/0.345569) / 1.3 )^2 * CLL * rho / (2*g)
WSTO = WSL * mTOM / mLM
wing.refArea = mTOM / WSTO
```

The constant 0.345569 is that of the code. The equation above gives 0.345509, a difference of 0.02 %.

mTOM and mLM are the take-off and landing masses in kg; WSTO is `aircraft.wsTO`.

**Source.** As above; the conversion with the masses is on p. 113. Checked.

**Effect of the old margin.** The wing comes out about 12 % too large.

## Thrust-to-weight ratio

`aircraft.twTO` is the highest of three values, each [rounded to three decimals](limitations.md#check-rounding). It is the thrust of all engines at the airport divided by the weight at take-off.

(required-by-field)=
### Thrust required by the take-off field, `aircraft.twTOP25`

```
TW = 2.34 * WSTO * 101325 / ( pa * CLTO * sTOFL )
```

| Symbol | Parameter | Unit |
|---|---|---|
| pa | `atmosphere.pAP`, air pressure at the airport | Pa |
| CLTO | `aircraft.cLTO`, maximum lift coefficient for take-off | - |
| sTOFL | `aircraft.sTOFL`, the given field length | m |

**Used only if** the take-off field length is given. It is then almost always the highest of the three values.

**Source.** Roskam, Part I, p. 98, Eqs 3.7 and 3.8. Checked: 37.5 ft per lb/ft² is 2.34 in the units used here. The line fits data of aircraft from the 1950s to the 1970s.

**[Known error](limitations.md#err-takeoff-density), [corrected](corrected-edition.md#fix-air-density).** The source divides by the **density** ratio of the air, as its example on p. 101 shows. The program divides by the **pressure** ratio. On a day of 30 °C at sea level the pressure ratio is 1 and the density ratio 0.95. The program then asks for 5 % less thrust than the source.

**Notes**

- `aircraft.cLTO` holds the lift of the flaps at take-off, which is [too low](limitations.md#err-takeoff-lift). The program therefore asks for too much thrust.
- Takahashi (2025, Table 1) compared the line with the flight manuals of six transport jets. It overestimates their field length by 11 to 24 %.

### Climb after an engine failure

```
TW = n/(n - 1) * ( CD/CL + slope )
CL = CLTO / f^2
CD = cD0 + dCDTO + dCDOEI + (dCDextendedLG) + CL^2/(pi*A*e)
```

| | Gear down, `aircraft.twFAR25121a` | Gear up, `aircraft.twFAR25121b` |
|---|---|---|
| Speed | lift-off | take-off safety speed V2 |
| f, speed divided by stall speed | 1.1 | 1.2 |
| Drag of the landing gear | included | not included |
| slope for 2, 3, 4 engines | 0.00001, 0.003, 0.005 | 0.024, 0.027, 0.030 |

| Symbol | Parameter |
|---|---|
| n | `engine.nEngine` |
| cD0 | `aircraft.cD0` |
| dCDTO | `flap.dCDTO`, drag of the flaps, [far too low](limitations.md#err-flap-drag) |
| dCDOEI | `engine.dCDOEI`, drag of the failed engine |
| dCDextendedLG | `landingGear.dCDextendedLG`, drag of the landing gear, [far too low](limitations.md#err-gear-drag) |
| A, e | `wing.aspectRatio`, `aircraft.oswald`, [too high](limitations.md#err-oswald) |

**What it calculates.** The thrust that lets the aircraft climb at the required angle with one engine inoperative.

**Source.** Roskam, Part I, p. 143, Eq. 3.31a, with the requirements on p. 141. Checked, also against the present rule, 14 CFR 25.121 (a) and (b). The rule asks for a slope "positive" for twins with the gear down; the program uses 0.00001.

**Which one is decisive.** The requirement with the gear up, in nearly all cases. Torenbeek (1982, p. 578) gives an approximate condition: the drag coefficient of the gear is smaller than the slope for the gear up multiplied by CL at V2.

**[Known error](limitations.md#err-stall-margins), [corrected](corrected-edition.md#fix-stall-margins).** For V2 the present rules use 1.13 instead of 1.2, for the same reason as in the landing case (14 CFR 25.107). At the lower speed the aircraft needs slightly more thrust. The factor 1.1 for the lift-off belongs to the old stall speed too; the rules give none. Reduced in the same ratio it is 1.04.

## Take-off field length, calculated

**Do not use the two lengths of this section for a design.** The errors in their calculation are described at its end.

`aircraft.sTOFL` is calculated only if it is not given. `aircraft.sTOFLISA` is always calculated, with the rated thrust and standard air at sea level.

**Method.** The program looks for the speed V1 at which two distances are equal after an engine failure: to stop, and to continue the take-off to a height of 35 ft.

```
all engines to V1:             s1 = V1^2 / ( 2*(0.3*a0 + 0.7*a1) )
4 s with a failed engine:      Vb = V1 + 4*a1f
                               s2 = (Vb^2 - V1^2) / (2*a1f)
braking:                       s3 = Vb^2 / (2*0.35*g)
continued take-off to V2:      s4 = (V2^2 - V1^2) / ( 2*(0.3*a1f + 0.7*a2f) )
climb to 10.668 m:             s5 = 10.668 / slope

condition:                     s2 + s3 = s4 + s5
result:                        sTOFL = s1 + s2 + s3
```

The acceleration at the speed V is

```
a = ( T*(1 - 0.0015*V) - 0.03*(mTOM*g - CL*Q*V^2) - CD*Q*V^2 ) / mTOM
Q = 0.05 * rho * wing.refArea
```

| Symbol | Meaning |
|---|---|
| a0 | acceleration at V = 0, all engines |
| a1, a1f | at V1 with all engines, and with one engine failed |
| a2f | at V2 with one engine failed |
| T | thrust of the engines that work, N |
| CL | CLTO/1.1² at V1, CLTO/1.2² at V2 |
| CD | as in the climb requirement, gear down; drag of the failed engine only after the failure |
| slope | climb angle at V2 with one engine failed and gear down |

V2 is 1.2 times the stall speed. The search starts with V1 at the stall speed and raises it by 0.5 m/s. It ends when the two distances differ by less than 1 m, when V1 reaches V2, or after 100 steps.

**Source.** V. Gollnick, *Flugzeugentwurf I*, lecture notes. Not checked.

**Known errors, [corrected](corrected-edition.md#fix-calculated-field-length)**

- [**The search does not find the balance.**](limitations.md#err-v1-search) It starts at the stall speed, which is too high for most aircraft, and its steps are larger than its tolerance. It then runs to its upper limit, and the result is the length needed to stop from V2: @{legacy_case_a:aircraft.sTOFLISA|0} m in Case A of the [Examples](examples.md), where a balanced search gives 2 039 m.
- [**The aerodynamic forces are ten times too small.**](limitations.md#err-takeoff-run) Q should be half the air density multiplied by the wing area. The program has 0.05 instead of 0.5.
- **The lift on the runway is that of the lift-off,** CLTO/1.1². While an aircraft rolls it has about 0.7 (Jenkinson et al. 1999, p. 402). With the small forces of the second error this changes little.

The two lengths do not size the aircraft and enter no cost. The [requirement of the take-off field](#required-by-field) uses the given value and is not affected.

## Flight profile

The mission has a climb from 1500 ft to the cruise altitude, a cruise at constant altitude and speed, and a descent to 1500 ft. The page [Model: masses and fuel](model-masses.md#fuel) describes the fuel.

### Climb and descent

```
Vm   = Vi*st + Vi*sb/2
time = (h - 457.2) / tan(angle) / Vm
dist = time * Vm
```

| Symbol | Parameter | Value if not given |
|---|---|---|
| h | `atmosphere.hCR`, m; 4876.8 m (16 000 ft) for the climb to the alternate airport | - |
| angle | `aircraft.gammaCLIMB`, `aircraft.gammaDESCENT` | 2° and 3° |
| Vi | `aircraft.IASCLIMB`, `aircraft.IASDESCENT` | 160 m/s |
| st, sb | density ratio at the top and at 1500 ft, `atmosphere.sigmaCR`, `atmosphere.sigmaFL15` | - |

The results are `aircraft.timeCLIMB`, `aircraft.timeDESCENT` and `aircraft.timeCLIMBAlternate` in s, and `aircraft.distCLIMB` and `aircraft.distDESCENT` in m.

**Source.** Adapted from a performance tool of DLR that is not public. Not checked. For the two angles the program cites Roskam, Part I, p. 142; that page does not contain them.

**[Known error](limitations.md#err-climb-speed), [corrected](corrected-edition.md#fix-climb-speed).** Vm should be the mean true airspeed. The true airspeed is the indicated speed **divided** by the square root of the density ratio, and the program multiplies by the density ratio. The mean is also wrong: only the second speed is divided by 2. The times are too long. The distances are right, because the same speed is used twice.

### Cruise and range

```
distCR = desRange - distCLIMB - distDESCENT
timeCR = distCR / V
```

**What it calculates.** Distance in m and time in s of the cruise. V is `atmosphere.TASCR`.

If the design range is not given, the program flies the cruise in steps of 1 km until the cruise fuel is used, and adds the three distances to the range. **Give the range in every design.** Without it, and with a fixed take-off mass, the fuel and the range depend only on each other and [the result has no meaning](limitations.md#care-fixed-mass).

**Limits**

- The distance flown to the alternate airport is not part of the range.
- `aircraft.timeRES` and `aircraft.distRES` are always 0.

## Known errors in performance

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `aircraft.vAPPR`, `aircraft.sLFL` | [factor 1.3 instead of 1.23 for the stall speed used](limitations.md#err-stall-margins) | approach speed 6 %, landing length 12 % too high; wing 12 % too large if it is sized by landing | [corrected](corrected-edition.md#fix-stall-margins) |
| `aircraft.twFAR25121a`, `aircraft.twFAR25121b` | [factors 1.1 and 1.2 instead of 1.04 and 1.13](limitations.md#err-stall-margins) | thrust for the climb slightly too low | [corrected](corrected-edition.md#fix-stall-margins) |
| `aircraft.twTOP25` | [pressure ratio instead of density ratio](limitations.md#err-takeoff-density) | 5 % less thrust at 30 °C than the source asks for | [corrected](corrected-edition.md#fix-air-density) |
| `aircraft.sTOFL`, `aircraft.sTOFLISA`, calculated | [search without a balance](limitations.md#err-v1-search); [dynamic pressure ten times too small](limitations.md#err-takeoff-run) | far too long | [corrected](corrected-edition.md#fix-calculated-field-length) |
| `aircraft.timeCLIMB`, `timeDESCENT`, `timeCLIMBAlternate` | [true airspeed and mean speed](limitations.md#err-climb-speed) | times too long | [corrected](corrected-edition.md#fix-climb-speed) |
| `aircraft.desRange`, calculated from a given fuel | [Oswald factor of the wing instead of the aircraft](limitations.md#err-cruise-time) | range too long | [corrected](corrected-edition.md#fix-cruise-time) |
| `atmosphere.hCR` given instead of `aircraft.altCR` | [the value is replaced](limitations.md#care-mach-altitude) | cruise at 11 155 m | the same |

## References

- 14 CFR Part 25, *Airworthiness Standards: Transport Category Airplanes*, sections 25.103, 25.107, 25.121 and 25.125, as of September 2026.
- Gollnick, V. *Flugzeugentwurf I.* Lecture notes. Not available for this check.
- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold.
- Roskam, J. (2018). *Airplane Design, Part I: Preliminary Sizing of Airplanes.* DARcorporation, Lawrence, Kansas.
- Takahashi, T. T. (2025). Development of improved empirical take-off equations. *Aerospace* 12, 695.
- Torenbeek, E. (1982). *Synthesis of Subsonic Airplane Design.* Delft University Press.
