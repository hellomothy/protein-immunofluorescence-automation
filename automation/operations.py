"""Reusable lab operations that are independent of any biological protocol.

These are intent-level actions. Concrete device adapters are responsible for
executing verified Hamilton, plate-controller, or simulation operations.
"""

from __future__ import annotations

from typing import Protocol


class PlatePort(Protocol):
    def move_to(self, roll: float, pitch: float, timeout_s: float = 60.0): ...
    def wait_until_settled(self, timeout_s: float = 60.0): ...


class LiquidPort(Protocol):
    def park_for_plate_motion(self) -> None: ...
    def transfer(self, source: str, destination: str, volume_ul: float): ...
    def aspirate_to_residual(self, vessel: str, residual_volume_ul: float): ...


class InterlockPort(Protocol):
    def verify_pose(self, status, roll: float, pitch: float) -> None: ...


class LabOperations:
    """Human-readable, protocol-agnostic operations for common lab workflows."""

    def __init__(
        self,
        liquid: LiquidPort,
        plate: PlatePort,
        interlocks: InterlockPort,
        level_pose: tuple[float, float] = (0.0, 0.0),
    ):
        self.liquid = liquid
        self.plate = plate
        self.interlocks = interlocks
        self.level_pose = level_pose

    def replace_solution(
        self,
        vessel: str,
        source: str,
        volume_ul: float,
        residual_ul: float,
    ) -> None:
        self.liquid.park_for_plate_motion()
        roll, pitch = self.level_pose
        status = self.plate.move_to(roll, pitch)
        self.interlocks.verify_pose(status, roll, pitch)
        self.liquid.aspirate_to_residual(vessel, residual_ul)
        self.liquid.transfer(source, vessel, volume_ul)

    def wash(
        self,
        vessel: str,
        wash_source: str,
        wash_volume_ul: float,
        cycles: int,
        residual_ul: float,
        pose: tuple[float, float] | None = None,
    ) -> None:
        if cycles < 1:
            raise ValueError("cycles must be positive")
        for _ in range(cycles):
            if pose is not None:
                self.liquid.park_for_plate_motion()
                status = self.plate.move_to(*pose)
                self.interlocks.verify_pose(status, *pose)
                status = self.plate.wait_until_settled()
                self.interlocks.verify_pose(status, *pose)
            self.liquid.aspirate_to_residual(vessel, residual_ul)
            self.liquid.park_for_plate_motion()
            roll, pitch = self.level_pose
            status = self.plate.move_to(roll, pitch)
            self.interlocks.verify_pose(status, roll, pitch)
            status = self.plate.wait_until_settled()
            self.interlocks.verify_pose(status, roll, pitch)
            self.liquid.transfer(wash_source, vessel, wash_volume_ul)
