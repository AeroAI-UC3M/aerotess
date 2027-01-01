# The corrected edition

AeroTESS @{version} holds two editions of the calculation. **`legacy`** gives the results of the original program, errors included. **`corrected`**, the default, has the same method and the same inputs, with a few new ones; the errors that were found in its formulas are repaired.
This page lists every change: what the old program does, what is right, and where that is written.

**The calculation is the one of version 0.3.** Version 0.4 gives the same number for every quantity in `aerotess.m`. It changes only [the place of the wing in the drawing](#place-of-the-wing). So the [comparison with real aircraft](comparison.md), which was made with 0.3, holds for both.

Use `legacy` to repeat old results:

```sh
aerotess run design.xml --out results --edition legacy
```

Use `corrected` for everything else. **It is not a validated design tool.** A repaired formula is closer to its source, but one repair alone does not always bring the result closer to a real aircraft, because some errors of the old program cancelled each other.
What all of them together are worth is on the page [Comparison with real aircraft](comparison.md).

## How to read this page

Every change has a label.

| Label | Meaning |
|---|---|
| **Error** | The program departs from the source that it cites, from a definition, or from geometry. There is one right answer. |
| **Choice** | The old formula does what its author wanted. We replaced it because newer or better supported data exist. Another author could choose differently. |
| **Numerical** | A change of the calculation method, not of the physics. |

Some errors needed a new formula for the repair. The text then names it.

**Effect** is the change of the take-off mass, the empty mass and the fuel of *Case A*, the first aircraft in [Examples](examples.md), when this change is added to all changes above it. It was measured once for this page: the changes were switched on one after the other, in the order of the page. In another order, or for another aircraft, the numbers are
different. "No visible effect" means less than 0.05 % in all three.

A value that you fix in the input wins over a calculated one, in both editions. In the rare case that the program does not keep a value of yours, it prints a warning.

## Summary of the choices

Six changes are choices. If you compare your results with another method, look at these first.

| Choice | `legacy` | `corrected` |
|---|---|---|
| [Thrust on a hot day](#fix-hot-day) | falls by 10.4 % at 15 °C above standard | stays constant |
| [Flap lift at take-off](#fix-flap-lift) | 0.6 | 0.77 |
| [Thrust from the take-off field length](#fix-field-length-thrust) | line of Roskam | line of Takahashi |
| [Fuel consumption of the installed engine](#fix-installed-engine) | equal to that of the bare engine | 4 % higher |
| [Mass of the landing gear](#fix-gear-mass) | law of Torenbeek | law of the LTH handbook |
| [Operator items with one class](#fix-operator-items) | law for two classes | the same law with 0.845 times the seats |

## Start of the calculation

(fix-bounds)=
### Bounds in the first steps

**Numerical.** The mass depends on the thrust and the thrust on the mass. In the old program both can grow without limit in the first steps, and many large aircraft never converge. The corrected edition limits the take-off mass, the thrust-to-weight ratio and the fuel of every flight segment while it iterates. A run that ends on a limit is reported as not converged, with the name of the limit. *Source:* none; our own method.

**Effect:** no visible effect in this example. It acts where the old program does not converge, most of all in large aircraft: in a test with the old formulas, limits of this kind let 22 of 23 airliners converge instead of 9.

(fix-rounding)=
### Rounding of the thrust-to-weight ratio

**Numerical.** The old program rounds the required thrust-to-weight ratio to three decimals. A very small change of an input can then move the result by a full step. The corrected edition does not round. *Source:* none; our own method.

**Effect:** no visible effect in this example.

## Aerodynamics

(fix-oswald-factor)=
### Oswald factor

**Error.** This factor says how much drag the lift causes. It contains a term that grows with the zero-lift drag. The source multiplies this term by pi times the aspect ratio; the old program leaves that out. The lift-to-drag ratio comes out too high and the fuel too low. *Source:* Niţă and Scholz (2012), Eq. 39b.

**Effect:** take-off mass +2.6 %, empty mass +1.2 %, fuel +9.6 %. The lift-to-drag ratio in cruise falls from 19.0 to 17.6.

(fix-best-lift)=
### Best lift in the take-off run

**Error.** The best lift coefficient on the runway depends on the drag of the whole aircraft. The old program inserts the Oswald factor of the wing alone; the corrected edition uses that of the aircraft. *Source:* definition of the drag polar.

**Effect:** no visible effect in this example. `aircraft.cLROLL` is a value for information.

(fix-flap-drag)=
### Drag of the flaps

**Error.** The flap drag is a coefficient, but the old program divides it once more by the flap area, uses the flap span of one side of the wing and assumes a flap angle of 65° for landing. Almost no flap drag is left. The corrected edition uses the equation of Raymer with both sides of the wing. *Source:* Raymer (2018), Eq. 12.61.

**New inputs:** the flap angles `wing.flap.deltaTO` for take-off (20° if you give nothing) and `wing.flap.deltaL` for landing (40°).

**Effect:** no visible effect in this example. The drag coefficient of the flaps at take-off rises from 0.0022 to 0.0127. It acts where the climb after an engine failure sizes the engines, and not the take-off field.

(fix-gear-drag)=
### Drag of the landing gear

**Error.** The equation needs the mass of the aircraft; the old program inserts the mass of the landing gear. The drag comes out about ten times too small. The corrected edition uses an equation with the wing loading and the take-off mass. *Source:* Mair and Birdsall, as given by Sun et al. (2018), Eq. 7.

**Effect:** no visible effect in this example. The drag coefficient of the gear rises from 0.0027 to 0.0272. It acts where the climb with the gear down sizes the engines.

## Take-off and landing

(fix-hot-day)=
### Thrust on a hot day

**Choice.** The old program lets the thrust fall with temperature and makes the engine 11.6 % larger for a day 15 °C above standard. Current turbofans are flat-rated: they keep their take-off thrust up to about that temperature, so the corrected edition has no loss. *Source:* type-certificate data sheets of EASA for the Airbus A310, A340 and A380.

**Effect:** take-off mass −2.0 %, empty mass −2.7 %, fuel −2.0 %.

(fix-air-density)=
### Air density at the airport

**Error.** The relation for the take-off field length contains the density ratio of the air. The old program uses the pressure ratio, which does not change with temperature. On a hot day it asks for 5 % too little thrust. *Source:* Roskam, Part I, p. 98 and the example on p. 101.

**Effect:** take-off mass +1.0 %, empty mass +1.3 %, fuel +1.2 %.

(fix-flap-lift)=
### Flap lift at take-off

**Choice.** The old program adds 0.6 to the maximum lift coefficient, for every aircraft and without a source. Two textbooks give 60 to 80 % of the gain at landing. The corrected edition uses 0.77, which is 64 % of the gain at landing. *Source:* Raymer (2018), p. 415; Jenkinson et al. (1999), p. 167. Within this range the value was chosen with published field lengths of airliners.

**Effect:** take-off mass −1.6 %, empty mass −2.1 %, fuel −1.9 %. If you know a better value, give `wing.flap.dCLmaxTO`.

(fix-stall-margins)=
### Margins over the stall speed

**Error.** The old factors, 1.3 for the approach, 1.2 for the climb after take-off and 1.1 at lift-off, belong to an older definition of the stall speed. The program uses the stall in level flight, and to that belong 1.23 and 1.13. The rule gives no number for lift-off; 1.04 follows from the same conversion. *Source:* 14 CFR 25.107 and 25.125.

**Effect:** no visible effect in this example. The landing field length falls from 2 253 to 2 017 m. The change acts on the masses where the landing sizes the wing.

(fix-field-length-thrust)=
### Thrust from the take-off field length

**Choice.** The old program uses a line fitted to jets of the 1950s to 1970s. The corrected edition uses a newer line, which belongs to the same definition of the stall speed as the rest of the program and which its author compared with the flight manuals of transport jets. For fields longer than about 1 300 m it asks for less thrust. The line begins at 1 006 m: for a shorter field the program takes the thrust of 1 006 m and says so. *Source:* Takahashi (2025), Eq. 13, instead of Roskam, Part I, Eq. 3.8.

**Effect:** take-off mass −1.5 %, empty mass −2.0 %, fuel −1.8 %.

(fix-calculated-field-length)=
### Calculated take-off field length

**Error.** On the runway the old program uses 0.05 instead of 0.5 in the dynamic pressure, so lift and drag are ten times too small. It also misses the decision speed, at which stopping and continuing need the same distance, and its result is much too long. The corrected edition finds this speed by halving an interval and uses a realistic lift coefficient of 0.7 on the ground. *Source:* definition of the dynamic pressure; Jenkinson et al. (1999), p. 402, for the lift coefficient.

**Effect:** no visible effect in this example. The length `aircraft.sTOFLISA` falls from 2 777 to 2 054 m. It is only an output; no other result uses it.

## Engine and fuel

The first four changes belong together. The first one lowers the fuel, the other three raise it. A program with only one of them can be further from a real aircraft than the old one.

(fix-air-flow)=
### Air flow of the engine in cruise

**Error.** The equation gives the air flow at take-off, but the old program feeds it with the thrust in cruise. The consumption in cruise comes out about 20 % too high for a bypass ratio near 5. The corrected edition calculates the air flow at sea level and transfers it to the cruise altitude and Mach number. *Source:* our own fit to two published engine tables, Mattingly et al. (2002), Table C.3, and the engine data file of Jenkinson et al. (1999). It holds for a take-off thrust of 20 to 406 kN and a bypass ratio of 1.0 to 8.4; outside, the program prints a line.

**Effect:** take-off mass −3.6 %, empty mass −1.4 %, fuel −13.1 %.

(fix-climb-consumption)=
### Fuel consumption in climb

**Error.** The old program uses 0.04 kg per newton and hour for every engine. No source is given, and the value is 22 to 35 % too low. The corrected edition derives the consumption in climb from that in cruise. *Source:* Mattingly et al. (2002), Eq. 3.54.

**Effect:** take-off mass +1.6 %, empty mass +0.6 %, fuel +6.6 %.

(fix-contingency)=
### Contingency fuel

**Error.** The reserves of the old program contain the flight to another airport and the holding, but not the contingency fuel that the rules demand. The corrected edition adds 5 % of the trip fuel, and at least the fuel for five minutes of holding. *Source:* EASA, AMC1 CAT.OP.MPA.181(c).

**New input:** `fuel.fContingency`, the share of the trip fuel (0.05 if you give nothing).

**Effect:** take-off mass +1.4 %, empty mass +0.5 %, fuel +5.3 %.

(fix-installed-engine)=
### Installed engine

**Choice.** The old program uses the consumption of an engine on a test stand. In the aircraft the engine also delivers air and electric power, and its intake has losses. The corrected edition divides the calculated consumption by 0.96. *Source:* Torenbeek (1982), p. 153.

**Effect:** take-off mass +1.2 %, empty mass +0.5 %, fuel +4.4 %.

(fix-take-off-fuel)=
### Take-off fuel

**Error.** The old program counts the fuel of one engine and uses the consumption in cruise. Both are wrong, and they nearly cancel for a twin. The corrected edition counts all engines and takes the consumption at take-off from measured data, as a function of the bypass ratio. *Source:* ICAO engine emissions databank, issue 27.

**Effect:** take-off mass +0.1 %, fuel +0.3 %; no visible effect on the empty mass.

(fix-climb-speed)=
### Speed in climb and descent

**Error.** The true airspeed is the indicated airspeed divided by the square root of the density ratio. The old program multiplies by the density ratio, and it also averages the two speeds wrongly. The climb takes too long and burns too much fuel. *Source:* Raymer (2018), p. 969.

**Effect:** take-off mass −2.3 %, empty mass −0.9 %, fuel −8.3 %.

(fix-cruise-time)=
### Cruise with a given fuel

**Error.** When the fuel is given and the range is wanted, the old program calculates the drag with the Oswald factor of the wing alone, and not with that of the aircraft. The [payload-range diagram](output.md#the-payload-range-diagram) is made this way, so its point with the payload and the fuel of the design has not the design range. The corrected edition uses the factor of the aircraft. *Source:* definition of the drag polar.

**Effect:** no visible effect in this example. The change acts on the payload-range diagram and on designs with a given mission fuel. Case A has a design range of 4 100 km. Point A of its diagram lies at @{calc:legacy_case_a.point_a|0} km in `legacy` and at @{calc:case_a.point_a|0} km in `corrected`; the rest comes from the steps of the calculation.

## Masses

(fix-landing-mass)=
### Maximum landing mass

**Error.** The share of the fuel that is still on board at landing falls with the range. The source needs the range in kilometres; the old program inserts metres, and the share becomes 0.2 for every aircraft. The landing mass is too low, most of all for short ranges. *Source:* Torenbeek (1982), p. 275, Eq. 8-2.

**Effect:** no visible effect in this example. The landing mass rises from 70 458 to 72 169 kg. The change acts on the other masses where the landing sizes the wing.

(fix-nose-gear)=
### Nose landing gear

**Error.** The old program calculates the mass of the nose gear but does not add it to the empty mass. The corrected edition adds it. *Source:* definition of the empty mass.

**Effect:** take-off mass +0.4 %, empty mass +0.7 %, fuel +0.2 %. This step also puts the exchanged factors of the next section right.

(fix-gear-mass)=
### Mass of the landing gear

**Choice.** The wing and fuselage laws of the program already contain the fittings of the landing gear, and the law of Torenbeek most likely counts them a second time. The corrected edition uses the gear law of the same handbook as the other groups, with 10 % of the mass in the nose gear and 90 % in the main gear. *Source:* LTH handbook, as reprinted in Pape (2018), Eq. 2.9.

**Note:** the old program also has an error here. The factors for low and high wings are exchanged, which makes the gear 8 % too heavy for a low wing (Roskam, Part V, p. 82). The new law has no such factor. It holds for jets above 40 t; below, the program prints a line.

**Effect:** take-off mass −0.7 %, empty mass −1.1 %, fuel −0.5 %.

(fix-operator-items)=
### Operator items

**Choice.** Operator items are, for example, seats, galleys, water and crew. The old program uses the law for two classes also for a single class, where more seats fit into the same cabin, and gives 0 kg for more than three classes. The corrected edition inserts 0.845 times the seats for a single class, the mean ratio of two-class to single-class seats of 18 aircraft types, and uses the law for three classes above three. *Source:* Pape (2018), Eqs. 2.15 and 2.16; aircraft data file of Jenkinson et al. (1999).

**Effect:** no visible effect in this example. It has two classes; the change acts on cabins with one class or with more than three. In both editions, [give the number of classes](limitations.md#care-classes).

(fix-fuselage-shape)=
### Fuselage that is not circular

**Error.** For a fuselage that is higher than wide, the law needs the mean of height and width as diameter and a factor for the shape. The old program sets this factor to 1. The corrected edition uses both parts of the law. *Source:* Pape (2018), Eqs. 2.3 and 2.4.

**New inputs:** `fuselage.height` and `fuselage.width`. Give both or none; without them nothing changes.

**Effect:** no visible effect in this example. The change acts when you give height and width.

(fix-t-tail)=
### T-tail

**Error.** With a T-tail the old program calculates the mass of the horizontal tail and loses the result: the mass stays at zero. The corrected edition uses the law of the conventional tail, and it makes the fin heavier, because the fin carries the horizontal tail. *Source:* Torenbeek (1982), p. 282, for the factor of the fin.

**Effect:** no visible effect in this example. The change acts on aircraft with a T-tail; see the [example](examples.md#t-tail).

(fix-factors)=
### Correction factors

**Error.** You can multiply a calculated parameter by a factor. The old program applies the factor twice, so that 0.9 acts like 0.81. The corrected edition applies it once. A factor next to a value that you fix is not used, and the program says so. *Source:* description of the input.

**Effect:** no visible effect in this example. The change acts when your input has a factor.

## Tails, positions and stability

(fix-tail-geometry)=
### Aspect ratio and sweep of the tails

**Error.** A fin has one side, a wing has two, and the old program mixes the two. A tail area alone gives twice the right aspect ratio and no convergence, and the leading edge of the fin is swept too much. The corrected edition uses one definition everywhere. *Source:* geometry.

**Effect:** no visible effect in this example.

(fix-mean-chord)=
### Position of the mean chord

**Error.** The old program puts the mean aerodynamic chord of the wing at half its distance from the centre line; the tails have the same error. The wing then ends up too far to the rear and the tails too large. *Source:* Raymer (2018), p. 74, Fig. 4.17.

**Effect:** take-off mass −0.7 %, empty mass −0.7 %, fuel −1.6 %. The wing moves forward by 3.3 m, and both tails become smaller.

(fix-wing-position)=
### Position of the wing

**Numerical.** The old program moves the wing along the fuselage until the rearmost centre of gravity lies between 30 and 32 % of the mean chord, and stops there. The final position then depends on the start of the calculation. The corrected edition has one target, 30 %, so that there is one solution. *Source:* none; our own method.

**Effect:** fuel +0.1 %; no visible effect on the take-off mass and the empty mass.

(fix-centres-of-gravity)=
### Centres of gravity

**Error.** Five small errors of geometry are repaired. The chords at the fuel tanks are calculated with half the span; the tails use the sweep of the trailing edge instead of the leading edge; the height of the fin is halved; the distance to its mean chord is subtracted once too often; and the dihedral of the horizontal tail moves it to the rear instead of upwards. *Source:* geometry; Jenkinson et al. (1999), p. 148.

**Effect:** take-off mass +0.1 %, empty mass +0.1 %, fuel +0.2 %.

(fix-neutral-point)=
### Neutral point

**Error.** The old program adds a quarter of the mean chord twice. The neutral point lies too far to the rear and the aircraft looks more stable than it is. *Source:* Raymer (2018), p. 592, Eq. 16.9.

**Effect:** no visible effect in this example. `aircraft.posNP` is only an output. It moves forward by 1.06 m.

## Costs

The three changes belong together, because the errors nearly cancel in the total: with all three, the operating cost `aircraft.DOC` of Case A changes only from 5 337 to 5 321 € per flight hour.

(fix-fuel-price)=
### Price of fuel

**Error.** A price per litre must be divided by the density to give a price per kilogram. The old program multiplies, and the fuel is 35 % too cheap. *Source:* units.

**Effect:** no visible effect in this example. The operating cost rises by 10.3 %.

(fix-engine-price)=
### Price of the engines

**Error.** The old program multiplies the mass of all engines by the number of engines. The capital cost is too high. *Source:* the engine law already gives the mass of all engines.

**Effect:** no visible effect in this example. The operating cost falls by 3.9 %.

(fix-reserve-fuel)=
### Reserve fuel

**Error.** The old program charges the reserve fuel on every flight, although it normally stays in the tanks. The corrected edition charges the fuel that is burnt, for the fuel cost and for the emission trade. A constant of the maintenance cost changes at the same time, from 57.7 to the 57.5 € per flight of the sources. *Source:* definition of the trip fuel; for the constant, the references on the page about [costs](model-costs.md#references).

**Effect:** no visible effect in this example. The operating cost falls by 5.9 %.

## CPACS file

These three changes act on the file `toolOutput_cpacs3.xml` and on the picture of `aerotess view`. They change no other result.

(fix-strut-section)=
### Wing with a strut

**Error.** The angle of the wing section at the strut is interpolated from zero instead of from the angle of the wing root. *Source:* geometry.

**Effect:** no visible effect in this example.

(fix-control-surfaces)=
### Flaps, slats and ailerons

**Error.** The chord of the wing at the end of a flap, a slat or an aileron is calculated with a wrong width of the fuselage and can differ by up to 10 % from the wing in the same file. When the outer wing has two slats, the second one is twice as long as it should be and can end beyond the wing tip; the program then stops. *Source:* geometry.

**Effect:** no visible effect in this example on the masses and the fuel.

(fix-file-parts)=
### Shapes that the file cannot hold

**Error.** With some values of `LoD`, the level of detail of a wing or a tail, the old program stops with an error while it writes the file, and you get no result. The corrected edition leaves out this part of the aircraft and finishes. `aerotess.log` says what is missing. *Source:* none; a defect of the software.

**Effect:** no visible effect in this example.

(place-of-the-wing)=
## Place of the wing in the CPACS file, since version 0.4

This correction is not one of the changes above. It acts on the drawing alone, and no number in `aerotess.m` changes.

The old program draws the sweep of the wing from the side of the fuselage, but calculates with a sweep that starts in the middle. So the drawn wing does not stand where the calculation has it. It also turns the whole wing about its root to give it an angle of 4° to the fuselage. A swept wing lies behind this axis,
so its tip goes down, and the dihedral is lost. In the files of `corrected` from version 0.3 the wing stood up to 3.2 m too far forward, and the drawn front edge had almost no dihedral or a negative one. Wings with a strut kept theirs.

Now the quarter point of the drawn mean chord is at `wing.xMAC25`, and the front edge has the dihedral of `wing.dihedral`. The strut and the engines on the wing moved with it. The area, the span, the fuselage and the tails are as before. *Source:* geometry; the position is the one of the calculation.

We compared both versions on 136 inputs: `aerotess.m`, `statuses.csv` and `PRpoints.csv` are the same, byte for byte. In every file with a wing, it stands within 2 cm of its place. The edition `legacy` keeps [its drawing](limitations.md#err-drawn-wing).

## Checks of the input

These are not changes of a formula, but you notice them:

- `corrected` does not run without `engine.bypassRatio`. `legacy` takes 4.0 and prints a warning.
- `corrected` prints a line when the wing lies outside the range of the formula for its mass, and when another formula leaves its range.
- Both editions print a line when the design range is above 8 000 km and the number of cabin classes is not given.

## All changes together

| Case A | `legacy` | `corrected` | Change |
|---|---:|---:|---:|
| Take-off mass | @{legacy_case_a:aircraft.mTOM|0} kg | @{case_a:aircraft.mTOM|0} kg | @{calc:editions.aircraft.mTOM|+1} % |
| Operating empty mass | @{legacy_case_a:aircraft.oEM|0} kg | @{case_a:aircraft.oEM|0} kg | @{calc:editions.aircraft.oEM|+1} % |
| Mission fuel | @{legacy_case_a:fuel.mFM|0} kg | @{case_a:fuel.mFM|0} kg | @{calc:editions.fuel.mFM|+1} % |
| Lift-to-drag ratio in cruise | @{legacy_case_a:aircraft.loDCR|1} | @{case_a:aircraft.loDCR|1} | @{calc:editions.aircraft.loDCR|+1} % |
| Thrust of one engine, sea level, standard day | @{legacy_case_a:engine.thrustTOISA/1000|1} kN | @{case_a:engine.thrustTOISA/1000|1} kN | @{calc:editions.engine.thrustTOISA|+1} % |
| Operating cost per flight hour | @{legacy_case_a:aircraft.DOC|0} € | @{case_a:aircraft.DOC|0} € | @{calc:editions.aircraft.DOC|+1} % |

(not-changed)=
## What was not changed

These points are left. Each one links to its line in [Limitations](limitations.md).

- **The engine thrust** still follows [from the take-off field length](limitations.md#lim-thrust) and from little else.
- **The cycle of the engine.** Since [the change of the air flow](#fix-air-flow), the consumption [hardly depends on the bypass ratio](limitations.md#lim-bypass): it falls by 5 % from a ratio of 4.5 to 12, in `legacy` by 25 %.
- **The formula for the volume of the tanks.** It gives [too little volume](limitations.md#lim-tanks) for most aircraft.
- **The position of engines on the wing.** The calculation has them [too far forward](limitations.md#lim-engine-position). The CPACS file has them at the right place.
- **The shape of the fuselage in the CPACS file.** It is [always round](limitations.md#lim-drawn-fuselage).
- **The number of engines in the CPACS file.** It holds [at most two](limitations.md#lim-more-engines).
- **The static margin.** There is [no calculation of it](limitations.md#lim-static-margin).
- **The distance between lift-off and the safe climb speed** is missing in the [calculated field length](limitations.md#lim-field-length).
- **The formula for the wing mass.** It was made for a wing loading of 450 to 750 kg/m²; [very heavy long-range aircraft](limitations.md#lim-heavy) lie above.
- **The same formula for slender wings.** Above an aspect ratio of about 12 the mass [no longer grows](limitations.md#lim-slender-wing).
- **The mass formulas of the handbook** were made for jets above 40 t: see [small aircraft](limitations.md#lim-small).
- **The pylon mass of rear engines** looks wrong, but [its data are not published](limitations.md#lim-rear-pylon).
- **The height of the wing** has [no effect on the landing gear](limitations.md#lim-gear-wing).
- **The depreciation in the cost of ownership** looks wrong, but [its source could not be read](limitations.md#lim-depreciation).

## References

- 14 CFR Part 25, *Airworthiness Standards: Transport Category Airplanes*, sections 25.107 and 25.125.
- EASA, *Easy Access Rules for Air Operations*, AMC1 CAT.OP.MPA.181.
- EASA, *Type-Certificate Data Sheets* A.015 (Airbus A340), A.110 (Airbus A380) and A.172 (Airbus A300 and A310).
- ICAO, *Aircraft Engine Emissions Databank*, issue 27.
- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold. With the data files on the website of the publisher.
- Mattingly, J. D., Heiser, W. H., Pratt, D. T. (2002). *Aircraft Engine Design*, 2nd ed. AIAA.
- Niţă, M., Scholz, D. (2012). *Estimating the Oswald Factor from Basic Aircraft Geometrical Parameters.* Deutscher Luft- und Raumfahrtkongress 2012.
- Pape, A. (2018). *Analyse der neuen LTH-Methode zur Massenschätzung von Flugzeugbaugruppen.* HAW Hamburg. It reprints and checks the laws of the LTH handbook (Dorbath 2013), which has a restricted circulation.
- Raymer, D. P. (2018). *Aircraft Design: A Conceptual Approach*, 6th ed. AIAA.
- Roskam, J. (2018). *Airplane Design, Part I: Preliminary Sizing of Airplanes*, and *Part V: Component Weight Estimation.* DARcorporation, Lawrence, Kansas.
- Sun, J., Hoekstra, J. M., Ellerbroek, J. (2018). *Aircraft Drag Polar Estimation Based on a Stochastic Hierarchical Model.* Eighth SESAR Innovation Days, Salzburg.
- Takahashi, T. T. (2025). Development of improved empirical take-off equations. *Aerospace* 12, 695.
- Torenbeek, E. (1982). *Synthesis of Subsonic Airplane Design.* Delft University Press.
