"""Study with AeroTESS: the same aircraft with more and more slender wings. Needs first_aircraft.xml in the same folder."""
import aerotess

base = aerotess.read_input("first_aircraft.xml")
designs = {ratio: base.changed({"wing.aspectRatio": ratio}) for ratio in (7, 8, 9, 10, 11, 12, 13, 14)}
study = aerotess.run_many(designs, "aspect_ratio")

print("aspect ratio | span, m | wing, kg | fuel, kg | take-off, kg | warnings")
for ratio, result in study.items():
    if result.converged:
        print(f"{ratio:12} | {result['wing.span']:7.1f} | {result['wing.mWing']:8.0f} | {result['fuel.mFM']:8.0f} | "
              f"{result['aircraft.mTOM']:12.0f} | {len(result.warnings):8}")
        for warning in result.warnings:
            print("  ", warning)
    else:
        print(f"{ratio:12} | {result.outcome}: {result.message}")
