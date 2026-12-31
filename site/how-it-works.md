# How it works

An aircraft is a chain of questions that all wait for each other. The wing mass depends on the take-off mass. The take-off mass contains the wing mass. AeroTESS answers in the simplest way: it starts
from rough values, computes everything, and repeats with the new values until nothing changes any more.

## The sizing loop

```{raw} html
<div class="diagram">
```

```{raw} html
:file: _diagrams/loop.svg
```

```{raw} html
</div>
```

The diagram shows the main path when you give a design range and a take-off field length:

1. **Take-off mass** is the sum of operating empty mass, payload and mission fuel.
2. **Thrust.** The program computes three thrust-to-weight ratios and keeps the largest: one from the take-off field length, and two from the climb after an engine failure, just after take-off with the landing gear
   down and a little later with the gear up. Times the weight, the ratio gives the thrust.
3. **Engine mass** follows from the thrust. The masses of the wing and of the other components follow from the take-off mass and the geometry.
4. **Operating empty mass** is the sum of wing, tails, fuselage, engines, pylons (the arms that hold the engines), landing gear, systems and, if there is one, the strut. The items
   of the operator are added: seats, galleys, catering, crew and more. The program derives their mass from the number of seats.
5. **Lift and drag.** In steady cruise, lift equals weight. The lift tells the drag, and both give the lift-to-drag ratio.
6. **Fuel.** The cruise is flown on paper in steps of 10 km. In each step the engine burns fuel, and the aircraft becomes lighter. Fuel for take-off, climb, descent and reserves is added.
7. Then it starts again with the new take-off mass.

If you fix other quantities, the path changes. With a fixed `aircraft.mTOM`, the fuel is what the other masses leave free. With a fixed thrust, the field length no longer sizes the engine.

## One iteration

One pass over all quantities is an *iteration*. You might expect an order such as geometry, aerodynamics, masses. **There is none.** The program goes through the quantities in alphabetical order: first those of the
aircraft as a whole, then its parts, from `atmosphere`, `engine`, `fuel` and `fuselage` to `systems`, `vtp` and `wing`. Inside a part the order is alphabetical too.

So a formula often uses a value of the iteration before. That is not a mistake: at the end, when nothing changes, the order no longer matters. But it takes more iterations than a well-chosen order would.

- A quantity that you fixed is never computed.
- A formula that fails, for example because of a division by zero in the first iterations, is skipped, and the old value stays.

## When it stops

The first six iterations are always made. After that, the program compares each computed quantity with its value in the iteration before. When **every** relative change is smaller than 0.000 01, it stops and says `converged`.
The aircraft of the tutorial needs several hundred iterations, because each one closes only a small part of the distance.

- The remaining error is larger than the last change. For slow quantities, trust three digits, not six.
- While it repeats the calculation, the edition `corrected` keeps some values between [limits](corrected-edition.md#fix-bounds), for example the thrust-to-weight ratio below 0.7. If the calculation settles on a limit, the design does not
  converge: [the circle does not close](tutorial.md#when-a-design-does-not-converge). The run ends with exit status 3, and a warning names the limit.
- After 1 000 iterations the program gives up, also with exit status 3.

After convergence, the program freezes the aircraft and makes three more calculations for the payload-range diagram.

## Rules that make steps

Some quantities change in steps. Two designs that are almost equal can then give visibly different results:

| rule | effect |
|---|---|
| class of range (`aircraft.rangeType`), with limits at 5 550, 8 325 and 13 875 km | mass of a passenger, length of the cabin, cabin layout. The [tutorial](tutorial.md#study-the-range) shows one step |
| the thrust-to-weight ratio is rounded to three decimals, in the edition `legacy` only | small jumps in thrust and engine mass |
| whole numbers: seats in a row, crew, engines | jumps in fuselage width or crew mass |

## Two editions

AeroTESS holds two sets of formulas, called *editions*:

- **`corrected`** is the default. The errors that were found in the formulas of the older program are repaired. [The corrected edition](corrected-edition.md) lists every change, with its reason, its source and its effect.
- **`legacy`** has the formulas of that program as they were. Use it, with the option `--edition legacy`, to repeat an old result.

## Where the formulas come from

They come from textbooks, handbooks and reports on aircraft design. These pages give the equations of the edition `legacy` with their sources, and say for each error where the correction is: [masses and fuel](model-masses.md), [aerodynamics](model-aerodynamics.md),
[propulsion](model-propulsion.md), [performance and field lengths](model-performance.md), [tails, centre of gravity and stability](model-stability.md) and [operating costs](model-costs.md). The [parameter browser](parameters.md) shows, for each quantity of the edition `corrected`, the method and the source that the code states.
Some sources are missing. [Limitations](limitations.md) says what the model does not do well.
