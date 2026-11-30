from automation.operations import LabOperations
from automation.plate_controller_client import PlateStatus


class FakeLiquid:
    def __init__(self):
        self.calls = []

    def park_for_plate_motion(self):
        self.calls.append(("park",))

    def aspirate_to_residual(self, vessel, residual_volume_ul):
        self.calls.append(("aspirate_to_residual", vessel, residual_volume_ul))

    def transfer(self, source, destination, volume_ul):
        self.calls.append(("transfer", source, destination, volume_ul))


class FakePlate:
    def move_to(self, roll, pitch, timeout_s=60.0):
        return PlateStatus(roll, pitch, False, True, None, 1.0, settled=True)

    def wait_until_settled(self, timeout_s=60.0):
        return PlateStatus(0.0, 0.0, False, True, None, 1.0, settled=True)


class FakeInterlocks:
    def verify_pose(self, status, roll, pitch):
        assert status.settled
        assert status.roll_deg == roll
        assert status.pitch_deg == pitch


def test_replace_solution_sequence_is_readable_and_interlocked():
    liquid = FakeLiquid()
    ops = LabOperations(liquid, FakePlate(), FakeInterlocks())
    ops.replace_solution("Dish A", "PBS", 100.0, residual_ul=20.0)
    assert liquid.calls == [
        ("park",),
        ("aspirate_to_residual", "Dish A", 20.0),
        ("transfer", "PBS", "Dish A", 100.0),
    ]
