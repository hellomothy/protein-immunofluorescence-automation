import pytest

from automation.plate_controller_client import PlateStatus
from automation.plate_geometry import PlateGeometry
from automation.safety import SafetyInterlocks, SafetyFault


def test_plate_motion_requires_verified_park():
    safety = SafetyInterlocks(PlateGeometry(measurement_status="TEST"))
    with pytest.raises(SafetyFault):
        safety.require_parked_for_plate_motion()


def test_stale_pose_is_rejected():
    safety = SafetyInterlocks(PlateGeometry(measurement_status="TEST"))
    status = PlateStatus(
        roll_deg=5.8,
        pitch_deg=0.0,
        is_moving=False,
        calibrated=True,
        fault=None,
        timestamp=0.0,
        settled=True,
    )
    with pytest.raises(SafetyFault):
        safety.verify_pose(status, 5.0, 0.0)


def test_outside_workspace_is_rejected():
    safety = SafetyInterlocks(
        PlateGeometry(measurement_status="TEST"),
        workspace_bounds_mm=((0.0, 100.0), (0.0, 100.0), (0.0, 100.0)),
    )
    with pytest.raises(SafetyFault):
        safety.validate_xyz((101.0, 50.0, 50.0))
