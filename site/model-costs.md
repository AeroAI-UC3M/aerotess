# Model: operating costs

:::{admonition} This page describes the edition `legacy`
:class: important

Without `--edition`, the program uses the edition [`corrected`](corrected-edition.md). These changes of `corrected` touch this page:

- [Price of fuel](corrected-edition.md#fix-fuel-price): `aircraft.priceFuel`
- [Price of the engines](corrected-edition.md#fix-engine-price): `aircraft.costCap`
- [Reserve fuel](corrected-edition.md#fix-reserve-fuel): `aircraft.costFuel`, `aircraft.costEmissionTrade`, `aircraft.costMaintenance`

The other equations of this page are the same in both editions. In the text below, "the program" is the edition `legacy`.
:::

This page describes how the edition `legacy` of AeroTESS @{version} calculates the direct operating costs. **The equations are written as the program evaluates them, errors included.** All known errors on this page are listed [at the end](#known-errors-in-the-costs), and those of the whole program in
[Limitations](limitations.md).

The equations were compared with the results of the program: written as below, they give its numbers. To repeat this with your own design, save {download}`check_model_costs.py <_static/downloads/check_model_costs.py>` in your folder and type:

```sh
aerotess run design.xml --out legacy_results --edition legacy
python check_model_costs.py legacy_results/aerotess.m
```

The script names every quantity that differs, also one that you fixed in the input.

## How to read this page

**Names.** Each quantity has the name used in the output files, for example `aircraft.DOC`. The equations use the short symbols of the tables.

**Unit.** All costs are in euros **per flight hour**. For the cost of one flight, multiply by `aircraft.tFlight`.

**Prices.** The prices are those of about 2009 and 2010. The program does not correct them for inflation. Use the costs to compare designs, not as a forecast.

**The costs do not change the design.** They are calculated from the finished aircraft. The flight is always the design mission: full design range with the design payload.

**Source status.** Each source has one of these marks:

| Mark | Meaning |
|---|---|
| **Checked** | The equation and its constants were compared with the page given. |
| **Checked in a second source** | The source named by the program was not available. The comparison was made with another publication, which is named. |
| **Not checked** | The program names a source that could not be obtained. |

## Method

`aircraft.DOC` follows the simplified method of TU Berlin:

```
DOC = C1 + C2

C1 = costCap + costCrew                       (fixed costs of the year)
C2 = costFuel + costLanding + costGround
     + costNavigation + costMaintenance       (costs of the flight)
```

**Source.** J. Thorbeck, *Simplified DOC model*, TU Berlin, with remarks by D. Scholz (2013). The document was not available. Checked in a second source: the summary of the method on the CeRAS website of RWTH Aachen, and Fonseca (2021), pp. 62 to 64. Both were read by automatic text extraction. All constants on this page agree with them, except where a note says otherwise.

## Flight time and flights per year

```
tFlight      = (timeCLIMB + timeCR + timeDESCENT) / 3600
flightCycles = (8760 - 2748.8) / (tFlight + 1.83)
```

| Quantity | Meaning | Unit |
|---|---|---|
| `aircraft.tFlight` | flight time | h |
| `aircraft.flightCycles` | flights per year | - |

8760 h is one year, 2748.8 h the time on the ground for maintenance and night closing, and 1.83 h the time on the ground for each flight.

**[Known error](limitations.md#err-climb-speed), [corrected](corrected-edition.md#fix-climb-speed).** The climb and descent times are too long; see [Model: performance and field lengths](model-performance.md#climb-and-descent). The flight time is therefore too long as well.

## Fixed costs

### Capital, `aircraft.costCap`

```
costCap = ( 1150*(mOE - n*mEng) + 2500*n*mEng ) * (a + 0.005) / (tFlight * flightCycles)

a = 0.05 * (1 - 0.1*w) / (1 - w)         w = (1/1.05)^14
```

| Symbol | Parameter or meaning |
|---|---|
| mOE | `aircraft.oEM`, operating empty mass, kg |
| mEng | `engine.mEngine`, mass of **all** engines, kg |
| n | `engine.nEngine` |
| a | `aircraft.aFactor`, yearly share for interest and depreciation, 0.0959 |

The prices are 1150 € per kg for the aircraft without engines and 2500 € per kg for the engines. The interest is 5 %, the depreciation period 14 years, the residual value 10 % and the insurance 0.5 % of the price per year.

**[Known error](limitations.md#err-engine-capital), [corrected](corrected-edition.md#fix-engine-price).** The source multiplies the mass of **one** engine by the number of engines. The program does the same with the mass of all engines, so the engines are counted n times.

### Crew, `aircraft.costCrew`

```
costCrew = 5 * (60000*nFA + 300000) / (tFlight * flightCycles)
```

nFA is the number of flight attendants, one for every 50 seats, rounded up. The numbers are yearly salaries in euros: 60 000 for a flight attendant and 300 000 for both pilots. Each aircraft has 5 crews.

## Costs of the flight

### Fuel, `aircraft.costFuel`

```
costFuel  = 0.716 * priceFuel * mF / tFlight
priceFuel = 1.94 / 3.78541 * 0.804
```

| Symbol | Parameter or meaning |
|---|---|
| mF | `fuel.mFM`, mission fuel **with reserves**, kg |
| 0.716 | `aircraft.USDexchangeEURO`, euros per dollar, average of 2009 |
| 1.94 | price in dollars per US gallon, average of 2009 |
| 3.78541, 0.804 | litres per gallon; density of the fuel in kg per litre |

**Source of the price.** U.S. Energy Information Administration and Bureau of Transportation Statistics. Not checked.

**[Known error](limitations.md#err-fuel-price), [corrected](corrected-edition.md#fix-fuel-price).** A price per litre must be **divided** by the density to give a price per kg. The program multiplies. It uses 0.412 $/kg; the correct value is 0.637 $/kg.

**[Known error](limitations.md#err-cost-reserves), [corrected](corrected-edition.md#fix-reserve-fuel).** The method counts the fuel that the flight burns. The program counts the mission fuel, and that includes the reserves, which are normally not burnt. In the designs that were checked, the fuel cost is 14 to 31 % too high for this reason. `aircraft.costEmissionTrade` has the same error.

**You can give your own price** with `aircraft.priceFuel` in dollars per kg.

### Fees

```
costLanding    = 0.01 * mTOM / tFlight
costGround     = 0.1 * mPL / tFlight
costNavigation = R * sqrt(mTOM/50000) / tFlight
```

| Symbol | Parameter | Unit |
|---|---|---|
| mTOM | `aircraft.mTOM` | kg |
| mPL | `payload.mPayload` | kg |
| R | `aircraft.desRange` | here in km |

**Limit.** The navigation fee is that for flights inside Europe. The method reduces it to 70 % for flights over the Atlantic and to 60 % for flights to the Far East. The program does not. For long-range aircraft the fee is too high.

### Maintenance, `aircraft.costMaintenance`

```
costMaintenance = ( MA + MP + ME ) / tFlight

MA = m*(0.21*tFlight + 13.7) + 57.7
MP = 50*(1 + 2) * ( (0.655 + 0.01*m)*tFlight + 0.254 + 0.01*m )
ME = n * ( 1.5*Ts + 30.5*tFlight + 10.6 )
```

| Symbol | Meaning |
|---|---|
| MA, MP | airframe: material and labour, € per flight |
| ME | engines, € per flight |
| m | operating empty mass in t |
| Ts | `engine.thrustTOISA`, rated thrust of one engine in t (0.0001019 t per N) |

50 € per hour is the labour rate, and 2 is the overhead as a multiple of the labour cost.

**[Known error](limitations.md#err-cost-reserves), [corrected](corrected-edition.md#fix-reserve-fuel).** The second sources have 57.5 instead of 57.7. The difference is 0.2 € per flight.

## The second account: `aircraft.COO` and `aircraft.COC`

The program also writes the cost of ownership and the cash operating cost, from an older method. **Do not add them to `aircraft.DOC`:** they describe the same costs a second time.

```
COO = costDepreciation + costInsurance          (costInterest is always 0)
COC = costCrew + costFuel + costNavigation + costLanding + costGround
      + costMaintenance + costEmissionTrade

priceAircraft    = 1370 * mOE
utilization      = (8760 - 2750) / (1 + 1.83/tFlight)
tBlock           = tFlight + 0.35
flights          = utilization / tBlock
costDepreciation = priceAircraft * 0.06*(1 - 0.1*w)/(1 - w) / (tFlight*flights)
                   with w = (1/1.1)^14
costInsurance    = 0.01 * priceAircraft / (tFlight*flights)
```

`costEmissionTrade` is the price of the CO2 certificates of the year 2012: 20 € per t of CO2, 3.15 kg of CO2 per kg of fuel, and a share of 26.9 % of all flights for Europe.

**Not decided.** In `costDepreciation`, w is made with the residual value, 1/1.1. The method of TU Berlin has the interest rate at this place, which would be 1/1.06. If that is right here too, the depreciation is 23 % too low. The source of the program could not be read. Only `aircraft.COO` is concerned.

**Source.** M. Weiss (2008), a comparison of cost methods for Airbus and universities. Not checked. Block time: Jenkinson et al. (1999), p. 322, with 0.25 h on the ground and 0.1 h of manoeuvres in the air; checked. Emissions: Johanning and Scholz (2012), Eqs 15 to 23; not checked.

`aircraft.costAircraftMaintenance`, `aircraft.costEngineMaintenance`, `aircraft.nPilot`, `aircraft.nCabinCrew` and `aircraft.inflation` are written but enter no other result.

## Known errors in the costs

| Quantity | Error | Effect | In `corrected` |
|---|---|---|---|
| `aircraft.priceFuel` | [multiplied by the density instead of divided](limitations.md#err-fuel-price) | fuel cost 35 % too low | [corrected](corrected-edition.md#fix-fuel-price) |
| `aircraft.costFuel`, `aircraft.costEmissionTrade` | [reserves counted as burnt](limitations.md#err-cost-reserves) | 14 to 31 % too high | [corrected](corrected-edition.md#fix-reserve-fuel) |
| `aircraft.costCap` | [mass of all engines multiplied by the number of engines](limitations.md#err-engine-capital) | capital cost too high | [corrected](corrected-edition.md#fix-engine-price) |
| `aircraft.costMaintenance` | [57.7 instead of 57.5](limitations.md#err-cost-reserves) | 0.2 € per flight | [corrected](corrected-edition.md#fix-reserve-fuel) |
| `aircraft.costDepreciation` | residual value used as interest rate: not decided | possibly 23 % too low; only `aircraft.COO` | [the same](limitations.md#lim-depreciation) |
| `aircraft.tFlight` | [climb and descent times too long](limitations.md#err-climb-speed) | all costs per hour slightly wrong | [corrected](corrected-edition.md#fix-climb-speed) |

## References

- CeRAS, *Direct Operating Costs*. RWTH Aachen University, website of the reference aircraft CSR-01.
- Fonseca, D. (2021). *Direct Operating Costs, Fuel Consumption, and Layout of the Airbus A321LR.* Bachelor thesis, HAW Hamburg. doi:10.15488/19167.
- Jenkinson, L. R., Simpkin, P., Rhodes, D. (1999). *Civil Jet Aircraft Design.* Arnold.
- Johanning, A., Scholz, D. (2012). *Evaluation of Worldwide Noise and Pollutant Emission Costs for Integration into Direct Operating Cost Methods.* Deutscher Luft- und Raumfahrtkongress.
- Thorbeck, J., Scholz, D. (2013). *DOC-Assessment Method.* TU Berlin and HAW Hamburg. Not available for this check.
- Weiss, M. (2008). *Analyse und Vergleich von DOC-Modellen.* Not available for this check.
