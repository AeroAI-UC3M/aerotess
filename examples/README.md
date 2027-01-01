# Examples

Inputs to try. They are examples, not validated aircraft designs.

| file | what it is |
|---|---|
| `first_aircraft.xml` | the first input of the tutorial: 175 seats, 4 100 km, Mach 0.785 |
| `CASE_UC3MX_2018/ToolInput.xml` | "Case A", a teaching case of Universidad Carlos III de Madrid (2018) with a few more inputs |
| `CASE_UC3MX_2018/toolOutput_cpacs3.xml` | the CPACS 3.5.1 file that AeroTESS 0.4.0 writes for Case A |
| `CASE_UC3MX_2018/toolOutput_cpacs3_legacy.xml` | the same with `--edition legacy` |

Run one of them into a new folder:

```sh
aerotess run examples/first_aircraft.xml --out first
aerotess run examples/CASE_UC3MX_2018/ToolInput.xml --out case_a
```

Each run takes a few seconds and ends with a line that starts with `aerotess: converged`. Read *Limitations* in the documentation
before you use the results. With `--edition legacy` you get the results of the versions before 0.3.
