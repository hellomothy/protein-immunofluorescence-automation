"""Hardware and sequencing interlocks."""

from __future__ import annotations

from dataclasses import dataclass

from .plate_controller_client import PlateStatus
from .plate_geometry import PlateGeometry


class SafetyFault(RuntimeError):
    pass


@dataclass
class SafetyState:
    pipette_parked: bool = False
    pipette_tip_inside: bool = False
    plate_owner: str | None = None
    verified_roll_deg: float | None = None
    verified_pitch_deg: float | None = None


class SafetyInterlocks:
    def __init__(
        self,
        geometry: PlateGeometry,
        roll_tolerance_deg: float = 0.30,
        pitch_tolerance_deg: float = 0.30,
        workspace_bounds_mm: tuple[tuple[float, float], tuple[float, float], tuple[float, float]] | None = None,
    ):
        self.geometry = geometry
        self.roll_tolerance_deg = roll_tolerance_deg
        self.pitch_tolerance_deg = pitch_tolerance_deg
        self.workspace_bounds_mm = workspace_bounds_mm
        self.state = SafetyState()

    def acquire_plate(self, owner: str) -> None:
        if self.state.plate_owner not in (None, owner):
            raise SafetyFault(f"Plate is owned by {self.state.plate_owner}; refusing {owner}")
        self.state.plate_owner = owner

    def release_plate(self, owner: str) -> None:
        if self.state.plate_owner == owner:
            self.state.plate_owner = None

    def require_parked_for_plate_motion(self) -> None:
        if not self.state.pipette_parked:
            raise SafetyFault("Hamilton pipette is not in a verified parked state")
        if self.state.pipette_tip_inside:
            raise SafetyFault("Refusing plate motion while a pipette tip is inside/near a dish")

    def verify_pose(self, status: PlateStatus, roll: float, pitch: float) -> None:
        if status.fault:
            raise SafetyFault(f"Plate controller fault: {status.fault}")
        if status.is_moving or not status.settled:
            raise SafetyFault("Plate motion is not complete")
        if abs(status.roll_deg-roll) > self.roll_tolerance_deg:
            raise SafetyFault(
                f"Roll pose mismatch: requested {roll:+.3f}, measured {status.roll_deg:+.3f}"
            )
        if abs(status.pitch_deg-pitch) > self.pitch_tolerance_deg:
            raise SafetyFault(
                f"Pitch pose mismatch: requested {pitch:+.3f}, measured {status.pitch_deg:+.3f}"
            )
        self.state.verified_roll_deg = status.roll_deg
        self.state.verified_pitch_deg = status.pitch_deg

    def require_verified_pose_before_pipetting(self) -> None:
        if not self.state.pipette_parked:
            raise SafetyFault("Pipette must be parked before plate is verified")

    def validate_xyz(self, xyz: tuple[float, float, float]) -> None:
        if self.workspace_bounds_mm is None:
            return
        for value, (low, high) in zip(xyz, self.workspace_bounds_mm):
            if not low <= value <= high:
                raise SafetyFault(f"XYZ target {xyz} is outside calibrated workspace")
