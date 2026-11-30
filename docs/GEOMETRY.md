# Geometry and Calibration

## CAD facts

The adapter uses a pitch pivot at `(63.9, 0, 36) mm` and pitches the moving frame around Y.
Each tray is translated to its A/B row and rolled around X. Tray A dish holders are at
CAD X `(21.3, 63.9, 106.5)`, tray top Z `33.5 mm`. The missing `gear_profiles.scad` file is
required for full CAD rendering, but does not describe the dish interior.

## Transformation chain

```text
dish local
  -> dish/holder offset
  -> tray roll X
  -> moving-frame pitch Y around (63.9,0,36)
  -> adapter origin
  -> measured deck transform
  -> Hamilton deck
```

The pipette has no modeled orientation axis. XYZ points are computed, but the dish normal
is not applied as pipette rotation.

## Calibration procedure

1. Level and save both encoder home positions.
2. Teach the adapter origin and one known dish center at the Hamilton deck.
3. Record at least the origin, X-axis, Y-axis, and dish rim reference points.
4. Enter measured deck translation/rotation and dish dimensions.
5. Change calibration status to `MEASURED`.
6. Repeat for both tray rows and all six holders.
7. Validate by slow supervised motion, rim approaches, and low-volume test liquids.

## Required physical measurements

- central recessed floor Z
- rim Z
- recessed region diameter
- usable floor diameter
- maximum safe working volume
- tip outer diameter and measured penetration height
- exact dish orientation/holder seating repeatability
