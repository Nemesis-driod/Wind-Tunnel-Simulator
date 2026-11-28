
# E387 Airfoil Experimental Data

Source:
https://m-selig.ae.illinois.edu/pd/pub/lsat/vol1/E387A.DRG

Airfoil: E387
Condition: Clean

Observations: 55
Reynolds groups: 5
Angles per group: 11

Columns in parsed CSV:
- reynolds
- alpha_deg
- cl
- cd

The original DRG file is preserved alongside the parsed CSV.

## Interpolation

The aerodynamic lookup module uses:
1. Linear interpolation across angle of attack.
2. Linear interpolation in logarithmic Reynolds number
   between bracketing experimental groups.

Extrapolation outside measured ranges is rejected.

## Scientific limitations

These measurements describe an E387 airfoil section.
They do not represent a complete aircraft or vehicle.

Interpolated results are estimates, not experimental measurements.

Review the original data provider's terms before redistributing
the dataset as part of a commercial game.
