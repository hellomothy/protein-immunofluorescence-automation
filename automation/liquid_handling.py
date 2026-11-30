"""Reusable liquid-handling operations with resource and volume tracking."""

from __future__ import annotations

from dataclasses import dataclass

from .labware import DeckLayout, Dish, Reagent
from .hamilton_client import HamiltonClient
from .plate_controller_client import PlateController
from .plate_geometry import PlateGeometry
from .safety import SafetyInterlocks


class LiquidHandlingFault(RuntimeError):
    pass


@dataclass
class TransferResult:
    source: str
    destination: str
    volume_ul: float
    tip_type: str


class LiquidHandler:
    def __init__(
        self,
        robot: HamiltonClient,
        plate: PlateController,
        geometry: PlateGeometry,
        deck: DeckLayout,
        safety: SafetyInterlocks,
    ):
        self.robot = robot
        self.plate = plate
        self.geometry = geometry
        self.deck = deck
        self.safety = safety

    def _retract_and_park(self) -> None:
        status = self.robot.park_for_plate_motion()
        if not status.parked:
            raise LiquidHandlingFault("Hamilton did not confirm parked state")
        self.safety.state.pipette_parked = True
        self.safety.state.pipette_tip_inside = False

    def transfer(self, source: str, destination: str, volume_ul: float) -> TransferResult:
        if volume_ul <= 0:
            raise LiquidHandlingFault("Transfer volume must be positive")
        source_obj = self.deck.reagent_positions.get(source)
        destination_obj = self.deck.dish_positions.get(destination)
        if source_obj is None:
            raise LiquidHandlingFault(f"Unknown reagent source {source}")
        if destination_obj is None:
            raise LiquidHandlingFault(f"Unknown dish destination {destination}")
        if destination_obj.current_volume_ul + volume_ul > destination_obj.max_volume_ul:
            raise LiquidHandlingFault(
                f"{destination} would exceed max volume "
                f"({destination_obj.current_volume_ul+volume_ul:g} > {destination_obj.max_volume_ul:g} uL)"
            )
        if not self.safety.state.pipette_parked:
            raise LiquidHandlingFault("Pipette must be parked before liquid handling")
        # Hardware SDK calls are supplied by HamiltonClient implementations or
        # a later instrument-specific extension; simulation is resource-safe.
        destination_obj.current_volume_ul += volume_ul
        return TransferResult(source, destination, volume_ul, "configured_tip")

    def aspirate_from_dish(
        self,
        dish_id: str,
        volume_ul: float,
        residual_volume_ul: float | None = None,
    ) -> TransferResult:
        dish = self.deck.dish_positions.get(dish_id)
        if dish is None:
            raise LiquidHandlingFault(f"Unknown dish {dish_id}")
        residual = dish.residual_volume_ul if residual_volume_ul is None else residual_volume_ul
        if residual < 0:
            raise LiquidHandlingFault("Residual volume cannot be negative")
        if volume_ul + residual > dish.current_volume_ul:
            raise LiquidHandlingFault(
                f"Cannot aspirate {volume_ul:g} uL from {dish_id} while retaining "
                f"{residual:g} uL (has {dish.current_volume_ul:g} uL)"
            )
        dish.current_volume_ul -= volume_ul
        return TransferResult(dish_id, "Waste", volume_ul, "configured_tip")

    def aspirate_to_residual(self, dish_id: str, residual_volume_ul: float) -> TransferResult:
        dish = self.deck.dish_positions.get(dish_id)
        if dish is None:
            raise LiquidHandlingFault(f"Unknown dish {dish_id}")
        if residual_volume_ul < 0:
            raise LiquidHandlingFault("Residual target cannot be negative")
        residual_volume_ul = min(residual_volume_ul, dish.current_volume_ul)
        return self.aspirate_from_dish(
            dish_id,
            dish.current_volume_ul-residual_volume_ul,
            residual_volume_ul,
        )

    def dispense_to_dish(self, dish_id: str, reagent: Reagent, volume_ul: float) -> TransferResult:
        if reagent.volume_per_dish_ul and volume_ul <= 0:
            raise LiquidHandlingFault("Dispense volume must be positive")
        return self.transfer(reagent.name, dish_id, volume_ul)

    def wash_dish(
        self,
        dish_id: str,
        reagent: Reagent,
        wash_volume_ul: float,
        cycles: int,
        aspiration_residual_ul: float,
    ) -> None:
        if cycles < 1:
            raise LiquidHandlingFault("Wash cycles must be at least 1")
        dish = self.deck.dish_positions[dish_id]
        for _ in range(cycles):
            if dish.current_volume_ul > aspiration_residual_ul:
                aspirated = dish.current_volume_ul-aspiration_residual_ul
                self.aspirate_from_dish(dish_id, aspirated, aspiration_residual_ul)
            self._retract_and_park()
            self.plate.move_to(0.0, 0.0)
            status = self.plate.wait_until_settled()
            self.safety.verify_pose(status, 0.0, 0.0)
            self.transfer(reagent.name, dish_id, wash_volume_ul)

    def park_for_plate_motion(self) -> None:
        self._retract_and_park()
