# Use the aircraft in other programs

`aerotess export` writes the shape of your aircraft as files for CAD programs, mesh programs and other tools for aircraft design. You need nothing more than AeroTESS and the folder of
a finished run. If you have none yet, make one with {download}`first_aircraft.xml <_static/downloads/first_aircraft.xml>`:

```sh
aerotess run first_aircraft.xml --out first
aerotess export first
```

The second command prints:

```text
@{console:export}
```

The files are in the folder `export` inside the folder of the run. **The command only reads the results**; it changes no number. If you run it again, it replaces its own files.
It never replaces a file of yours, nor one of its own that you have changed: then it stops and writes nothing. If you want to change a file, save it under another name.

| option | meaning |
|---|---|
| `--to step,gmsh` | only these formats: `step`, `openvsp`, `stl`, `nastran`, `abaqus`, `gmsh`. Without the option, all of them |
| `--out DIR` | another folder for the files. One folder holds the files of one aircraft |
| `--size 0.3` | the size of the elements of the meshes in metres, 0.5 if you give nothing. In the files `stl`, `nastran` and `abaqus` it is the longest step along the fuselage and along the span; around a section, the points are always the same |

On the same computer, the same aircraft always gives the same files, byte for byte. That is why the date in the STEP file is a fixed one and not that of today. On another computer, numbers in the STEP file that are practically zero can have the other sign; the shape is the same.

Instead of the folder you can give a CPACS file of AeroTESS: `aerotess export first/toolOutput_cpacs3.xml`.

## Which file for which program

