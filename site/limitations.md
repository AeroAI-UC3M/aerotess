# Limitations

*En español: [Limitaciones](es/limitaciones.md).*

**Read this before you use a result.** AeroTESS reproduces [an older program](about.md#acknowledgements) for conceptual design, including its errors. So you can compare the two. It does **not** mean that a result
looks like a real aircraft.

Use AeroTESS to learn the method, to compare alternatives and to see trends. Do not use it for real design decisions.

## Known errors in the formulas

They were found by reading the code and were checked. A later version will correct them. In version @{version} they are all still there. *Case A* is the first aircraft in [Examples](examples.md).
The equations themselves, with their sources and errors, are on the pages on [masses and fuel](model-masses.md), [aerodynamics](model-aerodynamics.md), [propulsion](model-propulsion.md), [performance](model-performance.md), [tails and balance](model-stability.md) and
[costs](model-costs.md).

| What is computed wrongly | Where you notice it |
|---|---|
| [**The Oswald factor lacks a term**]{#err-oswald}. This factor says how much drag the lift causes | **The lift-to-drag ratio in cruise is too high and the fuel too low.** With the correct formula, the ratio falls by 7 % and the fuel rises by 10 % in Case A. In other designs the ratio falls by 1 % to 11 % |
| [The true airspeed in climb and descent is too low]{#err-climb-speed} | The climb takes too long: 40.6 minutes in Case A, and 25.5 with the correct formula. The fuel for climb and descent is too high |
| [The fuel price per kilogram is converted wrongly]{#err-fuel-price} | 0.41 $/kg instead of 0.64. The fuel cost is too low |
| [The engine mass counts twice in the capital cost]{#err-engine-capital} | The capital cost is too high |
| [The aerodynamic forces in the take-off run are ten times too small]{#err-takeoff-run} | The take-off field length, but only when the program computes it |
| [The neutral point is too far aft]{#err-neutral-point}. At this point the lift of the whole aircraft acts when its angle changes | 1.06 m in Case A. The aircraft looks more stable than it is |
| [The mean aerodynamic chord is placed at half its lateral position]{#err-mac-position}. This chord stands for the whole wing in the balance of the aircraft | The wing is too far aft, by about 3.4 m in Case A, and the tails are too large |
| [The mass of the nose gear is missing in the empty mass]{#err-nose-gear} | About 540 kg are missing in Case A |
| [The take-off fuel counts one engine only, with the fuel consumption of cruise]{#err-takeoff-fuel} | The two errors partly cancel |
| [The chord in the fuel tanks uses half of the half span]{#err-tank-chord} | The centre of gravity of the fuel is shifted |
| [Small errors in the position of the tails]{#err-tail-position}: the rear edge is used instead of the front edge, the fin counts with half its height, and the dihedral moves the horizontal tail to the rear | With the correct positions, the take-off mass of Case A changes by less than 0.1 % |
| [The drag of the flaps is divided by the flap area]{#err-flap-drag} | Almost no flap drag at take-off and landing |
| [The drag of the extended landing gear uses the mass of the gear, not the landing mass of the aircraft]{#err-gear-drag} | The drag at take-off and landing is about ten times too small |
| [The engine is sized for a day 15 °C warmer than standard, with a loss of thrust that modern engines do not have up to that temperature]{#err-hot-day} | The engine thrust is 11.6 % larger than the take-off needs. Engines and pylons are heavier |
| [**With a T-tail, the mass of the horizontal tail is lost**]{#err-ttail}: it stays at zero | The aircraft is too light. In the T-tail of [Examples](examples.md#t-tail) about 620 kg are missing. With them, the take-off mass rises by about 1 200 kg |
| [The factors for low and high wings are exchanged in the mass of the landing gear]{#err-gear-wing} | The gear of an aircraft with a low wing is 8 % too heavy, about 230 kg in Case A. With a high wing it is 7 % too light |
| [The landing mass is computed with the range in metres, in a formula made for kilometres]{#err-landing-mass} | The landing mass is too low, most of all for short ranges. In Case A it is 2 % too low, and the landing field length comes out 55 m too short. If the landing field sizes the wing, the wing is too small |
| [The sweep of the front edge of the fin is too large]{#err-fin-sweep} | 41.4° instead of 36.1° in Case A, also in the CPACS file and in every picture. The areas of the tails change by less than 4 % in the three examples |
| [**The fuel consumption in cruise is about 20 % too high**]{#err-engine-flow}. The air flow of the engine is computed with a formula for take-off, but with the thrust in cruise | The mission fuel is too high. With the correct air flow, Case A needs 18 % less fuel and is 5 % lighter. Other gaps hide a part of this error: the consumption in climb is probably too low, and there is no contingency fuel. If you know the engine, give `engine.sfcCR` |
| [The flaps give too little lift at take-off]{#err-takeoff-lift}: 0.6 for every aircraft, where published data give about 0.77 | The take-off asks for too much thrust, so the engines are too large. With 0.77, the take-off mass of Case A falls by 1.5 %. You can give your own value, `flap.dCLmaxTO` |
| [The margins over the stall speed are old ones, 1.3 in the approach and 1.2 at take-off]{#err-stall-margins}. The maximum lift of the program is a value at 1 g, and 1.23 and 1.13 belong to it | With the correct margins, the landing field of Case A is 10 % shorter. If the landing field sizes the wing, the wing is too large |
| [On a hot day, the formula for the take-off field uses the pressure of the air instead of its density]{#err-takeoff-density} | At 30 °C the take-off asks for 5 % less thrust than the source of the formula. The loss of thrust on a hot day, above, acts in the opposite direction and is larger |
| [The computed take-off field length is not balanced]{#err-v1-search}. The program does not find the speed at which stopping and continuing after an engine failure need the same length | `aircraft.sTOFLISA`, and `aircraft.sTOFL` if you do not give it, are far too long: 3 047 m in Case A, where a balanced search gives 2 039 m. Do not use these two values. They size nothing |
| [The fuel cost counts the reserves too]{#err-cost-reserves}, although a normal flight does not burn them | In Case A the fuel cost is 19 % too high for this reason. It nearly cancels the errors of the fuel price and of the capital cost: the total cost is about right, but the shares are wrong. In the maintenance cost a constant is 57.7 instead of 57.5: 0.2 € per flight |
| [In the CPACS file of a wing with a strut, the section at the strut has a wrong angle]{#err-strut-twist} | 1.2° instead of about 2.7° in the example with a strut. No other result uses it |
| [The lift coefficient of the take-off run uses the Oswald factor of the wing alone]{#err-roll-lift} | `aircraft.cLROLL` is 4 % too high in Case A. The other results of the examples do not change |

**These errors compensate each other.** With the corrections that were measured together so far, Case A changes like this: take-off mass +1.6 %, fuel +4 %, lift-to-drag ratio −6 %, horizontal tail area −12 %, vertical tail area −16 %, direct
operating cost +12 %. A reasonable total mass does not show that each part is reasonable. These figures can still change: two corrections are not finished, and the last twelve errors of the table are not included.

## Comparison with real aircraft

Version @{version}, with the known errors of the table above, was run for 23 Airbus and Boeing aircraft on a standard day, each at the design point of its payload-range chart. Field length, payload, range and masses come from the documents of the
manufacturers; for the three A340 the design point comes from a book. The other inputs were compared with published documents, but not all of them were changed: the wing thickness and the cruise altitude of most aircraft are those of
older project files. With the values of the documents, the same number of designs converge and the averages change by less than one percentage point. **This is an indication, not a validation:** for some inputs no document was found.

| | thrust computed by the program | real thrust given |
|---|---|---|
| **Designs that converge** | **9 of 23** | **16 of 23** |
| Operating empty mass, error of those that converge | +7 % on average, from −3 % to +14 % | +3 % on average, from −6 % to +14 % |
| Take-off mass, error of those that converge | +4 % on average, from −3 % to +9 % | +1 % on average, from −5 % to +4 % |
| Computed thrust divided by real thrust | from 0.93 to 1.54 | – |

- **It is common that a run does not converge, and your input is not necessarily wrong.** With the computed thrust, none of the eleven wide-body aircraft converged, and three smaller ones did not either (737-200, 737-400, 757-200). A later version
  will start the calculation in a safer way: in a test, every aircraft but the 737-200 then converged, with the computed thrust and with the real one.
- **The computed engine thrust is the weakest result.** With the safer start, it lies between 0.9 and 2.3 times the real value, and the empty mass is then between 5 % too low and 43 % too high. The largest values are those of the 747-400; without it
  they are 1.5 times and 17 %.
- **If you know the thrust of the engine, give it.** `engine.thrustTOISA` is the thrust of one engine in newtons, at sea level on a standard day. Give `engine.thrustTO` as well: 0.896 times that value for the default temperature, or the same value if you
  set `atmosphere.deltaT` to 0. The take-off field length then no longer sizes the engine: check it separately.
- **Set the temperature.** Without `atmosphere.deltaT` the program takes a day 15 K above the standard one. The same nine aircraft then converge, their computed thrust is 1.1 to 1.8 times the real one, and their empty mass is 11 % too high on average.
- **At the maximum payload the agreement is worse.** With that payload and the range that belongs to it, fewer designs converge, and the empty mass is about 10 % too high on average.

## Inputs that need care

- [**Misspelled names**]{#care-names} and decimal commas do not stop the run. The program prints [a warning](input.md#a-value-that-the-program-does-not-use) and goes on without your value.
- [**`factor`, the technology factor**]{#care-factor}, is applied twice to computed values. A factor of 0.8 acts as 0.64. For a reduction of 20 %, write the square root, 0.894. A value that you fix is multiplied once.
- [**Bypass ratio**]{#care-bypass}, `engine.bypassRatio`: always give it. Without it, the program uses 4.0 and gives no warning. The formula for the engine diameter was made for values
  from about 0 to 6. Newer engines have more. The program then uses the same formula and gives no warning: check `engine.dEngine`, or give the diameter yourself.
- [**Cruise Mach number and altitude**]{#care-mach-altitude}: always give `aircraft.machCR` and `aircraft.altCR`. Without a Mach number, the program computes with Mach 0 and gives no warning. If you give the altitude as `atmosphere.hCR`, the
  program replaces it by 11 155 m and warns.
- [**Fixed take-off mass**]{#care-fixed-mass}: give the design range or the mission fuel too. Without them, the range has no meaning, even if the program says `converged`.
- [**Short take-off field**]{#care-field-length}: the computed thrust can become very high, and with it the engine mass and the empty mass. Compare the thrust-to-weight ratio with that of a similar aircraft.
- [**Too many inputs**]{#care-too-many-inputs}: if you fix area, span and aspect ratio together, or mass, range and fuel, the program does not check that they agree. With a take-off mass that is too small, the mission fuel is negative and the run still says `converged`: check `fuel.mFM`.
- [**Very small wings or low aspect ratios**]{#care-slats}: the area of the slats, the moving parts at the front edge of the wing, can become negative.
- [**Twist of the wing**]{#care-twist}, `wing.twist`: the angle of the wing tip to the fuselage, −2° if you give nothing. At the root the CPACS file has 4°, as a rotation of the whole wing. With a strut the meaning changes: the tip gets 4° plus `wing.twist`.
- [**Area of a tail**]{#care-tail-area}: if you give `htp.refArea` or `vtp.refArea`, give the aspect ratio of that tail too. With the area alone, the calculation never converges. The program prints a warning before it starts.
- [**T-tail**]{#care-ttail}: give the mass of the horizontal tail, `htp.mHtp`, as a fixed value, because the program [loses it](#err-ttail).
- [**Engines at the rear fuselage**]{#care-rear-pylon}: the formula for the mass of the pylons may count the number of engines twice. The data behind it are not published, so this is not decided. Check `pylon.mPylon`.
- [**Fuel volume**]{#care-tank-volume}: the program computes how much fuel fits in the wing, `fuel.mFuelMAX`, but it does not stop when the mission needs more. It prints a warning with the two masses.
- [**Wing shapes 2 and 4**]{#care-wing-shape}, `wing.LoD`: the CPACS file of these wings is not correct, and `aerotess view` cannot show it. Use the values in `aerotess.m`.

## What to check every time

1. **`converged` means that the numbers stopped changing,** not that the design is good.
2. [**The thrust-to-weight ratio is rounded to three decimals.**]{#check-rounding} A small change in the input can cause a jump.
3. **Add up the masses.** Operating empty mass, payload and fuel must give the take-off mass.
4. **Compare with a similar real aircraft** and explain the differences. This is the most useful exercise. The [tutorial](tutorial.md#compare-with-a-real-aircraft) shows how.
