# Examples

Three designs to explore. They share the same requirements and differ in one feature, so you can see what that feature does.

:::{warning}
These are **examples, not validated aircraft**. The [weak points](limitations.md) of the model are in them too, most of all in the engine thrust.
:::

All three have 175 seats, a range of 4 100 km, a cruise at Mach 0.785 and 11 000 m, a take-off field of 2 400 m, and a wing of 125 m² with an aspect ratio of 9.5. A
passenger with baggage counts 102 kg, and there are 2 000 kg of cargo.

| | Case A | high wing with a strut | T-tail |
|---|---:|---:|---:|
| take-off mass | @{case_a:aircraft.mTOM|0} kg | @{dc07:aircraft.mTOM|0} kg | @{dc08:aircraft.mTOM|0} kg |
| operating empty mass | @{case_a:aircraft.oEM|0} kg | @{dc07:aircraft.oEM|0} kg | @{dc08:aircraft.oEM|0} kg |
| mass of the horizontal tail | @{case_a:htp.mHtp|0} kg | @{dc07:htp.mHtp|0} kg | @{dc08:htp.mHtp|0} kg |
| mass of the vertical tail | @{case_a:vtp.mVtp|0} kg | @{dc07:vtp.mVtp|0} kg | @{dc08:vtp.mVtp|0} kg |
| wing mass | @{case_a:wing.mWing|0} kg | @{dc07:wing.mWing|0} kg | @{dc08:wing.mWing|0} kg |
| strut mass | – | @{dc07:strut.mStrut|0} kg | – |
| mission fuel | @{case_a:fuel.mFM|0} kg | @{dc07:fuel.mFM|0} kg | @{dc08:fuel.mFM|0} kg |
| lift-to-drag ratio in cruise | @{case_a:aircraft.loDCR|1} | @{dc07:aircraft.loDCR|1} | @{dc08:aircraft.loDCR|1} |
| area of the horizontal tail | @{case_a:htp.refArea|1} m² | @{dc07:htp.refArea|1} m² | @{dc08:htp.refArea|1} m² |
| thrust-to-weight ratio | @{case_a:aircraft.twTO|3} | @{dc07:aircraft.twTO|3} | @{dc08:aircraft.twTO|3} |

## Case A

A low wing with an engine under each side, and the horizontal tail on the fuselage. It is a teaching case of Universidad Carlos III de Madrid. Its input is close to the one of
the [tutorial](tutorial.md), with cargo, heavier passengers and two more engine data: the overall pressure ratio (`OPR`) and the turbine entry temperature (`TET`).

:::{aircraft} case_a
:title: Case A.
:::

## High wing with a strut

The setting `includeStrut` puts the wing on top of the fuselage and supports it with a strut on each side. A supported wing can be lighter; the strut adds its own mass and
drag. The program uses another formula for the mass of this wing. That formula was made for slender wings, with aspect ratios from 12 to 17. **This wing, with 9.5, is outside that
range**, and so is its twist. A warning of the run says so: do not conclude from the numbers that a strut saves this much.

:::{aircraft} dc07
:title: The same requirements, with a high wing and a strut.
:::

## T-tail

The input `htp.location` with the value 0 puts the horizontal tail on top of the vertical tail.

There the horizontal tail stands further back, on the swept fin. Its lever is longer, so it can be smaller and lighter. But the vertical tail has to carry it and becomes heavier. In this example the two effects nearly cancel
in the empty mass.

:::{note}
The edition `legacy` [loses the mass of this horizontal tail](corrected-edition.md#fix-t-tail): it stays at @{legacy_dc08:htp.mHtp|0} kg, and the empty mass comes out too low. If you use `legacy` for a T-tail, give `htp.mHtp` yourself.
The formula gives about 620 kg for this tail. The empty mass then changes from @{legacy_dc08:aircraft.oEM|0} kg to @{legacy_dc08_mass:aircraft.oEM|0} kg, and the take-off mass from @{legacy_dc08:aircraft.mTOM|0} kg to @{legacy_dc08_mass:aircraft.mTOM|0} kg.
:::

:::{aircraft} dc08
:title: The same requirements, with a T-tail.
:::

## Run them yourself

Save an input: {download}`case_a.xml <_static/downloads/case_a.xml>`, {download}`high_wing_strut.xml <_static/downloads/high_wing_strut.xml>` or
{download}`t_tail.xml <_static/downloads/t_tail.xml>`. Run it and look at it as in the [tutorial](tutorial.md), for example:

```sh
aerotess run high_wing_strut.xml --out strut
aerotess view strut --out strut.html
```

`aerotess export strut` writes the same shape for [other programs](export.md).

They are ordinary inputs: change them and see what happens. The installed package contains the same three designs. The command `aerotess selftest` calls them `A`, `DC07` and
`DC08`.
