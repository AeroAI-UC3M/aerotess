# Your first aircraft

*En español: [Tu primer avión](es/tutorial.md).*

In this tutorial you size a transport aircraft for 175 passengers and 4 100 km. You check the result, look at the aircraft, change it, and
study what the range does to it. It takes about 45 minutes.

You need AeroTESS [installed](install.md). Open a terminal in the folder where you installed it, the one that contains `aerotess-env`, and
**activate the environment**. All the files of this tutorial go into this folder. Every number on this page comes from a run of AeroTESS @{version}. On your computer the last digits can differ.

## 1. Write the input

Save this file in your folder as `first_aircraft.xml` ({download}`download it <_static/downloads/first_aircraft.xml>`):

```{literalinclude} _static/downloads/first_aircraft.xml
:language: xml
```

The input lists only what you decide. Everything else is computed, or taken from a default value.

| component, name | value | meaning |
|---|---:|---|
| `aircraft` `desRange` | 4100000 | design range, in metres |
| `aircraft` `sTOFL` | 2400 | take-off field length: the runway that the aircraft may use to take off, in metres |
| `aircraft` `machCR` | 0.785 | cruise Mach number: the speed divided by the speed of sound |
| `aircraft` `altCR` | 11000 | cruise altitude, in metres |
| `payload` `paxSeats` | 175 | number of passenger seats |
| `wing` `refArea` | 125 | wing reference area, in square metres |
| `wing` `aspectRatio` | 9.5 | aspect ratio: the span squared, divided by the area. A high value means a slender wing |
| `wing` `phi25` | 25 | sweep of the wing, in degrees, measured at a quarter of the chord |
| `engine` `nEngine` | 2 | number of engines |
| `engine` `bypassRatio` | 5.5 | bypass ratio: air that flows around the engine core, divided by the air that flows through it |

**Units are always SI:** metres, kilograms, newtons, seconds. Angles are in degrees. Use a point for decimals, never a comma.

## 2. Run it

```sh
aerotess run first_aircraft.xml --out first
```

After a few seconds you see:

```text
@{console:first}
```

- **`converged`** means that the numbers stopped changing from one pass to the next. A pass over all the quantities is called an *iteration*. `converged` does not mean that the design is good.
- **`edition corrected`** says which set of formulas was used. It is the default. The other one, `legacy`, has the formulas of an older program, with their errors:
  [The corrected edition](corrected-edition.md) compares the two.
- The results are in the new folder `first`. To run again, choose another name: AeroTESS never overwrites results.
- The line with `CPACS 3.5.1 output` is about the CPACS file, a common format for aircraft data. You need it to draw the aircraft. The note `XSD not checked` is
  normal.

## 3. Read the main results

Open `first/aerotess.m` with a text editor. Each line holds one result, `component.name=value;`. There are several hundred. Look for these:

| name | value | meaning |
|---|---:|---|
| `aircraft.mTOM` | @{first:aircraft.mTOM|0} kg | maximum take-off mass |
| `aircraft.oEM` | @{first:aircraft.oEM|0} kg | operating empty mass: the aircraft ready to fly, without payload and fuel |
| `payload.mPayload` | @{first:payload.mPayload|0} kg | payload: passengers with baggage, and cargo |
| `fuel.mFM` | @{first:fuel.mFM|0} kg | mission fuel, with reserves |
| `engine.thrustTO` | @{first:engine.thrustTO|0} N | take-off thrust of **one** engine, on a day 15 °C warmer than standard |
| `aircraft.loDCR` | @{first:aircraft.loDCR|1} | lift-to-drag ratio in cruise, L/D: how many newtons of weight one newton of thrust carries |
| `wing.span` | @{first:wing.span|1} m | wing span |
| `fuselage.lfus` | @{first:fuselage.lfus|1} m | fuselage length |

What each name means, and its unit, is in the [parameter browser](parameters.md).

## 4. Check the result

Never use a result that you have not checked. Two checks take a minute.

**The masses must add up.** Empty mass, payload and fuel together are the take-off mass:

@{first:aircraft.oEM|0} + @{first:payload.mPayload|0} + @{first:fuel.mFM|0} = @{calc:first.sum|0} kg (the last digit can differ, because the masses are rounded)

**The thrust-to-weight ratio must be reasonable.** It is the thrust of all engines divided by the weight of the aircraft, which is its mass times
9.81 m/s². For a twin-engine airliner, expect a value near 0.3. Here:

