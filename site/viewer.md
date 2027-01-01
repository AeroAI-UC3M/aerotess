# See your aircraft

A picture shows a mistake that a list of numbers hides: a wing in the wrong place, tails that are too large, a fuselage that is too short. There are two free ways to look at a
result.

| | `aerotess view` | TiGLCreator |
|---|---|---|
| what it is | a command of AeroTESS | a full program for CPACS files |
| you install | nothing more | a large package |
| good for | a quick look, dimensions, a drawing to print | measuring and cutting the shape |
| engines | drawn as simple bodies | not drawn |

## `aerotess view`

Give the command the folder of a run:

```sh
aerotess view first
```

It writes **one HTML file**, `aerotess_view.html`, in the current folder and opens it in your browser. The file needs no internet connection, so you can keep it with your
report or send it to somebody. **The next call replaces it**, unless you choose another name:

| option | meaning |
|---|---|
| `--out NAME.html` | the name of the file |
| `--title TEXT`, `--note TEXT` | your own title, and a line of text below it |
| `--no-open` | do not open the browser |

:::{aircraft} first
:title: The page for the aircraft of the tutorial.
:::

- **Turn** the aircraft with the mouse or one finger. **Zoom** with two fingers or the buttons + and −; the mouse wheel works after a click on the picture. Move it with the right button.
- The buttons show it from the top, the side and the front. With the boxes below you switch parts on and off.
- Under the picture there are a three-view drawing with dimensions, the main results and the payload-range diagram. Print the page to get the drawing on paper.

What you see is a check, not a construction drawing:

- The outer shape comes from the CPACS file. The page joins the sections with straight lines.
- **The engine shape is schematic.** The program computes where the front of the engine is, its length and its diameter, and nothing else about its shape.
- **The landing gear is not shown**, because the file does not contain it.
- **The wing stands where the calculation has it**, if the file comes from version 0.4 or later and from the edition `corrected`. In other files [it does not](limitations.md#err-drawn-wing); the page then says by how much. Its area and its sweep are right in all of them.
- **With three or four engines, only one is drawn on each side**, because the file holds no more. The page and the command say so.
- If the mission fuel does not fit in the tanks, a note under the payload-range diagram says that three of its points do not belong to your design.
- A design that did not converge has no aircraft to show. The command says so and stops.

For a CAD, mesh or aircraft design program, [`aerotess export`](export.md) writes files of the same shape.

The command needs the file `toolOutput_cpacs3.xml`, which every run writes unless you use `--no-cpacs3`. It also reads the results of older versions.

## TiGLCreator

TiGLCreator is the viewer of [TiGL](https://github.com/DLR-SC/tigl), an open library for aircraft geometry made at the German Aerospace Center (DLR). It opens
`toolOutput_cpacs3.xml` directly, with *File → Open*. One way to install it is with the package manager *conda*:

```sh
conda create -n tigl -c conda-forge tiglcreator
conda activate tigl
tiglcreator
```

We ran this on Linux only, with version 3.5.0. The same package exists for Windows and macOS, but we have not tried it there.

![Three designs in TiGLCreator, one per row, each in perspective, from the top and from the side: Case A, the high wing with a strut, and the T-tail](_static/tiglcreator.png){.picture}

The program may warn that the CPACS version of the file, 3.5.1, is newer than the version it knows. You can ignore this warning. Engines and landing gear do not appear: the file holds no shape
for them.
