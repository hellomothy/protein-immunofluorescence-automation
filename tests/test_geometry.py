import math
import pytest

from automation.plate_geometry import PlateGeometry


def test_zero_pose_center():
    plate = PlateGeometry(measurement_status="TEST")
    pose = plate.dish_pose("A-1", 0.0, 0.0)
    assert pose["center"] == pytest.approx((21.3, 21.375, 33.5), abs=1e-9)
    assert pose["normal"] == pytest.approx((0.0, 0.0, 1.0), abs=1e-9)


def test_all_dishes_are_distinct():
    plate = PlateGeometry(measurement_status="TEST")
    points = [plate.dish_pose(f"{tray}-{holder}", 0.0, 0.0)["center"]
              for tray in ("A", "B") for holder in range(1, 4)]
    assert len(set(points)) == 6
    assert all(math.isfinite(v) for point in points for v in point)


def test_positive_negative_roll_and_pitch():
    plate = PlateGeometry(measurement_status="TEST")
    for roll in (-15.0, 0.0, 15.0):
        for pitch in (-15.0, 0.0, 15.0):
            pose = plate.dish_pose("A-1", roll, pitch)
            assert len(pose["center"]) == 3
            assert abs(sum(v*v for v in pose["normal"])-1.0) < 1e-9
