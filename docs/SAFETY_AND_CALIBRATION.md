# Safety and Calibration

## Software stops

- Plate motion is rejected unless Hamilton is parked.
- Plate pose must be settled and within 0.30° before pipetting.
- XYZ targets are rejected outside configured workspace bounds.
- Volume checks prevent dish overflow and aspirating below residual volume.
- Fault, timeout, stale feedback, and communication-loss paths prohibit blind recovery.
- Physical operations require hardware and laboratory commissioning.

## Existing controller behavior

The current hardware implementation has a nominal ±15° software guard and 8°/s default.
It uses AS5600 feedback on channels 4 and 7 and releases coils after hardware runs.
The API must re-read and verify pose after a hold/release. The existing tilt command
defaults to indefinite holding and must not run until plate motion and operator ownership
are explicit.

## Recovery

After a fault:

1. stop all plate motion
2. maintain no blind homing
3. release coils only through established controller cleanup
4. retract Hamilton if it can do so safely
5. reconcile physical liquid and tray state
6. require an operator reset and rerun from a safe checkpoint
