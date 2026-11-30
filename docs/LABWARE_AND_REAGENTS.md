# Labware and Reagent Recommendations

## Container recommendations

| Reagent | Container | Reason |
|---|---|---|
| PBS and frequent washes | 50 mL tube or large reservoir | high volume |
| ddH2O | reservoir | high-volume wash |
| blocking buffer | reservoir if volume is high | balance dead volume and consumption |
| elution buffer | reservoir or compatible 50 mL tube | repeated cycle consumption |
| primary antibody | 1.5 mL tube or small low-dead-volume well | cost and stability |
| secondary antibody | light-protected 1.5 mL tube or small well | cost/light sensitivity |
| DNA stain | light-protected small tube/well | small volume/light sensitivity |
| imaging buffer | compatible reservoir or tube | avoid unnecessary dead volume |

## Default 40 mm dish assumptions

The software does not claim a validated fill volume. The initial placeholders are 100 µL
per step and 30 µL residual volume. These are not transferred to real hardware until
physical coverage, pooling, dead volume, and overflow testing is complete.

## Allocation example for one 40 mm dish and one Section C cycle

| Reagent | Steps/dish | Per-step µL | Prepared quantity + allowance placeholder |
|---|---:|---:|---:|
| ddH2O | 5 + 3 + 3 + 5 | 100 | 1600 µL × cycle-level allowance |
| PBS | 5 + 5 + 5 + 5 + 5 | 100 | 2500 µL × cycle-level allowance |
| Elution buffer | 3 | 100 | 300 µL + dead volume |
| 4i blocking buffer (sBB) | 1 | 30 | 30 µL + dead volume |
| Primary antibody solution | 1 | 30 | 30 µL + dead volume |
| Secondary antibody solution | 1 | 30 | 30 µL + dead volume |
| DNA stain solution | 1 | 100 | 100 µL + dead volume |
| Imaging buffer | 1 | 100 | 100 µL + dead volume |

The values above reflect the published per-well protocol. They must be recomputed
for the measured 40 mm recessed region and remain placeholders until coverage,
residual-volume, and overflow validation.

## Resource calculation

Total preparation volume for `D` dishes and `C` repeated uses:

```text
D * C * reagent_per_dish_ul + dead_volume_ul + preparation_allowance_ul
```
