# Comparison with real aircraft

AeroTESS was run for 33 real airliners, and the results were compared with published values. This page says how, what came out, and what that is worth. The aircraft were computed with the formulas of version @{version}, on a standard day.

**It is a comparison, not a validation.** It shows how far the program is from aircraft that exist. It does not promise the same accuracy for a design of your own.

## How it was done

Every aircraft was computed at one design point: a payload and the range that the real aircraft reaches with it at its design take-off mass. The program got this payload and range, the wing area and shape, the fuselage, the number of seats, the cruise speed and
altitude, the bypass ratio, the take-off field length and the areas of the tails. It computed the **engine thrust, the empty mass, the fuel and the take-off mass.** All but the fuel are compared with the published values. For the fuel no published value was found.

- **Development set, 23 aircraft** of Airbus and Boeing. They were used while the [corrected edition](corrected-edition.md) was made: to find errors, and to see what a repair does. No constant was fitted to the results of this comparison. But one value, the [flap lift at take-off](corrected-edition.md#fix-flap-lift),
  was chosen with published field lengths of airliners, and many of them are of the same types. So this set cannot show on its own that the repairs are right.
- **Test set, 10 aircraft** that had never been computed with AeroTESS: MD-82, DC-10-30, MD-11, E190, 777-300ER, A320neo, 737-8, A330-900, E195-E2 and 787-8. The rules of the comparison, the inputs and the sentences for each possible outcome were written down first.
  Then the edition was closed. Then the ten aircraft were computed, once. Nothing was changed afterwards.

## Results

The thrust ratio is the computed thrust divided by the real one. The masses are deviations from the published value: the average, and in brackets the lowest and the highest.

| | Edition | Designs that converge | Thrust ratio | Empty mass | Take-off mass |
|---|---|---|---|---|---|
| **Development set** | `corrected` | **23 of 23** | 1.02 (0.80 to 1.31) | +2 % (−9 to +22 %) | +2 % (−8 to +17 %) |
| | `legacy` | 9 of 23 | 1.27 (0.92 to 1.55) | +8 % (−3 to +17 %) | +4 % (−3 to +9 %) |
| **Test set** | `corrected` | **10 of 10** | 0.99 (0.65 to 1.31) | +2 % (−11 to +14 %) | +2 % (−14 to +7 %) |
| | `legacy` | 5 of 10 | 1.38 (1.06 to 1.65) | +14 % (+8 to +25 %) | +8 % (+4 to +22 %) |

The rows of `legacy` hold only the designs that converge, so they are not the same aircraft as in the rows above them. To compare the formulas on the same ten aircraft, the start of the old calculation was made safer, and nothing else. All ten then converge. This is the typical deviation (root mean square):

| Test set, ten aircraft | Old formulas, safer start | `corrected` |
|---|---:|---:|
| Thrust ratio, deviation from 1 | 0.37 | **0.17** |
| Empty mass | 11.8 % | **6.6 %** |
| Take-off mass | 10.3 % | **6.0 %** |

These sentences were written down before the test, for the case that came true:

- **The corrections also help outside the set they were chosen with.**
- **The accuracy is similar to that of the development set.**
- **Ten aircraft are few.** No claim on statistical significance is made, and no accuracy is promised for a design that a user makes.

(comparison-weak)=
## Where it is weak

- **The DC-10-30 is worse with the corrections:** the computed thrust is 0.65 of the real one, and the take-off mass is 14 % too low. In the test set, three more aircraft are worse in a value: the E190 in thrust (0.79), the A330-900 in the take-off mass (7 % too high) and slightly in the empty mass, and the 787-8 in the empty mass (3 % too low).
- **In the development set, too, not every aircraft gets better.** With the same safer start for the old formulas, 22 of the 23 aircraft can be compared: `corrected` is closer to the real aircraft in thrust for 19, in empty mass for 16 and in take-off mass for 16.
- **The 747-400 stays far off:** empty mass 22 % and take-off mass 17 % too high.
- **The thrust hangs on the take-off field.** The field length sets the thrust of all ten aircraft of the test. An error in a published length goes almost one to one into the thrust. For the DC-10-30 and the A320neo the published lengths differ by 5 to 7 %.
- **New engines with a very high bypass ratio use too much fuel in the program.** For the 787-8 and the A330-900 the mission fuel comes out about 23 % higher than the published masses leave room for. The masses of these two aircraft are closer than that, so errors cancel.
- **Two inputs of the development set were not good, and both make the calculated fuel too high.** Ten of the 23 aircraft cruise at 39 000 ft from the first minute, which an aircraft at full mass can hardly do (3 to 11 % more fuel than at 35 000 ft), and three of the 23 (A330-200, 747-400, 777-200ER) have a turbine temperature for which we know no source (5 to 6 % more fuel). The ten aircraft of the test have neither problem, and we leave the tables as they are, because the rules said that this comparison is made once.
- **The test itself has one input that was not good:** for the A330-900 we used a range of 13 242 km from a fact sheet instead of the 12 576 km in the chart of the maker, and this makes its calculated fuel 6 to 7 points too high.
- **Some aircraft of the test are not strangers.** The mass formulas of the program rest on data that include the MD-82, DC-10-30, MD-11 and 777-300ER. Published take-off data of the MD-82, DC-10-30 and MD-11 helped to choose between two formulas for the take-off field.
  And the A320neo, 737-8, A330-900, 777-300ER and MD-82 have relatives in the development set.

For the six aircraft that are not in the data of the mass formulas, the typical deviation is 3.6 % for the empty mass and 4.6 % for the take-off mass.

(comparison-thrust)=
## If you know the engine

With the real thrust as an input, the 23 aircraft of the development set give:

| Edition | Designs that converge | Empty mass | Take-off mass |
|---|---|---|---|
| `corrected` | 23 of 23 | +2 % (−8 to +18 %) | +2 % (−7 to +17 %) |
| `legacy` | 16 of 23 | +3 % (−6 to +14 %) | +1 % (−5 to +7 %) |

**With the real thrust, the two editions are about equally good in the masses.** On the same 22 aircraft, with the safer start for the old formulas, `corrected` is closer in the empty mass for 15 and in the take-off mass for only 10. The typical deviation is 6.4 % instead of 7.6 % in the empty mass, and 5.5 % instead of 6.1 % in the take-off mass.
Without the 747-400 it is 4.1 % instead of 3.8 % in the take-off mass. Most of the gain of `corrected` lies in the thrust and in the number of designs that converge.

Give `engine.thrustTOISA`, the thrust of one engine in newtons at sea level on a standard day. The take-off field length then no longer sizes the engine: check it separately.

## Sources

**Development set.** Field length, payload, range and empty mass come from the airport planning documents of the manufacturers; for the three A340 the design point comes from a book. The dimensions, the tail areas and the cruise point come mostly from Jenkinson, Simpkin and Rhodes,
*Civil Jet Aircraft Design* (Arnold, 1999), and its data files.

**Test set.** The masses come mostly from documents of the manufacturers, the dimensions from such documents, from the same book and from open databases. For three aircraft (A320neo, 737-8, 787-8) the design range comes from an encyclopedia on the web, and the empty mass of the 787-8 from another website.
For seven, the payload is the number of passengers times about 100 kg. The shape of the tails (not their area) is the median of the development set.

**Engines.** Thrust and bypass ratio come from the engine emissions databank of ICAO and from type-certificate data sheets.

Not every input could be confirmed in a second document.
