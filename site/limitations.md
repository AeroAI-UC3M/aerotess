# Limitations

*En español: [Limitaciones](es/limitaciones.md).*

**Read this before you use a result.** AeroTESS is made for learning a method, for comparing alternatives and for seeing trends. **It is not validated. Do not use it for real design decisions.**

This page has three lists and a short check for every run. The lists are: what is weak in the edition `corrected`, which `aerotess run` uses if you say nothing; the inputs that need care, in both editions; and the known errors of the edition `legacy`, which gives the results of [the original program](about.md#acknowledgements).

(limits-of-the-corrected-edition)=
## What the corrected edition still does not do well

The edition `corrected` repairs [the errors that were found](corrected-edition.md) in the formulas of the original program. These weak points are left. Most of them hold for `legacy` too, often with other numbers; where `legacy` behaves in another way, the line says so.

| Weak point | Where you notice it |
|---|---|
| [**The engine thrust follows from the take-off field length**]{#lim-thrust} and from little else | In 33 real aircraft it lies between 0.65 and 1.31 times the real thrust. [If you know the thrust, give it](#care-thrust) |
| [**The fuel consumption hardly depends on the bypass ratio**]{#lim-bypass}: it falls by only 5 % from a bypass ratio of 4.5 to 12. In `legacy` it falls by 25 % in Case A: do not compare engines of two results from different editions | New engines use too much fuel in the program: about 23 % for two aircraft of the [comparison](comparison.md#comparison-weak). If you know the consumption in cruise, give `engine.sfcCR` |
| [**The tanks are too small**]{#lim-tanks} for most aircraft: the fuel did not fit in 19 of 23 airliners | The program prints a warning with the mission fuel and the volume of the tanks, `fuel.mFuelMAX`. The design keeps its fuel, but the payload-range diagram is cut to the tanks, and its points A, B and C do not belong to this design |
| [**The calculation has the engines on the wing too far forward**]{#lim-engine-position}, about 1 m in Case A and 3 m in the 747-400. In `legacy` it has them about 0.7 m too far aft in Case A | `engine.xEngine`, and a little the balance of the aircraft. In the CPACS file of `corrected` the engines hang at their right place on the wing, so they do not stand at `engine.xEngine` |
| [**The CPACS file holds at most two engines**]{#lim-more-engines}, one on each side | An aircraft with three or four engines is drawn with two. `aerotess view` and `aerotess export` say so. Masses, drag and thrust count all of them |
| [**The fuselage in the CPACS file is round**]{#lim-drawn-fuselage}, also when you give a height and a width that differ. And in a fuselage shorter than about 5 times its diameter, the nose and the tail overlap | Only the CPACS file. `aerotess view` and `aerotess export` say so. When nose and tail overlap, `aerotess export` writes no file |
| [**The mass of slender wings bends down**]{#lim-slender-wing}: in Case A it grows only up to an aspect ratio of about 12.5, and falls after that | A study of the aspect ratio finds no best value, or a wrong one. [Look at the study](python.md#study-the-aspect-ratio). `corrected` prints a line above 13 |
| [**There is no static margin**]{#lim-static-margin}. The tails are sized with statistical coefficients. `aircraft.static_margin` is a constant of the program, and `aircraft.posNP` leaves out the fuselage and the engines | Do not judge the stability of your aircraft with these two values |
| [The computed take-off field length]{#lim-field-length} leaves out the distance between lift-off and the safe climb speed | `aircraft.sTOFLISA`, and `aircraft.sTOFL` when you do not give it: 10 % too short on average for 22 airliners, from 0.61 to 1.30 times the real length, and far too long when the aircraft hardly climbs with a failed engine. In `legacy` they are far too long [for another reason](#err-v1-search). They size nothing |
| [Very heavy long-range aircraft]{#lim-heavy} lie outside the data of the formula for the wing mass | The empty mass is uncertain; that of the 747-400 comes out 22 % too high. `corrected` prints a line |
| [Small aircraft]{#lim-small}: the mass formulas were made for jets above 40 t | The masses are uncertain. `corrected` prints a line |
| [Rear engines]{#lim-rear-pylon}: the formula for the mass of the pylons may count the number of engines twice | `pylon.mPylon`. The data behind the formula are not published, so this is not decided |
| [The mass of the landing gear does not depend on the height of the wing]{#lim-gear-wing} (in `legacy` it does), and the mass of a strut is missing in the balance | Small |
| [The depreciation in the cost of ownership]{#lim-depreciation} looks wrong. Its source could not be read | `aircraft.COO`. The operating cost `aircraft.DOC` does not use it |

**When the program leaves the range of a formula, it says so in most cases.** Read the warnings of every run.

How far the results are from real aircraft is on the page [Comparison with real aircraft](comparison.md).

## Inputs that need care

Each line says for which edition it holds.

- [**Misspelled names**]{#care-names} and decimal commas *(both editions)* do not stop the run. The program prints [a warning](input.md#a-value-that-the-program-does-not-use) and goes on without your value.
- [**`factor`, the technology factor**]{#care-factor} *(differs)*. In `corrected` it multiplies a computed value once; next to a value that you give it is not used, and the program says so. In `legacy` it is applied twice to computed values: 0.8 acts as 0.64. For a reduction of 20 %, write the square root there, 0.894.
- [**Bypass ratio**]{#care-bypass}, `engine.bypassRatio` *(differs)*: always give it. Without it, `corrected` does not run, and `legacy` takes 4.0 and prints a warning. In both editions, the formula for the engine diameter was made for values from about 0 to 6. Newer engines have more, and there is no warning for this:
  check `engine.dEngine`, or give the diameter yourself.
- [**Cruise Mach number and altitude**]{#care-mach-altitude} *(both editions)*: always give `aircraft.machCR` and `aircraft.altCR`. Without a Mach number, the fuel consumption in cruise is zero; the program warns that the result is not possible. If you give the altitude as `atmosphere.hCR`, the program replaces it by 11 155 m and warns.
- [**Temperature**]{#care-temperature}, `atmosphere.deltaT` *(differs)*: without it the program takes a day 15 °C above the standard one. For the take-off this day is worse than a standard day, most of all in `legacy`, where the engine also [loses thrust](#err-hot-day). Give 0 when you compare with data for a standard day.
- [**Thrust**]{#care-thrust} *(differs)*: if you know the engine, give `engine.thrustTOISA`, the thrust of one engine in newtons at sea level on a standard day. In `corrected` this is enough. In `legacy` give `engine.thrustTO` as well: 0.896 times that value for the default temperature, or the same value if `atmosphere.deltaT` is 0.
  The take-off field length then no longer sizes the engine: check it separately.
- [**Cabin classes**]{#care-classes}, `fuselage.nClasses` *(both editions)*: without it the program takes two. With three classes the seats and the galleys are heavier: for three wide-body aircraft the empty mass is 8 to 10 % lower with two classes than with three. Above a design range of 8 000 km the program prints a line. `legacy` has no value for one class
  (it takes the law for two) and gives 0 kg for more than three.
- [**Contingency fuel**]{#care-contingency}, `fuel.fContingency` *(`corrected` only)*: a fraction, 0.05 for 5 %.
- [**Fixed take-off mass**]{#care-fixed-mass} *(differs)*: give the design range or the mission fuel too. Without them, `corrected` does not converge. `legacy` says `converged`, with a range that has no meaning.
- [**Short take-off field**]{#care-field-length} *(both editions)*: the computed thrust can become very high, and with it the engine mass and the empty mass. Compare the thrust-to-weight ratio with that of a similar aircraft. Below 1 006 m, `corrected` takes the thrust of 1 006 m and says so.
- [**Too many inputs**]{#care-too-many-inputs} *(both editions)*: if you fix area, span and aspect ratio together, wing area and landing field length, or mass, range and fuel, the program does not check that they agree. With a take-off mass that is too small, the mission fuel is negative; the run says `converged`, and a warning says that the result is not possible.
- [**Very small wings or low aspect ratios**]{#care-slats} *(both editions)*: the area of the slats, the moving parts at the front edge of the wing, can become negative.
- [**Twist of the wing**]{#care-twist}, `wing.twist` *(both editions)*: the angle of the wing tip to the fuselage, −2° if you give nothing. At the root the CPACS file has 4°, as a rotation of the whole wing. With a strut the meaning changes: the tip gets 4° plus `wing.twist`.
- [**Area of a tail**]{#care-tail-area} *(`legacy` only)*: if you give `htp.refArea` or `vtp.refArea`, give the aspect ratio of that tail too. With the area alone, `legacy` never converges. It prints a warning before it starts. In `corrected` the area is enough.
- [**T-tail**]{#care-ttail} *(`legacy` only)*: give the mass of the horizontal tail, `htp.mHtp`, as a fixed value, because `legacy` [loses it](#err-ttail).
- [**Wing shapes 2 and 4**]{#care-wing-shape}, `wing.LoD` *(both editions)*: the program writes no CPACS file for these wings, because the file would not be valid, and prints a warning. `aerotess view` cannot show them. Use the values in `aerotess.m`.

(known-errors-in-the-formulas)=
## Known errors of the edition `legacy`

This edition gives the results of the original program, errors included, so that old results can be repeated. The errors were found by reading the code and were checked. **The edition `corrected` does not have them:** the last column links to the correction. *Case A* is the first aircraft in [Examples](examples.md).
Each effect is that of one correction alone, made in `legacy`. The page [The corrected edition](corrected-edition.md) adds the corrections one after the other, so its numbers can be a little different.
The equations themselves, with their sources and errors, are on the pages on [masses and fuel](model-masses.md), [aerodynamics](model-aerodynamics.md), [propulsion](model-propulsion.md), [performance](model-performance.md), [tails and balance](model-stability.md) and
[costs](model-costs.md).

| What `legacy` computes wrongly | Where you notice it | In `corrected` |
|---|---|---|
| [**The Oswald factor lacks a term**]{#err-oswald}. This factor says how much drag the lift causes | **The lift-to-drag ratio in cruise is too high and the fuel too low.** With the correct formula, the ratio falls by 7 % and the fuel rises by 10 % in Case A. In nearly all other test designs the ratio falls by 1 % to 11 %, in one by 18 % | [Oswald factor](corrected-edition.md#fix-oswald-factor) |
| [The true airspeed in climb and descent is too low]{#err-climb-speed} | The climb takes too long: 40.6 minutes in Case A, and 25.5 with the correct formula. The fuel for climb and descent is too high | [Climb speed](corrected-edition.md#fix-climb-speed) |
| [The fuel price per kilogram is converted wrongly]{#err-fuel-price} | 0.41 $/kg instead of 0.64. The fuel cost is too low | [Price of fuel](corrected-edition.md#fix-fuel-price) |
| [The engine mass counts twice in the capital cost]{#err-engine-capital} | The capital cost is too high | [Price of the engines](corrected-edition.md#fix-engine-price) |
| [The aerodynamic forces in the take-off run are ten times too small]{#err-takeoff-run} | The take-off field length, but only when the program computes it | [Calculated field length](corrected-edition.md#fix-calculated-field-length) |
| [The neutral point is too far aft]{#err-neutral-point}. At this point the lift of the whole aircraft acts when its angle changes | 1.06 m in Case A. The aircraft looks more stable than it is | [Neutral point](corrected-edition.md#fix-neutral-point) |
| [The mean aerodynamic chord is placed at half its lateral position]{#err-mac-position}. This chord stands for the whole wing in the balance of the aircraft | The wing is too far aft, by about 3.3 m in Case A, and the tails are too large | [Mean chord](corrected-edition.md#fix-mean-chord) |
| [The mass of the nose gear is missing in the empty mass]{#err-nose-gear} | About 540 kg are missing in Case A | [Nose gear](corrected-edition.md#fix-nose-gear) |
| [The take-off fuel counts one engine only, with the fuel consumption of cruise]{#err-takeoff-fuel} | The two errors partly cancel | [Take-off fuel](corrected-edition.md#fix-take-off-fuel) |
| [The chord in the fuel tanks uses half of the half span]{#err-tank-chord} | The centre of gravity of the fuel is shifted | [Centres of gravity](corrected-edition.md#fix-centres-of-gravity) |
| [Small errors in the position of the tails]{#err-tail-position}: the rear edge is used instead of the front edge, the fin counts with half its height, and the dihedral moves the horizontal tail to the rear | With the correct positions, the take-off mass of Case A changes by less than 0.1 % | [Centres of gravity](corrected-edition.md#fix-centres-of-gravity) |
| [The drag of the flaps is divided by the flap area]{#err-flap-drag} | Almost no flap drag at take-off and landing | [Flap drag](corrected-edition.md#fix-flap-drag) |
| [The drag of the extended landing gear uses the mass of the gear, not the landing mass of the aircraft]{#err-gear-drag} | The drag of the extended gear is about ten times too small | [Gear drag](corrected-edition.md#fix-gear-drag) |
| [The engine is sized for a day 15 °C warmer than standard, with a loss of thrust that modern engines do not have up to that temperature]{#err-hot-day} | The engine thrust is 11.6 % larger than the take-off needs. Engines and pylons are heavier | [Hot day](corrected-edition.md#fix-hot-day) |
| [**With a T-tail, the mass of the horizontal tail is lost**]{#err-ttail}: it stays at zero | The aircraft is too light. In the T-tail of [Examples](examples.md#t-tail) about 620 kg are missing. With them, the take-off mass rises by about 1 200 kg | [T-tail](corrected-edition.md#fix-t-tail) |
| [The mass of the fuselage does not know the shape of the cross section]{#err-fuselage-shape} | Only when the fuselage is higher than wide, or wider than high | [Shape of the fuselage](corrected-edition.md#fix-fuselage-shape) |
| [The factors for low and high wings are exchanged in the mass of the landing gear]{#err-gear-wing} | The gear of an aircraft with a low wing is 8 % too heavy, about 230 kg in Case A. With a high wing it is 7 % too light | [Gear mass](corrected-edition.md#fix-gear-mass) |
| [The landing mass is computed with the range in metres, in a formula made for kilometres]{#err-landing-mass} | The landing mass is too low, most of all for short ranges. In Case A it is 2 % too low, and the landing field length comes out 55 m too short. If the landing field sizes the wing, the wing is too small | [Landing mass](corrected-edition.md#fix-landing-mass) |
| [The sweep of the front edge of the fin is too large]{#err-fin-sweep} | 41.4° instead of 36.1° in Case A, also in the CPACS file and in every picture. The areas of the tails change by less than 4 % in the three examples | [Tail geometry](corrected-edition.md#fix-tail-geometry) |
| [With the area of a tail alone, the aspect ratio of the tail comes out twice too large]{#err-tail-area} | The calculation does not converge; see [above](#care-tail-area) | [Tail geometry](corrected-edition.md#fix-tail-geometry) |
| [**The fuel consumption in cruise is about 20 % too high**]{#err-engine-flow} for a bypass ratio near 5. At a ratio of 12 it is 5 to 7 % lower than in `corrected`. The air flow of the engine is computed with a formula for take-off, but with the thrust in cruise | The mission fuel is too high. With the correct air flow alone, Case A needs 18 % less fuel and is 5 % lighter. The next two errors hide a part of this one | [Air flow](corrected-edition.md#fix-air-flow) |
| [The fuel consumption in climb is the same for every engine]{#err-climb-fuel}, 0.04 kg per newton and hour | It is 22 to 35 % too low, and so is the fuel for the climb | [Consumption in climb](corrected-edition.md#fix-climb-consumption) |
| [There is no contingency fuel]{#err-contingency}, although the rules demand it | The reserves are too small | [Contingency fuel](corrected-edition.md#fix-contingency) |
| [When the fuel is given and the range is computed, the drag uses the Oswald factor of the wing alone]{#err-cruise-time} | The payload-range diagram: its first point lies 57 km beyond the design range in Case A | [Cruise with a given fuel](corrected-edition.md#fix-cruise-time) |
| [The flaps give too little lift at take-off]{#err-takeoff-lift}: 0.6 for every aircraft, where published data give about 0.77 | The take-off asks for too much thrust, so the engines are too large. With 0.77, the take-off mass of Case A falls by 1.5 %. You can give your own value, `wing.flap.dCLmaxTO` | [Flap lift](corrected-edition.md#fix-flap-lift) |
| [The margins over the stall speed are old ones, 1.3 in the approach and 1.2 at take-off]{#err-stall-margins}. The maximum lift of the program is a value at 1 g, and 1.23 and 1.13 belong to it | With the correct margins, the landing field of Case A is 10 % shorter. If the landing field sizes the wing, the wing is too large | [Stall margins](corrected-edition.md#fix-stall-margins) |
| [On a hot day, the formula for the take-off field uses the pressure of the air instead of its density]{#err-takeoff-density} | At 30 °C the take-off asks for 5 % less thrust than the source of the formula. The loss of thrust on a hot day, above, acts in the opposite direction and is larger | [Air density](corrected-edition.md#fix-air-density) |
| [The computed take-off field length is not balanced]{#err-v1-search}. The program does not find the speed at which stopping and continuing after an engine failure need the same length | `aircraft.sTOFLISA`, and `aircraft.sTOFL` if you do not give it, are far too long: 3 047 m in Case A, where a balanced search gives 2 039 m. Do not use these two values. They size nothing | [Calculated field length](corrected-edition.md#fix-calculated-field-length) |
| [The fuel cost counts the reserves too]{#err-cost-reserves}, although a normal flight does not burn them | In Case A the fuel cost is 19 % too high for this reason. It nearly cancels the errors of the fuel price and of the capital cost: the total cost is about right, but the shares are wrong. In the maintenance cost a constant is 57.7 instead of 57.5: 0.2 € per flight | [Reserve fuel](corrected-edition.md#fix-reserve-fuel) |
| [In the CPACS file of a wing with a strut, the section at the strut has a wrong angle]{#err-strut-twist} | 1.2° instead of about 2.8° in the example with a strut. No other result uses it | [Strut section](corrected-edition.md#fix-strut-section) |
| [The lift coefficient of the take-off run uses the Oswald factor of the wing alone]{#err-roll-lift} | `aircraft.cLROLL` is 4 % too high in Case A. The other results of the examples do not change | [Best lift](corrected-edition.md#fix-best-lift) |
| [In the CPACS file, the chords at flaps, slats and ailerons differ from those of the wing]{#err-control-surfaces}, and a second slat is twice as long as it should be | Up to 10 % in the chord. With two slats on the outer wing, the program can stop while it writes the file | [Control surfaces](corrected-edition.md#fix-control-surfaces) |
| [In the CPACS file, the wing stands too far aft]{#err-drawn-wing}, by 17 % of its mean chord in Case A, and its dihedral is lost | The CPACS file, `aerotess view` and `aerotess export`, which tell you the distance. Area and sweep are right. No result in `aerotess.m` uses this position. The files of `corrected` from version 0.3 have the wing up to 3.2 m too far forward | [Place of the wing](corrected-edition.md#place-of-the-wing) |
| [Some shapes stop the program while it writes the CPACS file]{#err-file-parts}, for example `htp.LoD` 0 and 6 or `wing.LoD` 6 | You get no result at all | [Shapes in the file](corrected-edition.md#fix-file-parts) |

**These errors compensate each other.** With all corrections together, the fuel of Case A changes by only @{calc:editions.fuel.mFM|+1} % and the take-off mass by @{calc:editions.aircraft.mTOM|+1} %, although one correction, made alone, changes the fuel by up to 18 %. The engine thrust changes by @{calc:editions.engine.thrustTOISA|+0} %.
A reasonable total mass does not show that each part is reasonable.

`legacy` also [starts the calculation in a way](corrected-edition.md#fix-bounds) that often does not converge, most of all for wide-body aircraft: your input is then not necessarily wrong. Use `corrected`.

## What to check every time

1. **`converged` means that the numbers stopped changing,** not that the design is good.
2. **Read the warnings.** They name inputs that were not used, results that are not possible, and formulas that were used outside their range.
3. [**Some results move in steps.**]{#check-rounding} A small change in the input can cause a jump, for example at a range of [5 550 km](how-it-works.md#rules-that-make-steps). `legacy` also rounds the thrust-to-weight ratio to three decimals.
4. **Add up the masses.** Operating empty mass, payload and fuel must give the take-off mass.
5. **Compare with a similar real aircraft** and explain the differences. This is the most useful exercise. The [tutorial](tutorial.md#compare-with-a-real-aircraft) shows how.