| `--to` | file | programs that read it | what is in it |
|---|---|---|---|
| `step` | `aircraft.step` | CAD programs, and mesh programs that accept CAD files | one closed solid for each part, with smooth surfaces |
| `openvsp` | `aircraft.vspscript` | [OpenVSP](https://openvsp.org), a free program for the shape of aircraft | a script that builds the aircraft from OpenVSP components, which you can then edit |
| `gmsh` | `aircraft.geo`, with `aircraft.step` | [Gmsh](https://gmsh.info), a free mesh program | a script that joins the parts and meshes the air around one half of the aircraft |
| `stl` | `aircraft.stl` | programs for meshes, viewers, 3D printing | one closed surface of triangles for each part |
| `nastran` | `aircraft.bdf` | Nastran and programs that read its files | nodes and shell elements of the surface, one property number for each part |
| `abaqus` | `aircraft.inp` | Abaqus and programs that read its files | nodes and shell elements of the surface, one set for each part |

All lengths are in metres: *x* to the tail, *y* to the right, *z* up. **STL has no unit.** If a program asks, choose metres; a program that expects millimetres shows an aircraft a few centimetres long.

![The solids of the STEP file: fuselage, wing, tails and two nacelles, each in its own colour](_static/export_step.png){.picture}

*The file `aircraft.step` of the aircraft of the tutorial. Each solid has its own colour here; the file has no colours.*

## What is missing in the shape

This is a **shape for early design**. It shows what the calculation knows, and that is not much:

- There are **no pylons and no fairings**. A pylon is the arm that holds an engine, and a fairing is a smooth cover where two parts meet. So the engines do not touch the wing, and the wing meets the fuselage without a transition.
- There are **no control surfaces**: flaps, slats, ailerons, elevators and the rudder are part of the wing and the tails.
- **Nothing flows through the engine.** The file has only its nacelle, the housing around the engine, as a closed body with a schematic shape. Its position, length and diameter come from the calculation.
- There is **no structure**: no ribs, spars, tanks or cabin. The Nastran and Abaqus files hold nodes and elements only. Thickness, material, supports and loads are yours to add.
- All wings and tails have airfoils of one family. AeroTESS calculates their thickness, not their shape.
- **An aircraft with three or four engines has only two in the file.** The command tells you.
- **The fuselage is round**, also when the calculation has [another height than width](limitations.md#lim-drawn-fuselage). The command tells you.

Not every design has a shape that can be exported. In a small aircraft with a wide cabin, for example, the nose and the tail can be longer than the whole fuselage. Then the command says why and writes nothing.

The parts overlap: the wing goes through the fuselage. In a CAD program, join the solids if you need one body. The Gmsh script does this by itself. The meshes for Nastran, Abaqus and STL are not joined.

(export-openvsp)=
## OpenVSP

1. Write the file: `aerotess export first --to openvsp`.
2. Start OpenVSP. Choose *File → Run Script…* and open `aircraft.vspscript`.

Without the window, in the folder of the file:

```sh
vspscript -script aircraft.vspscript
```

Both ways also write `aircraft.vsp3`, the file format of OpenVSP, into the current folder. The aircraft consists of a fuselage, wings and a closed body for each nacelle. They are normal components: change the span, the sweep or a section there. The changes
do not come back to AeroTESS.

(export-gmsh)=
## Gmsh

1. Write the files: `aerotess export first --to gmsh`. This gives `aircraft.geo` and `aircraft.step`. Keep both in the same folder.
2. To see the shape, open `aircraft.geo` in Gmsh.
3. To mesh the air around the aircraft, type in the folder of the files:

```sh
gmsh -3 aircraft.geo -o aircraft.su2
```

The script cuts the aircraft in the middle and puts the right half into a large box of air. Gmsh prints a line that starts with `volumes read`. **Look at the number behind `bodies`:** it must be 3: one body for
fuselage, wing and tails, and one for each of the two nacelles in the file. That holds also for an aircraft with three or four engines. Another number means that the parts were not joined well; do not use that mesh.

![The mesh on the surface of the aircraft and in the plane of symmetry](_static/export_gmsh.png){.picture}

*The mesh that Gmsh makes from `aircraft.geo` for the aircraft of the tutorial, on the aircraft and in the plane of symmetry.*

The first lines of the script hold the sizes: `size_surface` for the elements on the aircraft, `size_far` for those at the outer boundary, and `radius` for the box. For a mesh of the surface only, type `gmsh -2 aircraft.geo -o surface.stl`.

(export-su2)=
## SU2

[SU2](https://su2code.github.io) is a free program for flow calculations. It reads the mesh of the step above. The mesh has three *markers*, names for its boundaries:

| marker | boundary |
|---|---|
| `aircraft` | the surface of the aircraft |
| `symmetry` | the plane in the middle |
| `farfield` | the outer boundary of the air |

1. Make the mesh `aircraft.su2` as above.
2. Write a settings file, for example from one of the SU2 tutorials for a flow without friction. These lines belong to our mesh:

```text
MESH_FILENAME= aircraft.su2
MESH_FORMAT= SU2
MARKER_EULER= ( aircraft )
MARKER_SYM= ( symmetry )
MARKER_FAR= ( farfield )
```

3. Start the calculation: `SU2_CFD settings.cfg`.

:::{warning}
**The mesh is a start, not a result.** In our trial SU2 calculated to the end, but at some points of the nose of the fin, the wing root, the nacelle and the tail the pressure was higher than it can be in such a flow. The mesh must be finer there. Refine it, and repeat
the calculation with finer meshes until the result no longer changes. Until then, do not use a force from it, and never take it for a property of your design.
:::

## Which programs we tried

| program | version | what we checked |
|---|---|---|
| OpenCASCADE, the geometry library behind several free CAD programs | 8.0.1 | the STEP files of 58 designs: every solid is valid and closed, and its volume agrees within 1 % with the sections of the CPACS file |
| Gmsh | 5.0.0 | the script for the same designs: the parts join, and the mesh of the air is closed |
| pyNastran | 1.4.1 | the Nastran files of the same designs: all nodes and elements |
| meshio | 5.3.5 | the Abaqus and STL files of the same designs: all nodes and elements |
| OpenVSP | 3.57.1 | the script for 33 designs: it runs without a message, and the surface agrees within a few centimetres |
| SU2 | 8.4.0 | one mesh, as described above |
| Abaqus | 2024 | the STEP and the Abaqus files of two designs: read without errors, and every solid is one valid cell. No calculation was run |

**Not tried:** SolidWorks, CATIA, Ansys, Nastran, Patran and HyperMesh. pyNastran reads the file format of Nastran, but that is not a trial of this program. If a file does not work in your program,
[write to us](https://github.com/AeroAI-UC3M/aerotess/issues).

From Python, the same command is [`results.export()`](python.md#python-export).
