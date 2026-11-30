# Architecture

## Device boundary

```text
VENUS / Hamilton Windows host
  StarClient/VantageClient
  -> HamiltonSafetyOrchestrator
  -> typed labware/liquid operations
  -> geometry target conversion
        |
        | localhost/LAN HTTP (replaceable transport)
        v
plate-controller Raspberry Pi
  plate-controller HTTP service
  existing plate_controller.py
  AS5600 encoders + stepper motors
```

## Modules

- `automation/operations.py`: protocol-agnostic operations composed by readable recipes.
- `automation/labware.py`: structured vessel/reagent/tip definitions.
- `automation/incubation.py`: generic timer primitives.
- `automation/safety.py`: device-independent interlock rules.
- `automation/plate_geometry.py`: adapter geometry and calibrated pose transforms.
- `automation/plate_controller_client.py`: replaceable plate-controller transport API.
- `automation/plate_service.py`: optional plate-side JSON HTTP service.
- `automation/hamilton_client.py`: Hamilton/VENUS adapter boundary.
- `automation/liquid_handling.py`: Hamilton-facing pipetting semantics and simulation accounting.
- `automation/workflow.py`: current experimental recipe orchestration (4i-specific; slated for `protocols/`).
- `automation/run_state.py`: checkpoints and operator-controlled recovery.
- `protocols/immunofluorescence.py`: experiment entry point.

The target split for an experiment author is:

```python
ops.wash("dish_1", "PBS", cycles=3, volume_ul=...)
ops.replace_solution("dish_1", "primary_antibody", volume_ul=...)
ops.incubate(minutes=...)
```

Protocol recipes should compose these intent-level operations in biological order.
The adapters map the intent to VENUS methods and the plate transport; experiment
authors should not need to know those APIs. The present code is a prototype of
this boundary, not a fully implemented instrument driver.

## Motion ownership

Before any plate command, the Hamilton pipeline must be parked and `plate_tip_inside=False`.
The plate command receives a command ID and bounded timeout. It is complete only after the
controller reports both encoders at the target and stable for the configured settle window.

The existing controller releases motor coils after a hardware run. The orchestrator must re-read
status before pipetting and may reject a pose if the plate has settled outside tolerance.

## Explicit limitations

- The pipette is not modeled as rotating to match a tilted dish.
- The software cannot infer dish internal floor geometry from the CAD.
- The 4i chemistry and 40 mm dish adaptation require biological commissioning.
- VENUS labware IDs and liquid classes must be resolved from the target instrument.

## Hamilton STARlet configuration

The target instrument is a Hamilton Microlab STARlet with an installed 96-channel
MPH96 head adapter and span-8 1 mL pipetting arm. Use `StarClient`, not
`VantageClient`.

- span-8 operations use the SDK 1 mL channel commands and a configured
  1 mL liquid class/tip; the normal channel list is 1–8.
- MPH96 operations use `tip_pick_up_mph96`, `aspirate_mph96`, and
  `dispense_mph96`; they require a 96-core-head liquid class.
- The span-8 arm should be used for single dishes and flexible reagent/source
  locations. MPH96 is suitable only for 96-well or spatially compatible plate
  operations, not arbitrary independent 40 mm dishes.
- The six-holder tray must be represented in a registered custom labware/layout
  definition before either pipetting mode is commissioned.
- MPH96 operates on compatible full/partial 96-well layouts; it is not the tool
  for independently addressed 40 mm dishes. Default to the span-8 arm for dish
  handling unless the actual STARlet geometry and specialized head workflow are
  explicitly validated.
