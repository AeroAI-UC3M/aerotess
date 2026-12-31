# Model: tails, centre of gravity and stability

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Aspect ratio and sweep of the tails](corrected-edition.md#fix-tail-geometry): `htp.aspectRatio`, `vtp.aspectRatio`, `vtp.phiLE`
- [Position of the mean chord](corrected-edition.md#fix-mean-chord): `wing.yMAC`, `htp.yMAC`, `vtp.yMAC`
- [Position of the wing](corrected-edition.md#fix-wing-position): `wing.xRoot`, `aircraft.posCoG`
- [Centres of gravity](corrected-edition.md#fix-centres-of-gravity): `htp.xMAC`, `htp.posCoG`, `vtp.posCoG`, `fuel.posCoGcenterWT`, `fuel.posCoGinnerWT`, `fuel.posCoGouterWT`, `fuel.posCoGTT`
- [Neutral point](corrected-edition.md#fix-neutral-point): `aircraft.posNP`
- [Wing with a strut](corrected-edition.md#fix-strut-section): the section at the strut in the CPACS file

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} sizes the tails, finds the centre of gravity and places the wing. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-in-tails-and-balance), and those of the whole program in
[Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_stability.py <_static/downloads/check_model_stability.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_stability.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

## How to read this page

**Names.** Each quantity has the name used in the input and output files, for example `htp.refArea`. The horizontal tail is `htp`, the vertical tail (fin) is `vtp`. The equations use the short symbols of the tables. Angles are in degrees.

**Coordinates.** x runs from the nose of the fuselage to the rear, y to the right wing tip, z upwards. All positions are in m.

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Not checked** | The program names a source that could not be obtained. |
| **Not stated** | The program gives no source. |

The program cites the 2nd edition of Raymer (1992). The pages below are those of the 6th edition (2018).

## What the program does, and what it does not

- The tail areas come from **statistics**, the tail volume coefficients. They do not come from a calculation of stability or control.
- The wing is moved along the fuselage until the most rearward centre of gravity lies at 30 to 32 % of the mean chord.
- The neutral point is calculated, but no other result uses it. **The program does not check that the aircraft is stable.**

## Size of the tails

### Tail volume coefficients, `htp.cHT` and `vtp.cVT`

```
cHT = 0.3    + 0.7    * lf * df^2 / (S * c)
cVT = 0.0325 + 0.3375 * lf * df^2 / (S * b)
```

| Symbol | Parameter | Unit |
|---|---|---|
| lf, df | `fuselage.lfus`, `fuselage.dfus` | m |
| S | `wing.refArea` | m² |
| c | `wing.cMAC`, mean aerodynamic chord | m |
| b | `wing.span` | m |

**What it calculates.** A long and wide fuselage makes the aircraft less stable, so it needs larger tails.

**Source.** I. Kroo, course notes on tail design, Stanford University (web page). Not checked: the page was not available.

**Comparison.** For 26 jet transports in the data file of Jenkinson et al., both equations are right on average (0 % and -4 %). A single aircraft can differ by much more: the standard deviation is 17 % for the horizontal tail and 18 % for the fin.

**Note.** T-tails use the same coefficients. Raymer (p. 160) allows about 5 % less for both tails of a T-tail.

### Areas, `htp.refArea` and `vtp.refArea`

```
htp.refArea = cHT * c * S / lHT
vtp.refArea = cVT * b * S / lVT

lHT, lVT = (xMAC + 0.25*cMAC of the tail) - (xMAC + 0.25*cMAC of the wing)
```

`htp.lHT` and `vtp.lVT` are the distances from the wing to the tails. The area of the horizontal tail includes the part inside the fuselage.

**Source.** Raymer, 6th ed., p. 159, Eqs 6.28 and 6.29. Checked.

**To change the size of a tail,** give `htp.cHT` or `vtp.cVT`. **Do not give an area alone** ([more](limitations.md#care-tail-area)).

### Areas from trim and control, not used

`htp.refAreaTakeOff`, `htp.refAreaCruise`, `htp.refAreaLanding`, `vtp.refAreaTakeOff` and `vtp.refAreaLanding` are areas from balances of moments. The program writes them, but they do not size the tails. The two values of the fin are zero if the take-off field length is given. They were not checked for this manual; do not use them.

## Shape of the tails

### Aspect ratio and span

| | Horizontal tail | Fin |
|---|---|---|
| aspect ratio | `wing.aspectRatio / 2` | `wing.aspectRatio / 6` |
| span | `sqrt(aspectRatio * refArea)` | the same; this is the height of the fin |
| taper ratio | 0.3 | 0.35 |
| sweep of the 25 % line | sweep of the wing + 5° | sweep of the wing + 5° |
| root chord | `2*refArea / (span*(1 + taperRatio))` | the same |

**Source.** For the horizontal tail an internal report of Airbus (2008). Not checked. For the fin not stated.

(tail-aspect-ratio)=
**[Known error](limitations.md#care-tail-area), [corrected](corrected-edition.md#fix-tail-geometry).** If you give an area or a span, the program calculates the aspect ratio as `2*span^2/refArea`, which is twice the correct value.

- With the **area alone**, the span grows in every step and the calculation does not converge.
- With the **span**, the area is right, but the aspect ratio in the output, the sweep of the leading edge and the lift slope are wrong.

If you give the aspect ratio, the results are consistent.

### Leading edge, mean chord and position

```
phiLE = atan( tan(phi25) + (1 - tr)/(A*(1 + tr)) )
cMAC  = 2/3 * cRoot * (1 + tr + tr^2)/(1 + tr)
yMAC  = span/12 * (1 + 2*tr)/(1 + tr)

htp.xRoot = lf - htp.cRoot
htp.xMAC  = htp.xRoot + (tan(phiLE) + tan(dihedral))*htp.yMAC

vtp.xRoot = lf - vtp.cRoot
vtp.xMAC  = vtp.xRoot + tan(phiLE)*vtp.yMAC
```

A is the aspect ratio and tr the taper ratio of the tail. The end of the root chord lies at the end of the fuselage.

**T-tail** (`htp.location` = 0). The horizontal tail sits on the tip of the fin: its root chord is the tip chord of the fin, its x and z are those of the fin tip, and the taper ratio follows from area, span and root chord.

**Source.** Raymer, 6th ed., pp. 73 to 74, for the trapezoid. Checked.

**Known errors, corrected:** [mean chord](corrected-edition.md#fix-mean-chord), [fin](corrected-edition.md#fix-tail-geometry), [dihedral](corrected-edition.md#fix-centres-of-gravity)

- [`yMAC`](limitations.md#err-mac-position) is half the correct value for the wing and the horizontal tail: the source has span/6. For a fin, which has one side only, the correct value is span/3. The mean chords lie too far forward. In the finished aircraft, the wing ends up too far to the rear.
- [`phiLE` of the fin](limitations.md#err-fin-sweep): the equation is that of a wing with two sides. For a fin the second term must be half as large. The sweep comes out about 5° too large.
- [`htp.xMAC`](limitations.md#err-tail-position): the dihedral moves the chord upwards, not to the rear. The second tangent does not belong there.

## Centre of gravity

### Position of the parts

| Part | Position of its mass, x | Source |
|---|---|---|
| fuselage, operator items, payload | `0.435*lf`; `0.47*lf` if the engines are at the rear | Jenkinson et al. (1999), p. 148. Checked |
| systems | `0.35*lf` | internal note of DLR. Not checked |
| wing | 70 % of the way from the front spar (25 % chord) to the rear spar (70 % chord), at 35 % of the half span | Jenkinson et al., p. 148. Checked |
| horizontal tail | 42 % of the chord at 38 % of the half span | Jenkinson et al., p. 148. Checked |
| fin | 42 % of the chord at 55 % of the height | Jenkinson et al., p. 148, for T-tails. Checked |
| engine and pylon | `xEngine + 0.3*lEngine` | not stated |
| main landing gear | rear centre of gravity + 10 % of the mean chord | not stated |
| nose gear | `1.13*df` | average of Airbus and Boeing aircraft; data not named |
| fuel | centre of area of each tank, seen from above | geometry |

The tanks reach from the centre line to the side of the fuselage (centre), to 59 % of the half span (inner) and to 84 % (outer).

**Engines on the wing** are at 30 % of the half span:

```
yEngine = 0.3 * b/2
xEngine = wing.xRoot + (yEngine - wing.yFuselage)*tan(phiLE) - 0.1*ce - 0.66*lEngine
```

ce is the wing chord at the engine. **Engines on the rear fuselage** are placed so that the end of the cabin lies at 66 % of their length.

**Known errors, [corrected](corrected-edition.md#fix-centres-of-gravity)**

- [Horizontal tail and fin](limitations.md#err-tail-position): the position of the chord is found with the sweep of the **trailing** edge instead of the leading edge.
- Fin: the height is 55 % of **half** the height, and the distance to the mean chord is subtracted once too often.
- [Tanks](limitations.md#err-tank-chord): the chord at each end is calculated with half the span, so the chords are too short and the tanks lie too far forward.

### Range of the centre of gravity

`aircraft.posCoGOEM` is the centre of gravity of the empty aircraft: the moments of all parts divided by the operating empty mass.

`aircraft.posCoGMIN` and `aircraft.posCoGMAX` are the limits over all loading states. The program combines

- **passengers:** window seats first, then the next seats, filled row by row from the front (forward limit) or from the back (rear limit);
- **fuel:** empty, and after filling the outer, inner, centre and trim tank in this order;
- **cargo:** always on board, `payload.mCargo`, at the centre of gravity of the fuselage.

If a state is heavier than the maximum take-off mass, fuel is removed.

**Source.** A master thesis at Technische Universität Hamburg-Harburg. Not checked.

**Note.** The range is wide, because the states with one half of the cabin full and the other half empty count as well. Airlines avoid them.

`aircraft.posCoG` is the centre of gravity at the maximum take-off mass, with the fuel at the centre of gravity of the wing and without landing gear and pylons. It is information only.

## Position of the wing, `wing.xRoot`

The program moves the wing until

```
0.30 <= (posCoGMAX - wing.xMAC) / wing.cMAC <= 0.32
```

In each step the wing moves by 5 % of the distance to the nearer limit. It stops at the first position inside the range. The final position therefore depends slightly on the way there, and with it the tail areas by about 1 %.

**Source.** Not stated.

## Neutral point, `aircraft.posNP`

```
posNP = wing.xMAC + 0.5*c + c * [ r/(1 + r) * lHT/c ]
r     = (htp.refArea/S) * (htp.cLalpha/wing.cLalpha) * (1 - deda)

cLalpha = 2*pi*A/(A + 2)
deda    = (4 + b^2*s/(8*xh^2)) / (2 + sqrt(4 + A^2*s))        s = 1/cos(phi25)^2 - M^2
```

| Symbol | Parameter |
|---|---|
| deda | `htp.detadalpha`, change of the downwash angle at the tail with the angle of attack |
| A, phi25 | aspect ratio and sweep, of the wing in `deda` |
| xh | `htp.xMAC - wing.xMAC25` |
| M | `aircraft.machCR` |

**What it calculates.** The position of the centre of gravity at which the aircraft would be neither stable nor unstable. Without the fuselage and the engines, which move it forward, the result is optimistic.

**Source.** For `posNP` and `cLalpha`: R. Voit-Nitschmann, *Einführung in die Luftfahrttechnik*, Universität Stuttgart (2003), pp. 49 and 107. Not checked. The form agrees with Raymer, 6th ed., p. 592, Eq. 16.9, without the fuselage. For `deda`: not stated.

**[Known error](limitations.md#err-neutral-point), [corrected](corrected-edition.md#fix-neutral-point).** The quarter chord is added twice: the first terms should be `wing.xMAC + 0.25*c`. The neutral point comes out 25 % of the mean chord too far to the rear.

`aircraft.static_margin` is a fixed input for the [areas that are not used](#areas-from-trim-and-control-not-used), -0.05. It is **not** the static margin of the aircraft.

## Twist and incidence of the wing, `wing.twist`

`wing.twist` is -2° unless you give another value. In the CPACS file

| Wing | Angle to the fuselage at the root | at the tip |
|---|---|---|
| with a kink (standard) | 4° | `wing.twist` |
| with a strut | 4° | `4° + wing.twist` |

From the root to the tip the angle changes almost linearly in the standard wing. In the file, the 4° is a rotation of the whole wing, and the sections carry the difference: 0° at the root and `wing.twist - 4°` at the tip.

**Source.** Not stated. For comparison, Raymer (6th ed., pp. 85 to 87) gives a twist between 0 and -5° as typical, -3° for a first design, and an incidence of about 1° for transport aircraft.

**[Known error](limitations.md#err-strut-twist), [corrected](corrected-edition.md#fix-strut-section), in the file of a wing with a strut.** The angle of the section at the strut is interpolated from 0° at the centre line instead of 4°. In the [example with a strut](examples.md) it is 1.2°; `corrected` writes 2.8°.

**Effect on the results.** Very small: `wing.twist` enters the span efficiency of the wing, and the mass of a strut-braced wing. The 4° enters nothing but the file.

## Known errors in tails and balance

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `htp.refArea` or `vtp.refArea` given alone | [aspect ratio twice the correct value](limitations.md#care-tail-area) | no convergence | [corrected](corrected-edition.md#fix-tail-geometry) |
| `htp.span` or `vtp.span` given | [the same](limitations.md#care-tail-area) | wrong aspect ratio, sweep and lift slope of the tail | [corrected](corrected-edition.md#fix-tail-geometry) |
| `yMAC` of wing and tails | [span/12 instead of span/6 (wing, horizontal tail) and span/3 (fin)](limitations.md#err-mac-position) | wing too far to the rear, tails too large | [corrected](corrected-edition.md#fix-mean-chord) |
| `vtp.phiLE`, `vtp.phi50` | [equation of a wing with two sides](limitations.md#err-fin-sweep) | sweep of the fin too large | [corrected](corrected-edition.md#fix-tail-geometry) |
| `htp.xMAC` | [dihedral added to x](limitations.md#err-tail-position) | very small | [corrected](corrected-edition.md#fix-centres-of-gravity) |
| `htp.posCoG`, `vtp.posCoG` | [trailing edge instead of leading edge; height of the fin](limitations.md#err-tail-position) | small | [corrected](corrected-edition.md#fix-centres-of-gravity) |
| `fuel.posCoG...` | [chord of the tanks](limitations.md#err-tank-chord) | tails slightly too small | [corrected](corrected-edition.md#fix-centres-of-gravity) |
| `aircraft.posNP` | [quarter chord added twice](limitations.md#err-neutral-point) | neutral point too far to the rear; no effect on other results | [corrected](corrected-edition.md#fix-neutral-point) |
| section at the strut in the CPACS file | [angle interpolated from zero](limitations.md#err-strut-twist) | 1.2° instead of about 2.8° in the example with a strut; no effect on other results | [corrected](corrected-edition.md#fix-strut-section) |

## References

- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold. With the aircraft data file on the website of the publisher.
- Kroo, I. *Aircraft Design: Synthesis and Analysis.* Stanford University, web pages. Not available for this check.
- Raymer, D. P. (2018). *Aircraft Design: A Conceptual Approach*, 6th ed. AIAA.
- Voit-Nitschmann, R. (2003). *Einführung in die Luftfahrttechnik.* Universität Stuttgart. Not available for this check.