@{first:engine.nEngine|0} × @{first:engine.thrustTO|0} N / (@{first:aircraft.mTOM|0} kg × 9.81 m/s²) = @{calc:first.thrust_to_weight|3}

A short script does this, and two more checks. Save {download}`check_masses.py <_static/downloads/check_masses.py>` in your folder:

```{literalinclude} _static/downloads/check_masses.py
:language: python
```

```sh
python check_masses.py first
```

```text
@{console:check_masses}
```

The last line compares the fuel that the mission needs with the fuel that fits in the wing. **AeroTESS does not stop when the fuel does not fit**, it prints warnings: then
this value is above 1. Here the tanks are @{calc:first.tank_use|0} % full.

## 5. Look at the aircraft

Type:

```sh
aerotess view first
```

It writes the page `aerotess_view.html` in your folder and opens it in your browser. You can turn the aircraft, hide parts and print a three-view
drawing. The next call replaces this page. To keep both, give a name: `aerotess view second --out second.html`.

:::{aircraft} first
:title: The page that the command writes for this aircraft.
:::

The engines are drawn as simple bodies, because the program computes only their position, length and diameter. More in
[See your aircraft](viewer.md).

## 6. Change one input

What does a more slender wing do? Copy `first_aircraft.xml` to `second_aircraft.xml`. In the copy, change the aspect ratio from 9.5 to 11. Then:

```sh
aerotess run second_aircraft.xml --out second
python check_masses.py second
```

| | aspect ratio 9.5 | aspect ratio 11 | change |
|---|---:|---:|---:|
| wing span | @{first:wing.span|1} m | @{second:wing.span|1} m | @{calc:change.wing.span|+1} m |
| wing mass, `wing.mWing` | @{first:wing.mWing|0} kg | @{second:wing.mWing|0} kg | @{calc:change.wing.mWing|+0} kg |
| lift-to-drag ratio | @{first:aircraft.loDCR|1} | @{second:aircraft.loDCR|1} | @{calc:change_percent.aircraft.loDCR|+1} % |
| mission fuel | @{first:fuel.mFM|0} kg | @{second:fuel.mFM|0} kg | @{calc:change.fuel.mFM|+0} kg |
| operating empty mass | @{first:aircraft.oEM|0} kg | @{second:aircraft.oEM|0} kg | @{calc:change.aircraft.oEM|+0} kg |
| take-off mass | @{first:aircraft.mTOM|0} kg | @{second:aircraft.mTOM|0} kg | @{calc:change.aircraft.mTOM|+0} kg |

The changes are computed before rounding, so the last digit can differ from yours.

A slender wing produces less drag for the same lift, so the aircraft burns less fuel. But it is heavier. The two effects almost cancel in the
take-off mass. This is the kind of question that conceptual sizing answers: not "how heavy is the aircraft?", but "which way does it go, and
why?".

**Change one input at a time.** If you change two, you cannot tell which one did what.

## 7. Study the range

Now let a script do the work. It calls the command `aerotess run`, as a script in any language can do; [Use AeroTESS from Python](python.md) shows a shorter way.
Here is the same aircraft, designed for ranges from 2 000 to 8 000 km. The script needs one more package, for the figure:

```sh
python -m pip install matplotlib
```

Save {download}`range_study.py <_static/downloads/range_study.py>` in your folder, next to `check_masses.py`:

```{literalinclude} _static/downloads/range_study.py
:language: python
```

```sh
python range_study.py
```

The 14 runs take about half a minute on a fast computer and leave about 85 MB in the folder `range_study`. You can delete it afterwards.

```text
@{console:range_study}
```

![Take-off mass, operating empty mass and mission fuel against the design range, with a step at 5 550 km](_static/range_study.png){.picture}

The masses grow with the range, and faster and faster: the aircraft must also carry the fuel that carries the fuel.

**Why is there a step?** Between 5 500 and 5 600 km, the take-off mass jumps by @{calc:study.step|0} kg. Just before, 100 km cost about
@{calc:study.before|0} kg. Nothing went wrong: it is a rule of the model. AeroTESS sorts aircraft by design range, and the first limit is at 5 550 km. From there on:

- a passenger with baggage counts @{calc:passenger_after|0} kg instead of @{calc:passenger_before|0} kg (`payload.mSinglePax`);
- each row of seats gets more room, so the cabin grows from @{calc:cabin_before|1} to @{calc:cabin_after|1} m (`fuselage.lcabin`), and the fuselage and the furnishings become heavier.

Real aircraft do not change in steps. If you compare two designs on different sides of a limit, you compare two rules. The next limits are at
8 325 and 13 875 km. The class is in the results as `aircraft.rangeType`.

