# Protein Immunofluorescence Automation

A research prototype for readable, reusable lab automation. Common operations
(wash, replace liquid, incubate, aspirate, dispense) are kept separate from the
experimental recipe and from instrument-specific drivers.

## What lab members should open first

1. [`adapter/motion_viewer.html`](adapter/motion_viewer.html) and [`adapter/assembly_details.png`](adapter/assembly_details.png) — the final    plate adapter design.
2. [`adapter/plate_shaker.mp4`](adapter/plate_shaker.mp4) and [`adapter/plate_tilter.mp4`](adapter/plate_tilter.mp4) — live demonstration of mixing and tilting functionality of adapter.
3. [`protocols/immunofluorescence.py`](protocols/immunofluorescence.py) — the
   experiment-level entry point.
4. [`automation/operations.py`](automation/operations.py) — reusable lab actions.
5. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — how actions map to devices.
6. [`docs/PROTOCOL_MAPPING.md`](docs/PROTOCOL_MAPPING.md) — published 4i steps and
   adaptation assumptions.

To reuse the framework, implement the small device ports in `automation/` for
another robot/controller, then write a new `protocols/<experiment>.py` that
composes the generic actions. Protocol files should say *what* the experiment is
doing; adapters say *how* a particular instrument does it.

## Equipment profile

- Hamilton Microlab STARlet with a 1 mL span-8 arm and MPH96 head adapter.
- Custom two-axis plate adapter, controlled by the separate
  [`plate_controller.py`](plate_controller.py) process.
- The plate adapter CAD and related print files are in [`adapter/`](adapter/).

## Development setup

Python 3.11 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
python protocols/immunofluorescence.py
python plate_controller.py --function 2 --angle 5 --simulate
```

## Current status and safety

This repository is a software prototype. The automated hardware path is not
commissioned: several adapter methods remain stubs, CAD-to-deck calibration and
40 mm dish interior measurements are missing, and reagent volumes are not
validated for these dishes. Simulation does not establish collision safety,
liquid coverage, staining quality, or hardware behavior. Do not run this on a
real instrument or biological samples without supervised commissioning.

Calibration files, credentials, run logs, local SDK installations, and sample
data do not belong in this repository. See [`docs/PROGRESS.md`](docs/PROGRESS.md)
and [`docs/OPEN_QUESTIONS.md`](docs/OPEN_QUESTIONS.md).
