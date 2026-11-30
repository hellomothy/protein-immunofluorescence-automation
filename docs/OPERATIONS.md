# Operations

## What goes in a protocol file

Protocol files should read like an experimental procedure and compose the
reusable operations in `automation/operations.py`. They should name experimental
actions and parameters, not VENUS methods or motor-control details. To add a
different assay, create a new protocol module and reuse `wash`,
`replace_solution`, incubation, and operator-checkpoint operations.

Hardware-specific behavior belongs behind ports/adapters. This lets a protocol
be run in simulation or on a different liquid handler without rewriting its
biological sequence.

## Simulation

```bash
python3 protocols/immunofluorescence.py
python3 -m pytest -q tests
```

## Plate preview/simulation

```bash
python3 plate_controller.py --function 2 --angle 5 --simulate
python3 plate_controller.py --status
```

## Plate bridge

The HTTP bridge in `automation/plate_service.py` is a simulation-ready JSON service.
It does not grant hardware control by itself. A hardware implementation must wrap
`plate_controller.py` or expose validated direct controller operations.

## Precommissioning

No real pipetting or plate motion is authorized by these modules until:

- deck and custom labware are registered in VENUS
- liquid classes and tip types are validated
- plate home/calibration exists
- device network bridge is tested
- workspace bounds and clearances are measured
- biology and liquid volumes are approved
