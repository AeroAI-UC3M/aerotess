# AeroTESS

**Aeronautical Tool for Engineering Sizing and Synthesis**

AeroTESS finds the first size of a transport aircraft. You give a few requirements, such as range, seats, cruise speed, take-off field
length and wing shape. The program computes masses, geometry, drag, thrust, performance and operating cost, and repeats the calculation
until the numbers agree with each other. Engineers call this step *conceptual sizing*.

It is made for students and teachers of aircraft design, and for researchers who need a small, open sizing program. It runs from the
command line on Windows, macOS and Linux. It handles conventional aircraft: a tube-shaped fuselage, a wing, tails, and jet engines.

:::{aircraft} first
:title: The aircraft of the tutorial, from the results of one run. Turn it with the mouse or a finger.
:::

## Start in three commands

You need Python 3.12 or later and an active *virtual environment*, a folder that keeps the program apart from the rest of your Python.
[Install](install.md) shows how to make one with two commands. Without it, the first command below fails on many computers.
Save the input file {download}`first_aircraft.xml <_static/downloads/first_aircraft.xml>` in the same folder and type there:

```sh
python -m pip install aerotess
aerotess selftest --cases A,DC01
aerotess run first_aircraft.xml --out first
```

The second command checks the installation with two stored designs, called `A` and `DC01`. The last one writes the results into the folder
`first`. Then follow the [tutorial](tutorial.md).

:::{admonition} What the results are worth
:class: warning

- **The errors that were found in the formulas of an older program are repaired.** [The corrected edition](corrected-edition.md) lists
  every change with its reason. The option `--edition legacy` gives the old results.
- **The results were compared with 33 real airliners.** All of them converged. On average the take-off mass came out about 2 % too high; for a
  single aircraft it was between 14 % too low and 17 % too high. This is a [comparison](comparison.md), **not a validation**.
- **The engine thrust is the weakest result:** between 0.65 and 1.31 times the real one. Give the real thrust if you know it.
- Use the program to learn the method and to compare alternatives. Do not use it for real design decisions.
  [Limitations](limitations.md) says what it does not do well.
:::

## Where to go next

| You want to | Read |
|---|---|
| install the program | [Install](install.md) |
| size an aircraft, step by step | [Tutorial](tutorial.md) |
| write your own input | [Input](input.md) and [Parameters](parameters.md) |
| understand the files of a run | [Output](output.md) |
| know what the program does inside | [How it works](how-it-works.md) |
| know what was corrected, and how good the results are | [The corrected edition](corrected-edition.md) and [Comparison with real aircraft](comparison.md) |
| see the aircraft | [See your aircraft](viewer.md) |
| open it in a CAD, mesh or aircraft design program | [Use the aircraft in other programs](export.md) |
| run many designs with a script | [Use AeroTESS from Python](python.md) |

**En español:** [Instalación](es/instalacion.md), [Tutorial](es/tutorial.md) y [Limitaciones](es/limitaciones.md).

```{toctree}
:hidden:
:caption: Start

install
Tutorial: your first aircraft <tutorial>
```

```{toctree}
:hidden:
:caption: Use

input
output
parameters
viewer
export
python
examples
```

```{toctree}
:hidden:
:caption: Understand

how-it-works
corrected-edition
comparison
limitations
model-masses
model-aerodynamics
model-propulsion
model-performance
model-stability
model-costs
```

```{toctree}
:hidden:
:caption: En español

es/instalacion
Tutorial: tu primer avión <es/tutorial>
es/limitaciones
```

```{toctree}
:hidden:
:caption: More

related
about
```
