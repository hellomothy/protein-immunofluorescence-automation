# Protocol Mapping

The published 4i protocol was reviewed from the full Bio-protocol 4712 PDF.
The following is the fixed-sample post-preparation Section C translation.

| Original Section C step | Original volume/time | Automation stage | Dish assumption |
|---|---|---:|---|
| ddH2O wash ×5 | 100 µL/well, each wash | 5-cycle wash | adapt through measured coverage |
| Elution 1 | 100 µL EB | dispense | retain 30 µL residual placeholder |
| Elution incubation 1 | 10 min RT | timed incubation | cell-safe plate pose |
| ddH2O wash ×3 | 100 µL/well | 3-cycle wash | adapt through measured coverage |
| Elution 2 | 100 µL EB | dispense | 10 min RT |
| ddH2O wash ×3 | 100 µL/well | 3-cycle wash | 30 µL residual |
| Elution 3 | 100 µL EB | dispense | 10 min RT |
| PBS wash ×5 | 100 µL/well | 5-cycle wash | 30 µL residual |
| 4i blocking buffer | 30 µL sBB | dispense | 1 h RT |
| PBS wash ×5 | 100 µL/well | 5-cycle wash | 30 µL residual |
| Primary antibody | 30 µL 1° AS | dispense | 2 h RT |
| PBS wash ×5 | 100 µL/well | 5-cycle wash | 30 µL residual |
| Secondary antibody | 30 µL 2° AS | dispense | 1 h RT |
| PBS wash ×5 | 100 µL/well | 5-cycle wash | 30 µL residual |
| DNA stain | 100 µL DSS | dispense | 10 min RT |
| ddH2O wash ×5 | 100 µL/well | 5-cycle wash | 30 µL residual |
| Imaging buffer | 100 µL IB | dispense | rest 30–45 min |
| Imaging | external/manual | operator handoff | align with prior cycle roster |
| Next cycle | PBS ×5 then repeat Section C | cycle loop | maximum 25 cycles |

| Stage | Automated action | Plate pose | Precautions |
|---|---|---|---|
| fixed-sample confirmation | operator gate | level | confirm already-fixed and permeabilized state |
| elution | optional reagent addition | level/validated | protect cells; chemistry requires manual validation |
| ddH2O/PBS washing | reusable tilt-assisted wash | configurable aspiration pose | not assume liquid pool position |
| blocking | reagent transfer | level | use original/manual blocking time placeholder |
| primary antibody | reagent transfer | level | tip policy and concentration remain configurable |
| secondary antibody | reagent transfer | level | light protection |
| DNA stain | reagent transfer | level | light protection |
| imaging buffer | wash/replace to buffer | level | operator/connected imager checkpoint |
| imaging | explicit operator handoff | level | no unverified imager integration |
| elution and next cycle | repeated cycles | level | maximum configured 25 cycles |

Conventional one-round IF is cycle count 1 and may omit elution. Optional whole-protein
staining is not implemented until the published step is reviewed and validated.