**Does the fuel fit?** The wing of this aircraft holds @{first:fuel.mFuelMAX|0} kg of fuel (`fuel.mFuelMAX`). For the longest ranges, the script also showed the warnings that the fuel does not fit and, for the last ones, that the wing is outside the range of the law for its mass. Open `range_study.csv` and look for the first range that needs
more: it is @{calc:study.first_over_tank|0} km. From this range on, the designs converged, but they cannot be built like this. They need a larger wing.

## 8. When a design does not converge

Copy `first_aircraft.xml` to `too_small.xml`. In the copy, set 300 seats (`paxSeats`) and a range of 6 000 km (`desRange` 6000000), and keep the wing.

```sh
aerotess run too_small.xml --out too_small
```

```text
@{console:too_small}
```

The line that starts with `aerotess: warning` says why the program stopped: the design asks for engines with a thrust of more than 0.7 times its weight. A real twin-engine airliner has about 0.3. The folder has no
`aerotess.m`, but a file `ResultOnError.m`: **do not use its numbers**.

Here is what happened. The wing is too small for this aircraft. Each square metre must carry a lot of lift, so the aircraft needs a lot of thrust to take off from the same runway. Larger
engines and more fuel make it heavier, and a heavier aircraft needs even more thrust. The circle does not close.

What to do, in this order:

1. **Read the warnings and look for a mistake in the input.** The program prints a warning for a misspelled name or a decimal comma, and goes on without your value. See [Input](input.md#a-value-that-the-program-does-not-use).
2. **Give the design a chance.** Use a larger wing, a shorter range or a longer take-off field.
3. **Give the real engine thrust** if you know it ([how](limitations.md#inputs-that-need-care)).
4. **Ask whether the requirements fit together.** The data of 33 real airliners all [converged](comparison.md). A design that does not converge often asks for an aircraft that nobody could build like this.

Try the second one. Copy `too_small.xml` to `larger_wing.xml` and set the wing area (`refArea`) to 220:

```sh
aerotess run larger_wing.xml --out larger_wing
python check_masses.py larger_wing
```

```text
@{console:larger_wing}
```

It converges, with a take-off mass of @{larger_wing:aircraft.mTOM|0} kg and a thrust-to-weight ratio of @{calc:larger_wing.thrust_to_weight|3}. The fuel is
@{calc:larger_wing.tank_use|0} % of what the tanks hold: so this wing is still too small for the fuel, as the warnings say. A design that converges is not finished. The ratio is also high for a twin-engine
airliner: compare it with a real one.

Read the first warning too. Each square metre of this wing carries more than in the aircraft from which the formula for the wing mass was made, so the wing mass is less certain here.

## 9. Compare with a real aircraft

This is the most useful exercise. Choose an airliner with a similar number of seats and a similar range. Look for its data in a document of the manufacturer; the reports called
*Airplane characteristics for airport planning* are public and give masses and dimensions. Write down where each number comes from, and fill in this
table:

| | your design | real aircraft | source |
|---|---:|---:|---|
| seats | 175 | | |
| take-off mass | @{first:aircraft.mTOM|0} kg | | |
| operating empty mass | @{first:aircraft.oEM|0} kg | | |
| empty mass / take-off mass | @{calc:first.empty_fraction|2} | | |
| wing area | @{first:wing.refArea|0} m² | | |
| wing span | @{first:wing.span|1} m | | |
| take-off mass / wing area | @{first:aircraft.wsTO|0} kg/m² | | |
| thrust-to-weight ratio, sea level, standard day | @{calc:first.thrust_to_weight_isa|3} | | |

The thrust that is published for an engine is normally the thrust at sea level on a standard day. In the results this is `engine.thrustTOISA`, here
@{first:engine.thrustTOISA|0} N, and the last row uses it. `engine.thrustTO`, the thrust on a day 15 °C warmer, is almost the same: modern engines keep their take-off thrust up to about that temperature.

Then explain each difference. Ask yourself:

- Is it the same aircraft? Compare the same number of seats, the same payload and the same range.
- Is it the same definition? "Empty mass" has several.
- Is it a [weak point](limitations.md) of the model? The engine thrust is the first one to suspect. [Comparison with real aircraft](comparison.md) shows how large the differences were for 33 airliners.

## Where to go next

- [Input](input.md): everything you can write in an input file.
- [How it works](how-it-works.md): what happens in an iteration.
- [Limitations](limitations.md): read it before you use a result in a report.
