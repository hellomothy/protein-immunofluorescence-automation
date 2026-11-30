# Contributing

## Development workflow

1. Create a topic branch from `main`.
2. Keep protocol intent, generic operations, and device-specific code separate.
3. Add focused tests for behavior changed.
4. Run `python -m pytest`.
5. Update the relevant safety/protocol documentation.
6. Open a pull request describing test results and any hardware assumptions.

## Safety and scientific review

Never enable real hardware execution or change biological conditions without
review and supervised commissioning. Simulation tests software sequencing only.
Do not commit calibration data, instrument credentials, sample identifiers, or
laboratory-sensitive logs.

## New protocols

A protocol should declare the ordered experimental steps and compose reusable
operations. It should not copy motor mathematics, VENUS API calls, deck-specific
coordinates, or tip/labware internals into the protocol script.
