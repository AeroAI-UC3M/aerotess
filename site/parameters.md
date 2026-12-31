# Parameters

Every quantity that AeroTESS computes or reads in the edition `corrected`, as the code describes it. The example is the aircraft of the [tutorial](tutorial.md): *input* means that its file gives the value,
*calculated* that the program computed it, and *fixed by the program* that the program sets the value itself and keeps it.

- **Name.** Use it in your [input](input.md), split at the last point: `wing.refArea` is `refArea` in the component `wing`.
- **Unit and source.** Where the code does not say one, you read *not stated in the code*. Many of these quantities are ratios and have no unit.
- **Equation and source.** Where a page of the model shows the equation of the quantity, the entry links to it. That page describes the edition `legacy` and says whether the source was checked. The entry says whether the equation is another one here.
- **Differs from legacy.** The formula of the quantity, or its default value, was changed. A link leads to the [reason](corrected-edition.md). Most other quantities get other values too, because everything depends on everything.
- **Weak point, needs care.** A link leads to the [limitation](limitations.md) that affects the quantity directly. Other quantities can carry it on.

```{raw} html
:file: _generated/parameters.html
```
