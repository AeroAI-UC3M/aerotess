# Use AeroTESS from Python

A Python script or a notebook can run designs and read their results. You need no other package. Each design runs in a process of its own, with the command `aerotess run`, so **the numbers are the same as on the command line**, to the last digit.

Work in the [environment](install.md#install-aerotess) in which AeroTESS is installed, and put {download}`first_aircraft.xml <_static/downloads/first_aircraft.xml>` into the folder of your script.

## The first run

```python
import aerotess

r = aerotess.run("first_aircraft.xml", "first")
print(r.outcome)
print(r["aircraft.mTOM"], r["wing.span"])
```

```text
@{console:python_first}
```

The results are in the folder `first`, with [the same files](output.md) as always. `r` holds them too:

| | |
|---|---|
| `r["wing.span"]` | one result, a number or a text. The names are those of `aerotess.m`; the [parameter browser](parameters.md) explains them |
| `r.values` | all of them, as a dictionary |
| `r.converged`, `r.outcome` | `True` or `False`; `converged`, `did not converge`, `overflow` (the numbers grew without limit), `refused` or `error` |
| `r.message` | why there is no result |
| `r.warnings` | the warnings of the run, a list of texts. **Read them**, as you read the lines on the screen |
| `r.folder`, `r.cpacs` | the folder, and the path of the CPACS file |
| `r.edition` | the edition of the calculation |

Two things are easy to forget: the values are in SI units (kg, m, N, m/s), and a design that converged [is not always a good design](tutorial.md#check-the-result).

`aerotess.run` **replaces nothing**. If the folder already holds the same design, it is read. If it holds anything else, the design is *refused*: give another folder.

To open the results of an earlier run, also one from the command line, use `aerotess.Results("first")`.

A wrong name does not give a wrong number:

```python
r["wing.spann"]
```

```text
@{console:python_name}
```

## Change the input

```python
base = aerotess.read_input("first_aircraft.xml")
print("aspect ratio:", base["wing.aspectRatio"])

slender = base.changed({"wing.aspectRatio": 12, "payload.mCargo": 1500, "aircraft.sTOFL": None})
slender.write("slender.xml")
```

```text
@{console:python_input}
```

`changed` makes a new input and leaves the old one as it is. A number sets a value; if the input does not have this parameter yet, it is added. `None` takes a parameter out, and the program then calculates it or uses its own value.
`base.inputs()` lists what the file gives. Write the names as `component.parameter`, as in the [description of the input](input.md). A name that does not exist is refused, with the names that look like it.

## Study the aspect ratio

`aerotess.run_many` runs several designs, some of them at the same time. Give it a dictionary with a name for each design, and a folder:

```{literalinclude} _static/downloads/aspect_ratio_study.py
:language: python
```

Save it as {download}`aspect_ratio_study.py <_static/downloads/aspect_ratio_study.py>` and run it with `python aspect_ratio_study.py`. It prints:

```text
@{console:aspect_ratio}
```

What does it say? With a more slender wing, the aircraft needs less fuel, because the drag that comes with the lift falls. This is what we expect. A slender wing is also heavier, and a good study finds the point where the extra mass costs more than the fuel saves.

**This study does not find it, and the column of the wing mass shows why.** The mass grows more and more slowly, and in the last lines it falls. A real wing with the same area does not get lighter when it gets more slender. The
[formula for the wing mass](model-masses.md) was fitted to calculations for wings with aspect ratios from 6 to 13, and for this wing it bends down from an aspect ratio of about 12.5. A warning comes only above 13. So the trend is useful for
small changes, and [the best aspect ratio is not](limitations.md#lim-slender-wing). Look at every column of a study before you believe one of them.

The folder `aspect_ratio` holds, for each design, its results and the input next to them: `10` and `10.input.xml`. A name may have letters, digits, spaces and `. , _ + - = ( )`. The designs are independent, so the order of the dictionary is only the order of the answer. `jobs=2` limits the number of designs
at the same time.

## Designs that fail

A design that fails does not stop the study. It is a result too, without values:

```python
designs = {
    "tutorial": base,
    "300 seats": base.changed({"payload.paxSeats": 300, "aircraft.desRange": 6000000}),
    "no bypass ratio": base.changed({"engine.bypassRatio": None}),
}
for name, design in aerotess.run_many(designs, "three").items():
    print(name, "-", design.outcome, "-", design.message)
```

```text
@{console:python_failed}
```

If you ask a failed design for a value, you get an error that says why there is none. Test `r.converged` first, as the study above does. [When a design does not converge](tutorial.md#when-a-design-does-not-converge) says what you can do.

## Run it again

Run the study a second time: it takes a moment only. **A design that has finished with the same input, the same version and the same edition is read, not calculated again**, and `r.repeated` is `True`. So you can add a design to a long study, or go on after an interruption.

- If you change the input of a design or the edition, `run_many` calculates it again. The new results replace the old ones, but only when they are complete, and only if the folder holds nothing but unchanged files of AeroTESS. A folder with a file of yours stays, and the design is *refused*.
- To keep both results, give the new design another name, or the new study another folder.
- Two scripts cannot work on the same design at the same time. The second one gets *refused*.
- Do not change numbers in the files of the results by hand: a script would read them as results.
- Ctrl-C, or the stop button of a notebook, ends the designs that are running and starts no new one. Finished designs stay.
- **If you close a script in another way,** for example with the task manager or with `kill`, the designs that are running go on until they end, usually within half a minute. Wait for a minute before you start the script again. If you start it earlier, a design can stay *refused* every time. Do not use the files in the folder of a refused design: they can belong to the earlier input. Delete that folder and the file `NAME.input.xml` next to it, and run the script again.

## The edition

```python
old = aerotess.run("first_aircraft.xml", "first_legacy", edition="legacy")
print(round(old["aircraft.mTOM"]), "kg with legacy")
```

```text
@{console:python_legacy}
```

Without `edition`, you get `corrected`, as on the command line. [The corrected edition](corrected-edition.md) explains the difference. Do not mix the two in one study.

(python-export)=
## Files for other programs

```python
files = r.export("step,gmsh")
print(files.notes)
```

This is the command [`aerotess export`](export.md). It writes into the folder `export` of the results. `r.export()` writes all formats, and `out="cad"` and `size=0.3` do the same as the options of the command. **Read `files.notes`:** it says what is missing in the shape.
