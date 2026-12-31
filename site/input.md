# Input

The input of a run is one XML file. It holds the values that *you* fix. The program computes every other quantity or uses its default value.

```sh
aerotess run INPUT.xml --out FOLDER
```

## The file

The file follows CPACS, a common format for aircraft data. AeroTESS reads one block of it, `/cpacs/toolspecific/aerotess`:

```xml
<cpacs>
  <toolspecific>
    <aerotess>
      <components>
        <component>
          <name>wing</name>
          <disciplines>
            <discipline>
              <name>Geometry</name>
              <parameters>
                <parameter><name>refArea</name><value>125</value></parameter>
              </parameters>
            </discipline>
          </disciplines>
        </component>
      </components>
    </aerotess>
  </toolspecific>
</cpacs>
```

A complete example is {download}`first_aircraft.xml <_static/downloads/first_aircraft.xml>`, used in the [tutorial](tutorial.md).

Input files of version 0.1, with the block `vampZero`, still work; the program prints one line with the new name.

- **component**: a part of the aircraft, such as `aircraft`, `wing`, `engine`, `fuselage`, `payload`, `htp` (horizontal tail) or `vtp` (vertical tail).
- **discipline**: a heading for the reader. The program does not use its name to find the parameter.
- **parameter**: a quantity. `name` is the last part of the name in the results: `wing.refArea` is `refArea` in the component `wing`.

You find all the names in the [parameter browser](parameters.md).

## What you can write for a parameter

| element | meaning |
|---|---|
| `name` | the name of the quantity. Capital and small letters matter |
| `value` | a number in SI units; angles in degrees. Use a decimal point |
| `status` | leave it out, or write `fix`: your value is kept. With any other text, your value is only a start value: the first guess, which the program replaces by the computed one |
| `factor` | a technology factor: a number that multiplies a *computed* quantity, for example 0.8 for a wing that is 20 % lighter. Next to a value that you give it is not used, and the program says so. In the edition `legacy` it [acts in another way](limitations.md#care-factor) |

## The values to give in every input

| name | unit | why |
|---|---|---|
| `aircraft.desRange` | m | the design range |
| `aircraft.machCR` | – | without it, the program computes with Mach 0: no fuel is burned in cruise, and a warning says that the result is not possible |
| `aircraft.altCR` | m | the cruise altitude. Do not give it as `atmosphere.hCR`: the program replaces that value by its own and warns |
| `payload.paxSeats` | – | the number of seats |
| `payload.mCargo` | kg | cargo besides the passengers and their baggage, if there is any |
| `wing.refArea`, `wing.aspectRatio`, `wing.phi25` | m², –, ° | the size and the shape of the wing |
| `engine.nEngine`, `engine.bypassRatio` | –, – | the number of engines and their bypass ratio. **Without the bypass ratio the program does not run** |
| `aircraft.sTOFL` **or** `engine.thrustTOISA` | m, N | what sizes the engine: a take-off field length, or the real thrust of one engine at sea level on a standard day |

Do not fix quantities that depend on each other, such as area, span and aspect ratio together. The program does not check that they agree.

[Limitations](limitations.md#inputs-that-need-care) says more about the inputs that need care, for example the temperature and the number of cabin classes.

(new-inputs)=
## Inputs that only the edition `corrected` has

You can leave them out: each one has a default value. In the edition `legacy` they have no effect, and the program says that there is no parameter with this name.

| component, name | unit | default | meaning |
|---|---|---|---|
| `fuel` `fContingency` | – | 0.05 | contingency fuel, as a fraction of the fuel of the flight without the reserves. The program takes at least the fuel for 5 minutes of holding |
| `fuselage` `height` and `width` | m | the diameter, `fuselage.dfus` | outer height and width of the fuselage. Give both or none. The diameter is then their mean, unless you give it too, and the fuselage becomes heavier if they differ |
| `wing.flap` `deltaTO` | ° | 20 | angle of the flaps at take-off. It changes the drag only. The lift has its own input, `dCLmaxTO` |
| `wing.flap` `deltaL` | ° | 40 | angle of the flaps at landing. It changes the drag only. The lift has its own input, `dCLmaxL` |

`dCLmaxTO` of the component `wing.flap`, the lift that the flaps add at take-off, exists in both editions. Its default is 0.77 in `corrected` and 0.6 in `legacy`.

In the results, the names of the flaps are shorter: `flap.deltaTO`.

(ignored-inputs)=
## A value that the program does not use

:::{warning}
A misspelled name, a wrong capital letter or a decimal comma does **not** stop the run. The program prints a warning and goes on without your value. The run can converge
and look right, with a value that is not yours. **Read the warnings of every run.**
:::

An example: in the input of the tutorial, write `aspectratio` instead of `aspectRatio`. The run converges, but the wing has an aspect ratio of
@{misspelled:wing.aspectRatio|2}, computed by the program, instead of 9.5. The first line of the output tells you:

```text
@{console:misspelled}
```

You get such a line for each name that the program does not know, for each value that is not a number, and for each status that it does not know. The program also warns if it does not find
the input block or a part of it, and if it replaces a value that you fixed. The same texts are in
`run_summary.json`, in the folder of the results, under `warnings`. They also appear with `--quiet`.

If you want to see which quantities kept their value, open `statuses.csv`: those of your input have the status `fix`.

## Settings

A `toolSettings` block may stand next to `components`. One setting is useful:

```xml
<toolSettings><includeStrut>true</includeStrut></toolSettings>
```

It adds a strut that supports the wing from the fuselage. See the high-wing aircraft in [Examples](examples.md).

An optional file `configuration.json` changes the settings of the solver. You give it with `--config FILE`. If there is one in the folder *above* the folder of the
input, it is used without asking. The setting that matters is the largest number of iterations, `{"maxIterations": 1000}`, which is also the default. A design that has not converged after 1 000 iterations
rarely converges after more.

## Other options

| option | meaning |
|---|---|
| `--out FOLDER` | where the results go. The folder must be new or empty |
| `--edition legacy` | use the formulas of the older program, with their errors, as the versions before 0.3 did. Without this option the program uses the edition `corrected`. [The corrected edition](corrected-edition.md) compares the two |
| `--quiet` | print only the warnings when the run succeeds |
| `--no-cpacs3` | do not write the CPACS file. `aerotess view` needs it |
| `--cpacs3` | stop with an error if the CPACS file cannot be written because the package lxml is missing |

## Input that is refused

The run stops with exit status 2 and one line that says why, and writes nothing, when:

- the file does not exist or is not well-formed XML;
- it contains `<!DOCTYPE` or `<!ENTITY`. They can make a file read other files, so they are not accepted;
- it describes an aircraft model or an engine in CPACS (`/cpacs/vehicles/…`). AeroTESS cannot start from existing geometry;
- the bypass ratio of the engine is missing, or an input of the table [above](#new-inputs) has a value that it cannot have, for example a negative contingency fuel (edition `corrected`);
- the folder after `--out` is not empty.

AeroTESS reads the input as data. It never executes it.
