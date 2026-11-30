import pytest

from automation.plate_controller_client import SimulationPlateController


def test_simulation_move_and_status():
    plate = SimulationPlateController()
    plate.connect()
    status = plate.move_to(5.0, -3.0)
    assert status.roll_deg == 5.0
    assert status.pitch_deg == -3.0
    assert status.settled


def test_motion_limit():
    plate = SimulationPlateController()
    with pytest.raises(ValueError):
        plate.move_to(16.0, 0.0)
