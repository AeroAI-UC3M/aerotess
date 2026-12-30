# Parameters

Every quantity that AeroTESS computes or reads, as the code describes it. The example is the aircraft of the [tutorial](tutorial.md): *input* means that its file gives the value,
*calculated* that the program computed it, and *fixed by the program* that the program sets the value itself and keeps it.

- **Name.** Use it in your [input](input.md), split at the last point: `wing.refArea` is `refArea` in the component `wing`.
- **Unit and source.** Where the code does not say one, you read *not stated in the code*. Many of these quantities are ratios and have no unit.
- **Equation and source.** Where a page of the model shows the equation of the quantity, the entry links to it. That page also says whether the source was checked.
- **Known error.** A link leads to the [limitation](limitations.md) that affects the quantity directly. Other quantities can carry the error on.

```{raw} html
:file: _generated/parameters.html
```
