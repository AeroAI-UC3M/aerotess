# Model: masses and fuel

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Take-off fuel](corrected-edition.md#fix-take-off-fuel): `fuel.mFuelTO`
- [Consumption in climb](corrected-edition.md#fix-climb-consumption): `fuel.mFuelCLIMB`, `fuel.mFuelDESCENT`, `fuel.mFuelCLIMBAlternate`
- [Speed in climb and descent](corrected-edition.md#fix-climb-speed): `fuel.mFuelCLIMB`, `fuel.mFuelDESCENT`, `fuel.mFuelCLIMBAlternate`
- [Contingency fuel](corrected-edition.md#fix-contingency): `fuel.mFuelRES`
- [Maximum landing mass](corrected-edition.md#fix-landing-mass): `aircraft.mLM`
- [Nose landing gear](corrected-edition.md#fix-nose-gear): `aircraft.oEM`
- [Mass of the landing gear](corrected-edition.md#fix-gear-mass): `landingGear.mLandingGear`, `landingGear.mNoseGear`
- [Operator items](corrected-edition.md#fix-operator-items): `aircraft.oIM`
- [Fuselage that is not circular](corrected-edition.md#fix-fuselage-shape): `fuselage.mStructure`, if you give height and width
- [T-tail](corrected-edition.md#fix-t-tail): `htp.mHtp`, `vtp.mVtp`
- [Correction factors](corrected-edition.md#fix-factors): every calculated parameter that has a `factor` in the input

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} calculates the masses of an aircraft. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-on-this-page), and those of the whole program in [Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_masses.py <_static/downloads/check_model_masses.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_masses.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

The pages on [aerodynamics](model-aerodynamics.md), [propulsion](model-propulsion.md), [performance](model-performance.md), [tails and balance](model-stability.md) and [costs](model-costs.md) have the same form.

## How to read this page

**Names.** Each quantity has the name used in the input and output files, for example `wing.mWing`. The equations use the short symbols of the tables. Angles are entered in degrees; an equation that needs radians says so. `ln` is the natural logarithm.

**Constants.** The program uses g = 9.81 m/s2.

**Given or calculated.** A value given in the input as fixed is never recalculated. All others are recalculated in every iteration until the design no longer changes.

**Technology factor.** Every calculated parameter can carry a `factor`. In `legacy` the factor is applied twice to calculated values, so a factor of 0.9 acts as 0.81: use its square root there ([more](limitations.md#care-factor)).

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Checked in a second source** | The original is not public or was not available. The comparison was made with another publication, which is named. |
| **Not checked** | The program names a source that could not be obtained. |
| **Not stated** | The program gives no source. |

(mass-sum)=
## How the masses add up

| Quantity | Parameter | Definition in the program |
|---|---|---|
| Take-off mass | `aircraft.mTOM` | operating empty mass + mission fuel + payload |
| Operating empty mass | `aircraft.oEM` | wing + strut + horizontal tail + vertical tail + fuselage + main landing gear + engines + pylons + systems + operator items |
| Zero-fuel mass | `aircraft.mZFW` | operating empty mass + payload |
| Landing mass | `aircraft.mLM` | statistical relation, [below](#landing-mass) |
| Fuselage mass | `fuselage.mFuselage` | structure + furnishings |
| Payload | `payload.mPayload` | passengers + cargo |
| Mission fuel | `fuel.mFM` | take-off + climb + cruise + descent + reserve, [below](#fuel) |

All values are in kg.

**What these terms mean here.** The take-off mass is the mass needed for the design mission. The zero-fuel mass uses the design payload, not the structural limit of the aircraft. Certified maximum masses can therefore be higher.

**[Known error](limitations.md#err-nose-gear), [corrected](corrected-edition.md#fix-nose-gear).** The mass of the nose landing gear is calculated but not added to the operating empty mass.

**Source.** Component breakdown: *Luftfahrttechnisches Handbuch* (LTH). Checked in a second source: Pape (2018), p. 23, Eq. 2.17.

(landing-mass)=
### Maximum landing mass, `aircraft.mLM`

**What it calculates.** The landing mass as the zero-fuel mass plus a share of the fuel. The share falls with range, because long-range aircraft land with a small part of their take-off fuel.

```
mLM = mZFW + (0.2 + 0.9 * exp(-R / 1854)) * (mTOM - mZFW)
```

| Symbol | Parameter | Unit |
|---|---|---|
| R | `aircraft.desRange` | m (as used by the program; the source needs km) |
| mTOM, mZFW | `aircraft.mTOM`, `aircraft.mZFW` | kg |

**Valid for** ranges above 320 km, according to the source.

**Source.** Torenbeek (1982), p. 275, Eq. 8-2. Checked.

**[Known error](limitations.md#err-landing-mass), [corrected](corrected-edition.md#fix-landing-mass).** The reference length 1854 is in km, but the program inserts the range in metres. The exponential term is then always zero and the share is 0.2 for every aircraft. The source gives:

| Range, km | 1000 | 2000 | 4000 | 6000 | 10 000 |
|---|---|---|---|---|---|
| Share of the fuel, source | 0.72 | 0.51 | 0.30 | 0.24 | 0.20 |
| Share of the fuel, program | 0.20 | 0.20 | 0.20 | 0.20 | 0.20 |

The landing mass is too low, most of all for short ranges. The landing field length then comes out too short. If the landing field length is given, the wing comes out too small.

### Passengers and payload

```
mPax     = paxSeats * mSinglePax
mPayload = mPax + mCargo
```

| Parameter | Meaning | Value if not given |
|---|---|---|
| `payload.paxSeats` | number of seats | from the cabin, see below |
| `payload.mSinglePax` | passenger with baggage, kg | 95 for short range, 105 for medium and long range |
| `payload.mCargo` | additional cargo, kg | 0; if `mPayload` and `mPax` are both given, their difference |

Short range means a design range below 5550 km, medium range below 8325 km.

**Source of the passenger mass.** Berdowski et al. (2009), a survey for EASA. Partly checked, by automatic text extraction: Table 0.2 (p. 14) gives 88 kg for an average adult with hand baggage and 17 kg for a checked bag, together 105 kg. The value of 95 kg was not found there. The program also names an internal cabin tool of DLR, which is not public.

**Seats from the cabin.** Only used if `paxSeats` is not given:

```
paxSeats = g * f * lcabin * nPaxR * j
```

`lcabin` is the cabin length in m and `nPaxR` the number of seats abreast. The factors are: f = 0.9, 0.8 or 0.7 for short, medium or long range; g = 1.15, 1.0 or 0.85 for one, two or three classes; j = 1.4 for a fuselage diameter above 6.2 m, otherwise 1.
**Source.** Course notes, Airbus (2008), p. 13. Not checked.

## Structure

(wing-mass)=
### Wing, `wing.mWing`

**What it calculates.** The mass of the complete wing from tip to tip, with centre box, flaps, slats, ailerons and spoilers, but without systems.

```
f     = 353.9 * AR * (mTOM/S)^0.1699 * cos(2.178 * tc * ln(AR))
        / ( cos(phi) * exp(1.96e-7 * phi * AR^3.452 / tc^2.918) )
mWing = 0.0123 * f * S - 0.42 * f
```

| Symbol | Parameter | Unit |
|---|---|---|
| AR | `wing.aspectRatio` | - |
| S | `wing.refArea` | m2 |
| tc | `wing.tcAVG`, average thickness ratio | - |
| phi | `wing.phi25`, quarter-chord sweep | rad |
| mTOM | `aircraft.mTOM` | kg |

**Valid for** the domain of the study behind it (Böhnke 2015, p. 112, Table 4.5): a low wing with two wing-mounted engines, wing loading 450-750 kg/m2, sweep -40 to 40 deg, aspect ratio 6-13, taper ratio 0.2-0.6, thickness ratio 0.10-0.16.

**Source.** Böhnke (2015), p. 117, Eqs. 4.37 and 4.38. Checked. The equation was fitted by symbolic regression to finite-element results. Against separate verification points its mean error is -2.1 % with a standard deviation of 7.3 % (p. 118, Table 4.6). That is a comparison with another calculation, not with real wings.

**Notes**

- The thickness ratio of the study is the one at the wing root (p. 112). The program inserts the average, which is lower. This is a departure from the source; at 25 deg sweep it changes the mass by up to about 5 %.
- Taper ratio does not appear, because its effect was small in the study.
- **Do not use the equation to find the best aspect ratio.** For the wing of Case A, with a thickness ratio of 0.126 and 25 deg sweep, the mass grows up to an aspect ratio of about 12.5 and falls after that. The bend comes from the fit, not from the structure: with the same area and load, a real wing gets heavier when it gets more slender. For thinner wings the bend comes earlier, at 10.7 for a thickness ratio of 0.10, inside the domain of the study.
- **Do not use the equation to optimise the wing thickness.** At 25 deg sweep the mass has a maximum at a thickness ratio of about 0.10 for aspect ratio 8 and about 0.13 for aspect ratio 13. Below that value a thinner wing comes out lighter.

### Strut-braced wing, `wing.mWing` and `strut.mStrut`

Used only if the strut is active (`strut.active`).

```
mWing  = (1.144e-4 * AR^2 * mTOM - 76.91 * AR) / (AR*tc*eta - tw*eta - 7.698e-3 * AR)
         + 39.35 * S + 130.2 * phi * tc * S

mStrut = 0.02061845578 * phi * mTOM + 87.70552679 * eta * c * sqrt(AR*S)
         + S * eta * c * sqrt(AR*S) - 21790.78072 * phi * tc * eta
```

| Symbol | Parameter | Unit |
|---|---|---|
| eta | `strut.etaStrut`, spanwise position of the joint | - |
| c | `strut.depth`, strut chord divided by wing root chord | - |
| tw | `wing.twist` | deg |

The other symbols are those of [the wing](#wing-mass).

**Valid for** (Böhnke 2015, p. 126, Table 4.7): wing area 100-160 m2, take-off mass 60-90 t, sweep 5-20 deg, aspect ratio 12-17, tip twist -6 to 0 deg, thickness ratio 0.08-0.13, joint position 0.2-0.7, strut chord 0.1-0.2. The configuration has a high wing, a T-tail and engines on the rear fuselage. The comments in the program give partly different limits; the table of the thesis is the reference.

**Source.** Böhnke (2015), p. 127, Eqs. 4.39 and 4.40. Checked; the thesis prints the strut constants with fewer digits. The thesis itself rates the strut equation as less precise than the wing equation (p. 129).

**Note.** The edition `legacy` does not warn when an input lies outside these limits. `corrected` prints a line, with the limits written in the code: aspect ratio 12-17, thickness ratio 0.10-0.14, `wing.twist` -10 to -4 deg, sweep 10-25 deg, take-off mass 60-90 t, joint position 0.5-0.75, strut chord 0.1-0.2.

### Laws of the LTH handbook

Fuselage, tails, pylons, engines, systems, furnishings and operator items use the statistical laws of the LTH handbook for large civil jets with a take-off mass **above 40 t** (Dorbath and Gaida 2013, MA 401 12-01, Issue B). The program cites them as LTH UL-442.0(T); the constants are the same.

The handbook has a restricted circulation and was not available. All constants below were **checked in a second source**: Pape (2018), who reprints the equations and compares them with real aircraft. He finds deviations that are normally below 5 % and only in exceptional cases above 10 %.

### Fuselage structure, `fuselage.mStructure`

```
mStructure = 12.7 * (l*d)^1.2982 * (1 - (-0.008*(l/d)^2 + 0.1664*(l/d) - 0.8501)) * k
```

| Symbol | Parameter | Unit |
|---|---|---|
| l | `fuselage.lfus` | m |
| d | `fuselage.dfus` | m |
| k | 1 for engines on the wing; 1.2^0.367 = 1.069 for engines on the rear fuselage | - |

**Source.** Pape (2018), p. 17, Eq. 2.3. Checked in a second source. The factor k for rear engines cites LTH MA 508 12-02; not checked.

**Note.** The handbook has another factor for fuselages that are not circular, `max(height, width)/d`. The program sets it to 1, because it knows only circular fuselages.

### Horizontal tail, `htp.mHtp`

```
mHtp = 12.908 * Sh^1.1868 * (1 + (0.1 - tc)/tc)
```

Sh is `htp.refArea` in m2 and tc is `htp.tcAVG`.

**Source.** Pape (2018), p. 18, Eq. 2.6. Checked in a second source.

**[Known error](limitations.md#err-ttail), [corrected](corrected-edition.md#fix-t-tail).** For a T-tail (`htp.location` = 0) the program has another equation, `8.6068 * Sh^1.3047`, but its result is lost. The mass of the horizontal tail stays at zero and is missing in the empty mass. For a T-tail, give `htp.mHtp` as a fixed input ([more](limitations.md#err-ttail)).

### Vertical tail, `vtp.mVtp`

```
conventional tail:  mVtp = 25.056 * Sv^1.0033
T-tail:             mVtp = 6.8662 * Sv^1.3649
```

Sv is `vtp.refArea` in m2.

**Source.** Conventional tail: Pape (2018), p. 18, Eq. 2.8. Checked in a second source. T-tail: the program states that it was derived from data of six aircraft (C-5A, C-141, HFB 320, 727-200, DH.121, DHC-5). No publication is named; not checked.

### Landing gear, `landingGear.mLandingGear` and `landingGear.mNoseGear`

```
mLandingGear = kw * (18.1 + 0.131*mTOM^0.75 + 0.019*mTOM + 2.23e-5*mTOM^1.5)
mNoseGear    = kw * ( 9.1 + 0.082*mTOM^0.75              + 2.97e-6*mTOM^1.5)
```

mTOM is `aircraft.mTOM` in kg. In the program, kw is 1.08 for a low wing and 1.0 for a high wing. A wing is low unless a strut is active or `wing.location` is set to 1.

**Valid for** civil transport aircraft with retractable gear, main gear on the wing and nose gear on the fuselage.

**Source.** Torenbeek (1982), p. 282, Eq. 8-17 (with the wing factor), and p. 283, Table 8-6. Checked. All constants agree with the values for kilograms. The program names p. 282 for both.

**[Known errors](limitations.md#err-gear-wing), [corrected](corrected-edition.md#fix-gear-mass)**

- **The wing factor is reversed.** The source gives 1.0 for low wings and 1.08 for high wings. In the program, every low-wing aircraft gets a gear that is 8 % too heavy.
- The nose gear is not added to the [empty mass](#mass-sum). The two errors act in opposite directions.

### Pylons, `pylon.mPylon`

```
engines on the wing:           mPylon = n * 0.2648 * T^0.6517
engines on the rear fuselage:  mPylon = n * mEngine * 0.066 * 0.7 * dEngine
```

| Symbol | Parameter | Unit |
|---|---|---|
| n | `engine.nEngine` | - |
| T | `engine.thrustTOISA`, sea-level static thrust of one engine | N |
| mEngine | `engine.mEngine`, all engines together | kg |
| dEngine | `engine.dEngine` | m |

**Source.** Engines on the wing: Pape (2018), p. 20, Eq. 2.10, for box-beam pylons. Checked in a second source. Rear engines: the program states that the relation was derived from six aircraft and projects (F28, Fokker 70, Fokker 100, MPC 75, P316, P317). No publication is named; not checked.

**Possible error (rear engines).** `mEngine` already contains all engines and is multiplied by their number again. If the constant 0.066 was meant for one engine, the pylons of a twin are twice too heavy. This cannot be decided without the original data.

## Engines, systems and cabin

### Engines, `engine.mEngine`

**What it calculates.** The mass of **all** engines together, with nacelles, thrust reversers, bleed-air, engine-control and fuel systems.

```
mEngine = n * 0.2953 * T^0.8063
```

n is `engine.nEngine` and T is `engine.thrustTOISA` in N, for one engine.

**Source.** Pape (2018), p. 21, Eq. 2.12. Checked in a second source.

**Note.** Bypass ratio and year of design do not appear. The law cannot show the extra mass of an engine with a very high bypass ratio.

### Systems, `systems.mSystems`

**What it calculates.** Auxiliary power unit, hydraulics, air conditioning, de-icing, fire protection, flight controls, instruments, navigation, communication and electrical systems.

```
mSystems = 42.059 * (l*d)^0.9414
```

l and d are the fuselage length and diameter in m.

**Source.** Pape (2018), p. 21, Eq. 2.13. Checked in a second source.

**Note.** The mass depends on the size of the fuselage only. A change of the systems themselves, for example to electric actuation, has no effect. Use the technology factor for such studies.

### Furnishings, `fuselage.mFurn`

**What it calculates.** The fixed part of the cabin: insulation, linings, partitions, toilets, bins, cargo loading system, oxygen, lighting and water installation.

```
mFurn = 200 + 3.35 * (l*d)^1.3368
```

**Source.** Pape (2018), p. 22, Eq. 2.14. Checked in a second source. Not valid for business or VIP cabins.

### Operator items, `aircraft.oIM`

**What it calculates.** The removable part: seats, galley equipment, catering, water, emergency equipment, engine oil, unusable fuel, documents and crew.

```
one or two classes:  oIM = 32.907 * paxSeats^1.021
three classes:       oIM = 35.782 * paxSeats^1.1141
```

`paxSeats` is `payload.paxSeats`; the number of classes is `fuselage.nClasses` (default 2).

**Source.** Pape (2018), p. 23, Eqs. 2.15 and 2.16. Checked in a second source.

**Notes**

- The source separates the two equations by **range**: the first for short and medium range, the second for long range. The program separates them by the number of classes. A long-range aircraft with two classes therefore gets the lighter equation.
- Use the number of seats of the typical layout, not the certified maximum.
- With four or more classes the program calculates nothing: the value is 0 kg, and the total mass is too low. The program prints a warning.

(fuel)=
## Fuel

### Mission fuel, `fuel.mFM`

```
range given:          mFM = mFuelTO + mFuelCLIMB + mFuelCR + mFuelDESCENT + mFuelRES
take-off mass given:  mFM = mTOM - oEM - mPayload
```

If both are given, the second equation applies and the range is not enforced. If neither is given, the result has no meaning, even if the program converges. The program prints a warning.

**Method.** The program does not use the Breguet equation for the mission. In each segment it finds the thrust from the balance of forces and multiplies it by time and specific fuel consumption. The method was adapted from a performance tool of DLR (2011), which is not public; not checked. The program also cites the Airbus brochure *Getting to Grips with Aircraft Performance* (2002), pp. 129, 149, 159 and 174. Its table of contents confirms the chapters on cruise, climb, descent and fuel planning; the equations on the pages were not checked.

**Drag in all segments**

```
CL = m * g / (q * S)
CD = CD0 + k0 * CL + CL^2 / (pi * AR * e)          (cruise: + CDw)
D  = q * S * CD
```

| Symbol | Parameter | Unit |
|---|---|---|
| q | dynamic pressure of the segment | Pa |
| CD0, e | `aircraft.cD0`, `aircraft.oswald` | - |
| k0 | `wing.cDMINoffset` | - |
| CDw | `wing.cDw`, wave drag; only in cruise | - |

These drag terms contain errors too. They pass directly into the fuel. [Limitations](limitations.md) names them.

### Take-off, `fuel.mFuelTO`

```
mFuelTO = (120/3600) * thrustTO * sfcCR
```

Two minutes at take-off thrust. `engine.thrustTO` is in N for one engine; `engine.sfcCR` is the specific consumption in cruise, in kg/(N h).

**[Known errors](limitations.md#err-takeoff-fuel), [corrected](corrected-edition.md#fix-take-off-fuel)**

- The thrust is that of **one** engine. The fuel of the others is missing.
- The specific consumption is that of cruise. At take-off it is much lower: for modern turbofans of 80 kN or more, the ICAO engine emissions databank (Issue 27) gives about 0.024 to 0.040 kg/(N h).

The two errors act in opposite directions.

(fuel-climb)=
### Climb, `fuel.mFuelCLIMB`

From 1500 ft to cruise altitude. The program evaluates the thrust at both ends and takes the mean:

```
thrust at each end:  F = D + m * g * sin(gamma)     (CL is multiplied by cos(gamma))
mFuelCLIMB = (t/3600) * (F1 + F2)/2 * sfcCLIMB
```

| Symbol | Parameter | Value or unit |
|---|---|---|
| t | `aircraft.timeCLIMB` | s |
| gamma | `aircraft.gammaCLIMB` | deg |
| sfcCLIMB | `engine.sfcCLIMB` | 0.04 kg/(N h), fixed; source not stated |
| V1, lower end | `IASCLIMB * sigma` | m/s; `IASCLIMB` = 160 m/s |
| V2, upper end | true airspeed in cruise | m/s |

The mass is the take-off mass less take-off fuel at the lower end, and less climb fuel at the upper end. A lift coefficient outside 0 to 3 is replaced by 0.5.

**[Known error](limitations.md#err-climb-speed), [corrected](corrected-edition.md#fix-climb-speed).** True airspeed at the lower end is calculated as `V * sigma`, where sigma is the density ratio. The correct relation is `V / sqrt(sigma)`. The time of climb contains the same error.

(fuel-cruise)=
### Cruise, `fuel.mFuelCR`

**What it calculates.** Fuel for the cruise distance at constant altitude and speed, in steps of 10 km. The mass is reduced after each step.

```
per step:  dm = (10000 / V) / 3600 * D * sfcCR
```

V is the true airspeed in cruise in m/s and D the drag in N at the current mass. The first mass is the take-off mass less the fuel for take-off and climb. The distance is `aircraft.distCR`: design range less climb and descent.

If the mission fuel is given instead of the range, the cruise fuel is what remains after all other segments.

**[Known error](limitations.md#care-fixed-mass).** If only the take-off mass is given, without range and without mission fuel, the program calculates the cruise fuel from the distance and the distance from the cruise fuel. Neither fixes the other, and the resulting range has no meaning. Always give the range or the mission fuel.

**Notes**

- Altitude does not change during cruise. Real aircraft climb in steps as they get lighter and use less fuel.
- The last step is always complete, so the calculated distance is up to 10 km longer than required.

### Descent, `fuel.mFuelDESCENT`

```
mFuelDESCENT = (t/3600) * (Da + Db)/2 * sfcLOI
```

t is `aircraft.timeDESCENT` in s and `engine.sfcLOI` is fixed at 0.041 kg/(N h). Da and Db are the drag at cruise altitude and at 1500 ft.

**Note.** The thrust is set equal to the drag, as in level flight. In a real descent part of the drag is balanced by the weight and the engines run near idle. The descent fuel is therefore on the high side.

**[Known error](limitations.md#err-climb-speed), [corrected](corrected-edition.md#fix-climb-speed).** The airspeed error of [the climb](#fuel-climb) also applies here.

### Reserve, `fuel.mFuelRES`

```
mFuelRES = mFuelCLIMBAlternate + mFuelALT + mFuelLOI
```

| Part | Parameter | Method |
|---|---|---|
| Climb to 16 000 ft after a missed approach | `fuel.mFuelCLIMBAlternate` | as [the climb](#fuel-climb), from 1500 ft |
| Flight to the alternate airport | `fuel.mFuelALT` | as [the cruise](#fuel-cruise): 370 km at 16 000 ft and Mach 0.5, consumption of cruise, no wave drag |
| Holding, 30 minutes | `fuel.mFuelLOI` | Breguet equation for endurance, below |

```
mFuelLOI = (oEM + mPayload) * ( exp(1800 * (0.04/3600) * g / (CL/CD)) - 1 )
```

CL/CD is calculated at 16 000 ft and Mach 0.5, for the zero-fuel mass plus the holding fuel. The consumption of 0.04 kg/(N h) is fixed in this equation.

**Compared with operating rules.** The European rules ask for 30 minutes of holding at 1500 ft for turbine aircraft, and for contingency fuel, normally 5 % of the trip fuel (EASA, AMC to CAT.OP.MPA; read by automatic text extraction). The program holds at 16 000 ft and has [**no contingency fuel**](limitations.md#err-contingency) ([corrected](corrected-edition.md#fix-contingency)).

**[Known error](limitations.md#err-climb-speed), [corrected](corrected-edition.md#fix-climb-speed).** The airspeed error of [the climb](#fuel-climb) also applies to the climb to the alternate, at both ends.

### Tank capacity, `fuel.mFuelMAX`

**What it calculates.** The fuel that fits into the wing, treated as a truncated pyramid.

```
mFuelMAX = 775 * (2/3) * (b/2) * 0.32 * cr^2 * tcr
           * ( 1 + lambda^2 * tct/tcr + lambda * sqrt(tct/tcr) )
```

| Symbol | Parameter | Unit |
|---|---|---|
| b | `wing.span` | m |
| cr | `wing.cRoot` | m |
| lambda | `wing.taperRatio` | - |
| tcr, tct | thickness ratio at root and tip | - |
| 775 | fuel density | kg/m3 |
| 0.32 | share of the section used as tank | - |

**Source.** W. Heinze, *Entwerfen von Verkehrsflugzeugen II*, TU Braunschweig (2005), p. 169. Not checked. The form agrees with Torenbeek (1982), p. 449, Eq. B-12, checked. Written in his way for a simple tapered wing, the program has the constant 0.43 and Torenbeek 0.54, so the program gives 21 % less volume. Torenbeek calls his own accuracy "not very high".

**Note.** The tank volume does not limit the design. If the mission fuel `fuel.mFM` is larger than `fuel.mFuelMAX`, the program converges all the same and prints a warning.

## Known errors on this page

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `aircraft.mLM` | [range in m instead of km](limitations.md#err-landing-mass) | landing mass too low, mainly for short ranges | [corrected](corrected-edition.md#fix-landing-mass) |
| `landingGear.mLandingGear`, `mNoseGear` | [factors for low and high wing exchanged](limitations.md#err-gear-wing) | 8 % too heavy for low wings, 7 % too light for high wings | [corrected](corrected-edition.md#fix-gear-mass) |
| `aircraft.oEM` | [nose gear not added](limitations.md#err-nose-gear) | empty mass too low | [corrected](corrected-edition.md#fix-nose-gear) |
| `htp.mHtp` | [result lost for a T-tail](limitations.md#err-ttail) | mass of the horizontal tail missing | [corrected](corrected-edition.md#fix-t-tail) |
| `fuel.mFuelRES` | [no contingency fuel](limitations.md#err-contingency) | reserves too small | [corrected](corrected-edition.md#fix-contingency) |
| `fuel.mFuelTO` | [one engine only; cruise consumption](limitations.md#err-takeoff-fuel) | errors of opposite sign | [corrected](corrected-edition.md#fix-take-off-fuel) |
| `fuel.mFuelCLIMB`, `mFuelDESCENT`, `mFuelCLIMBAlternate` | [true airspeed `V*sigma` instead of `V/sqrt(sigma)`](limitations.md#err-climb-speed) | wrong time, thrust and fuel | [corrected](corrected-edition.md#fix-climb-speed) |
| `fuel.mFuelCR` | [take-off mass given without range or mission fuel: fuel and distance defined by each other](limitations.md#care-fixed-mass) | range without meaning | does not converge: give one of the two |
| `factor` of any parameter | [applied twice](limitations.md#care-factor) | a factor f acts as f^2 | [applied once](corrected-edition.md#fix-factors) |
| `pylon.mPylon`, rear engines | [number of engines possibly counted twice](limitations.md#lim-rear-pylon) | not decided | [the same](limitations.md#lim-rear-pylon) |

## References

- Airbus (2002). *Getting to Grips with Aircraft Performance.* Flight Operations Support and Line Assistance, Blagnac.
- Berdowski, Z., van den Broek-Serlé, F. N., Jetten, J. T., Kawabata, Y., Schoemaker, J. T., Versteegh, R. (2009). *Survey on standard weights of passengers and baggage.* Final report, EASA 2008.C.06, Zoetermeer.
- Böhnke, D. (2015). *A Multi-Fidelity Workflow to Derive Physics-Based Conceptual Design Methods.* Doctoral thesis, Technische Universität Hamburg-Harburg; DLR Forschungsbericht 2015-09.
- Dorbath, F., Gaida, U. (2013). *Large Civil Jet Transport (MTOM > 40 t): Statistical Mass Estimation.* Luftfahrttechnisches Handbuch, MA 401 12-01, Issue B. Restricted circulation; cited after Pape (2018).
- EASA. *Acceptable Means of Compliance and Guidance Material to Part-CAT*, CAT.OP.MPA, fuel policy.
- Heinze, W. (2005). *Entwerfen von Verkehrsflugzeugen II.* Lecture notes, TU Braunschweig. Not available for this check.
- ICAO. *Aircraft Engine Emissions Databank*, Issue 27 (2020), hosted by EASA.
- Pape, A. (2018). *Analyse der neuen LTH-Methode zur Massenschätzung von Flugzeugbaugruppen.* Project report, Hamburg University of Applied Sciences. DOI 10.15488/4285.
- Roskam, J. (2018). *Airplane Design, Part V: Component Weight Estimation.* DARcorporation, Lawrence, Kansas.
- Torenbeek, E. (1982). *Synthesis of Subsonic Airplane Design.* Delft University Press.
