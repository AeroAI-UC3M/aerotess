# Model: propulsion

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Thrust on a hot day](corrected-edition.md#fix-hot-day): `engine.thrustTOISA`
- [Air flow of the engine in cruise](corrected-edition.md#fix-air-flow): `engine.mDotEngine`
- [Fuel consumption in climb](corrected-edition.md#fix-climb-consumption): `engine.sfcCLIMB`
- [Installed engine](corrected-edition.md#fix-installed-engine): `engine.sfcCR`
- [Checks of the input](corrected-edition.md#checks-of-the-input): `engine.bypassRatio` is required

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} calculates the thrust, the fuel consumption and the size of the engines. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-in-propulsion), and those of the whole program in
[Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_propulsion.py <_static/downloads/check_model_propulsion.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_propulsion.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

## How to read this page

**Names.** Each quantity has the name used in the input and output files, for example `engine.sfcCR`. The equations use the short symbols of the tables. `exp` is the exponential function.

**One engine.** Thrust, mass flow and size are those of **one** engine. Only `engine.mEngine` is the mass of all engines together.

**Units of consumption.** The program uses kg/(N h). 0.102 kg/(N h) is 1 lb/(lbf h), and 0.0036 kg/(N h) is 1 g/(kN s).

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Checked in a second source** | The source named by the program was not available. The comparison was made with another publication, which is named. |
| **Not checked** | The program names a source that could not be obtained. |
| **Not stated** | The program gives no source. |

The program cites the 2nd edition of Raymer (1992). The pages below are those of the 6th edition (2018).

## Data that describe the engine

| Symbol | Parameter | Value if not given |
|---|---|---|
| n | `engine.nEngine`, number of engines | 2 |
| BPR | `engine.bypassRatio` | 4.0, see the note |
| OPR | `engine.OPR`, overall pressure ratio | 27.3 |
| Tt | `engine.TET`, turbine entry temperature, K | 1800 |
| ec | `engine.etaCompr`, compressor efficiency | 0.90 |
| ef | `engine.etaFan`, fan efficiency | 0.91 |
| et | `engine.etaTurb`, turbine efficiency | 0.91 |
| - | `engine.location` | 1, engines on the wing; 0 is the rear fuselage |

**Always give the bypass ratio.** Without it, the program inverts the equation for the engine diameter. The inversion is wrong: for every airliner the result is negative, and the program replaces it by 4.0. It prints a warning ([more](limitations.md#care-bypass)). The edition `corrected` [does not run without it](corrected-edition.md#checks-of-the-input).

**Source.** The default values are not stated. They are typical of large turbofans of the 1990s.

## Take-off thrust

### Required thrust, `engine.thrustTO`

```
Ta = TW * mTOM * g / n
```

| Symbol | Parameter | Unit |
|---|---|---|
| TW | `aircraft.twTO`, thrust-to-weight ratio | - |
| mTOM | `aircraft.mTOM` | kg |

**What it calculates.** The thrust that one engine must give at the airport of the design. TW is the highest of the values required by the take-off field and by two climb requirements; see [Model: performance and field lengths](model-performance.md#thrust-to-weight-ratio). If you give `engine.thrustTOISA` as a fixed value, the program uses that engine, but `aircraft.twTO` stays the required ratio. It is the ratio of your engine only if you fix `engine.thrustTO` too.

**Source.** Definition. The program cites Roskam, Part II, p. 98.

### Thrust at sea level, standard day, `engine.thrustTOISA`

```
Ts = Ta / ( pa/101325 * (1 - 2*(Tair - 288.15)/288.15) )
```

| Symbol | Parameter | Unit |
|---|---|---|
| pa | `atmosphere.pAP`, air pressure at the airport | Pa |
| Tair | `atmosphere.TAP`, air temperature at the airport | K |

**What it calculates.** The rated thrust of the engine, which sets its mass. The equation assumes that thrust falls with pressure and by 0.69 % for every kelvin above 15 °C.

**Default conditions.** The program uses an airport at sea level and a hot day of 30 °C (`atmosphere.deltaT` = 15), unless you give other values. The thrust ratio is then 0.896, so the rated thrust is 11.6 % higher than the required thrust.

**Source.** K. Kuhlmann, *Übungen im Fach Flugzeugbau*, RWTH Aachen (2006/2007), p. 10, Eq. 30. Not checked.

**[Known error](limitations.md#err-hot-day), [corrected](corrected-edition.md#fix-hot-day).** Current turbofans are flat-rated: they keep their take-off thrust up to a limit temperature. In the engine data file of Jenkinson et al. this limit is 30 °C or a little more for most large turbofans, and 30 °C is the temperature that the program uses for its design. For such an engine the thrust loss does not exist, and the calculated engine is 11.6 % too large. You can avoid the loss with `atmosphere.deltaT` = 0, but then the field lengths are also those of a standard day.

## Cruise

### Cruise thrust, `engine.thrustCR`

```
Tc = (0.96 * (mOE + mPL + mF) - mCL) * g / (LD * n)
```

| Symbol | Parameter | Unit |
|---|---|---|
| mOE, mPL, mF | `aircraft.oEM`, `payload.mPayload`, `fuel.mFM` | kg |
| mCL | `fuel.mFuelCLIMB` | kg |
| LD | `aircraft.loDCR`, lift-to-drag ratio in cruise | - |

**What it calculates.** The thrust of one engine at the start of the cruise, in level flight.

**Source.** Raymer, 6th ed.: thrust equals drag in level flight. The factor 0.96 for the fuel of taxi and take-off is not stated.

**Note.** The program does not check that the engine can give this thrust at cruise altitude. For a check by hand, Raymer (6th ed., p. 284, Eq. 10.8) gives the available cruise thrust in kN as `0.35 * T^0.9 * exp(0.02*BPR)`, with the take-off thrust T in kN.

### Consumption in cruise, `engine.sfcCR`

**What it calculates.** The specific fuel consumption from the efficiency of the engine, in four steps.

```
overall:       sfcCR = 3600 * V / (42.8e6 * ep * er * eth)

propulsive:    ep  = 2*V / (Tc/mdot + 2*V)
transmission:  er  = (1 + BPR) / (1 + BPR/(ef*et))
thermal:       eth = ( et*tau*(1 - 1/R) - w ) / ( tau - w - 1 )
               R = OPR^(0.4/1.4)      tau = Tt/T      w = (R - 1)/ec
```

| Symbol | Parameter | Unit |
|---|---|---|
| V | `atmosphere.TASCR`, true airspeed | m/s |
| T | `atmosphere.TCR`, air temperature in cruise | K |
| mdot | `engine.mDotEngine`, air mass flow | kg/s |
| ep | `engine.etaProp` | - |
| er | `engine.etaTransm` | - |
| eth | `engine.etaTherm` | - |

42.8e6 J/kg is the heating value of the fuel.

**Limits in the program.** A propulsive efficiency outside 0 to 1 is replaced by 0.9.

**Source**

- **Overall:** Mattingly, *Elements of Propulsion* (2006), p. 26, Eq. 1.20. Checked. The source has two efficiencies; the program splits the thermal part into a core and a transmission part.
- **Propulsive:** Jenkinson et al. (1999), p. 221. Checked.
- **Transmission:** Jenkinson et al. (1999), p. 218. Checked. It is the loss when the core drives the fan.
- **Thermal:** the program names Mattingly et al., *Aircraft Engine Design* (2002), p. 115, and a paper by J. Kurzke. The page of the book defines the efficiency but does not print this equation; the paper was not available. The equation is that of a Brayton cycle with losses in compressor and turbine and constant heat capacity.

**What the cycle leaves out:** the compression by the flight speed, pressure losses in the combustor, cooling air, and bleed air and power for the aircraft.

### Air mass flow, `engine.mDotEngine`

```
mdot = 1.81*t + (173*OPR - 3990)/(t - 224) + 3.74*BPR*sqrt(t)
       - 135/(t - 266) - 4230/(t - 448) - 50.2
```

t is `engine.thrustCR` in kN. A negative result is replaced by 10 kg/s.

**Source.** Not stated. The program says that the equation is a regression made at TU Delft with the program Eureqa. The data behind it are not named.

**[Known error](limitations.md#err-engine-flow), [corrected](corrected-edition.md#fix-air-flow).** The equation gives the air flow at **take-off**: with the take-off thrust of 22 large turbofans, away from its poles, it gives their published take-off flow within a standard deviation of 5.6 %, 2 % too high on average. The program inserts the thrust in **cruise**. The air flow is then too low, the jet too fast, and the propulsive efficiency too low. For 17 turbofans with published data the consumption in cruise comes out 21 % too high on average (standard deviation 5 %).

**Notes**

- The equation has poles at 224, 266 and 448 kN. Cruise thrust stays far below them.
- **If you know the engine, give `engine.sfcCR` as a fixed value.** Published values for large turbofans are 0.056 to 0.061 kg/(N h) (Jenkinson et al. 1999, p. 190: 0.55 to 0.6 lb/(lbf h)).

### Consumption from an engine map

The original method can also interpolate the fuel flow in an engine performance map (`enginePerformanceMap`) by altitude, Mach number and thrust. AeroTESS does not read such maps: it refuses the input file (exit status 2). A result below 0.02 or above 0.08 kg/(N h) is replaced by 0.05; the text of the warning names other values. The map is not scaled to the thrust of the design.

## Consumption in the other segments

| Segment | Parameter | Value, kg/(N h) | Source |
|---|---|---|---|
| Climb | `engine.sfcCLIMB` | 0.04 | not stated |
| Descent | `engine.sfcLOI` | 0.041 | Raymer, 6th ed., p. 36, Table 3.3: 0.4 lb/(lbf h) for loiter. Checked |
| Holding | fixed in the fuel equation | 0.04 | not stated |
| Take-off | `engine.sfcCR` | as in cruise | see [Model: masses and fuel](model-masses.md#fuel) |

**[Known error](limitations.md#err-climb-fuel), [corrected](corrected-edition.md#fix-climb-consumption).** The value for the climb is lower than the consumption in cruise and near the value for loiter. No source supports it. It is 22 to 35 % too low, and so is the fuel for the climb.

## Size of the engine

```
dEngine = 0.15 * sqrt(Tk) * exp(0.04 * BPR)
lEngine = 0.49 * Tk^0.4 * M^0.2
```

| Symbol | Parameter | Unit |
|---|---|---|
| Tk | `engine.thrustTO` | kN |
| M | `aircraft.machCR` | - |
| dEngine, lEngine | `engine.dEngine`, `engine.lEngine` | m |

**What they are used for.** The drag of the nacelles, the drag of a failed engine, the position of the engines and, for engines on the rear fuselage, the mass of the pylons.

**Valid for** subsonic engines without afterburner and with a bypass ratio from 0 to about 6. The source says not to use them outside this range. Engines such as those of the A320neo are outside.

**Source.** Raymer, 6th ed., p. 284, Eqs 10.5 and 10.6. Checked.

**Notes**

- The source gives the size of the bare engine. The program uses it for the nacelle as well.
- The source uses the rated take-off thrust. The program uses the thrust at the design airport, which is lower on a hot day.

## Known errors in propulsion

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `engine.thrustTOISA` | [thrust loss on a hot day also for flat-rated engines](limitations.md#err-hot-day) | engine 11.6 % too large at 30 °C, too heavy | [corrected](corrected-edition.md#fix-hot-day) |
| `engine.mDotEngine`, `engine.sfcCR` | [equation for the take-off flow, with the thrust in cruise](limitations.md#err-engine-flow) | consumption in cruise about 20 % too high | [corrected](corrected-edition.md#fix-air-flow) |
| `engine.sfcCLIMB` | [the same value for every engine](limitations.md#err-climb-fuel) | consumption in climb 22 to 35 % too low | [corrected](corrected-edition.md#fix-climb-consumption) |
| `engine.bypassRatio`, not given | [wrong inversion of the diameter equation](limitations.md#care-bypass) | always 4.0 | [required](corrected-edition.md#checks-of-the-input) |

## References

- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold. With the engine data file on the website of the publisher.
- Kuhlmann, K. (2006). *Übungen im Fach Flugzeugbau.* RWTH Aachen. Not available for this check.
- Kurzke, J. *Achieving maximum thermal efficiency with the simple gas turbine cycle.* Not available for this check.
- Mattingly, J. D. (2006). *Elements of Propulsion: Gas Turbines and Rockets.* AIAA.
- Mattingly, J. D., Heiser, W. H., Pratt, D. T. (2002). *Aircraft Engine Design*, 2nd ed. AIAA.
- Raymer, D. P. (2018). *Aircraft Design: A Conceptual Approach*, 6th ed. AIAA.
- Roskam, J. (2018). *Airplane Design, Part II: Preliminary Configuration Design and Integration of the Propulsion System.* DARcorporation, Lawrence, Kansas.
