# Limitations

*En español: [Limitaciones](es/limitaciones.md).*

**Read this before you use a result.** AeroTESS reproduces an older program for conceptual design, VAMPzero 0.8.1b0, including its errors. So you can compare the two. It does **not** mean that a result
looks like a real aircraft.

Use AeroTESS to learn the method, to compare alternatives and to see trends. Do not use it for real design decisions.

## Known errors in the formulas

They were found by reading the code and were checked. A later version will correct them. In version @{version} they are all still there. *Case A* is the first aircraft in [Examples](examples.md).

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
| [The drag of the flaps is divided by the flap area]{#err-flap-drag} | Almost no flap drag at take-off and landing |
| [The drag of the extended landing gear uses the mass of the gear, not the landing mass of the aircraft]{#err-gear-drag} | The drag at take-off and landing is about ten times too small |
| [The engine is sized for a day 15 °C warmer than standard, with a loss of thrust that modern engines do not have up to that temperature]{#err-hot-day} | The engine thrust is 11.6 % larger than the take-off needs. Engines and pylons are heavier |
| [**With a T-tail, the mass of the horizontal tail is lost**]{#err-ttail}: it stays at zero | The aircraft is too light. In the T-tail of [Examples](examples.md#t-tail) about 620 kg are missing. With them, the take-off mass rises by about 1 200 kg |
| [The factors for low and high wings are exchanged in the mass of the landing gear]{#err-gear-wing} | The gear of an aircraft with a low wing is 8 % too heavy, about 230 kg in Case A. With a high wing it is 7 % too light |
| [The landing mass is computed with the range in metres, in a formula made for kilometres]{#err-landing-mass} | The landing mass is too low, most of all for short ranges. In Case A it is 2 % too low, and the landing field length comes out 55 m too short. If the landing field sizes the wing, the wing is too small |
| [The sweep of the front edge of the fin is too large]{#err-fin-sweep} | 41.4° instead of 36.1° in Case A, also in the CPACS file and in every picture. The areas of the tails change by less than 4 % in the three examples |

**These errors compensate each other.** With the corrections that were measured together so far, Case A changes like this: take-off mass +1.6 %, fuel +4 %, lift-to-drag ratio −6 %, horizontal tail area −12 %, vertical tail area −16 %, direct
operating cost +12 %. A reasonable total mass does not show that each part is reasonable. These figures can still change: two corrections are not finished, and the last four errors of the table are not included.

## Comparison with real aircraft

Twenty-five Airbus and Boeing aircraft were computed from public data, with typical seats and the maximum payload of each aircraft. **This is an indication, not a validation**: some of the reference masses have only one
source, and the data of wings, tails and engines come from older input files.

| | thrust computed by the program | real thrust given |
|---|---|---|
| **Designs that converge** | **9 of 25** | **16 of 25** |
| Operating empty mass, error of those that converge | +5 % on average, from +1 % to +10 % | +4 % on average, from −8 % to +14 % |
| Take-off mass, error of those that converge | 0 % on average, from −17 % to +8 % | 0 % on average, from −15 % to +11 % |

- **It is common that a run does not converge, and your input is not necessarily wrong.** It happens with large aircraft, and also with real aircraft with about 150 seats. A later version will start the calculation in a safer way:
  in a test, 24 of the 25 then converged with the computed thrust, and all 25 with the real thrust.
- **The computed engine thrust is the weakest result.** With the safer start, it lies between 0.6 and 1.9 times the real value, and the empty mass is then between 12 % too low and 23 % too high.
- **If you know the thrust of the engine, give it.** `engine.thrustTOISA` is the thrust of one engine in newtons, at sea level on a standard day. Give `engine.thrustTO` as well, with 0.896 times that value. The take-off field length then no
  longer sizes the engine: check it separately.
- The result depends on the payload. In an earlier comparison, with the maximum number of seats, no cargo and the computed thrust, 15 of 25 converged.

## Inputs that need care

- [**Misspelled names**]{#care-names} are ignored without a message, and so are decimal commas. [Check your input](input.md#a-mistake-in-a-name-is-not-reported) after every change.
- [**`factor`, the technology factor**]{#care-factor}, is applied twice to computed values. A factor of 0.8 acts as 0.64. For a reduction of 20 %, write the square root, 0.894. A value that you fix is multiplied once.
- [**Bypass ratio**]{#care-bypass}, `engine.bypassRatio`: always give it. Without it, the program uses 4.0 and gives no warning. The formula for the engine diameter was made for values
  from about 0 to 6. Newer engines have more. The program then uses the same formula and gives no warning: check `engine.dEngine`, or give the diameter yourself.
- [**Cruise Mach number and altitude**]{#care-mach-altitude}: always give `aircraft.machCR` and `aircraft.altCR`. Without a Mach number, the program computes with Mach 0 and gives no warning. If you give the altitude as `atmosphere.hCR`, the
  program ignores it and uses 11 155 m.
- [**Fixed take-off mass**]{#care-fixed-mass}: give the design range or the mission fuel too. Without them, the range has no meaning, even if the program says `converged`.
- [**Short take-off field**]{#care-field-length}: the computed thrust can become very high, and with it the engine mass and the empty mass. Compare the thrust-to-weight ratio with that of a similar aircraft.
- [**Too many inputs**]{#care-too-many-inputs}: if you fix area, span and aspect ratio together, or mass, range and fuel, the program does not check that they agree.
- [**Very small wings or low aspect ratios**]{#care-slats}: the area of the slats, the moving parts at the front edge of the wing, can become negative.
- [**T-tail**]{#care-ttail}: give the mass of the horizontal tail, `htp.mHtp`, as a fixed value, because the program [loses it](#err-ttail).
- [**Engines at the rear fuselage**]{#care-rear-pylon}: the formula for the mass of the pylons may count the number of engines twice. The data behind it are not published, so this is not decided. Check `pylon.mPylon`.
- [**Fuel volume**]{#care-tank-volume}: the program computes how much fuel fits in the wing, `fuel.mFuelMAX`, but it does not stop when the mission needs more. Compare it with `fuel.mFM`.

## What to check every time

1. **`converged` means that the numbers stopped changing,** not that the design is good.
2. [**The thrust-to-weight ratio is rounded to three decimals.**]{#check-rounding} A small change in the input can cause a jump.
3. **Add up the masses.** Operating empty mass, payload and fuel must give the take-off mass.
4. **Compare with a similar real aircraft** and explain the differences. This is the most useful exercise. The [tutorial](tutorial.md#compare-with-a-real-aircraft) shows how.
