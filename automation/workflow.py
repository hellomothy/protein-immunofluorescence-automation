"""Hardware-independent immunofluorescence workflow orchestration."""

from __future__ import annotations

from dataclasses import dataclass

from .liquid_handling import LiquidHandler
from .plate_controller_client import PlateController
from .safety import SafetyInterlocks
from .run_state import RunState
from .operations import LabOperations


@dataclass(frozen=True)
class StainingConfig:
    cycles: int = 1
    wash_counts: dict[str, int] | None = None
    wash_volume_ul: float = 100.0
    aspiration_residual_ul: float = 30.0
    primary_incubation_s: int = 3600
    secondary_incubation_s: int = 3600
    imaging_buffer_volume_ul: float = 100.0
    protected_from_light: bool = True

    def __post_init__(self) -> None:
        if self.cycles < 1 or self.cycles > 25:
            raise ValueError("cycles must be between 1 and 25")


class ImmunofluorescenceWorkflow:
    def __init__(
        self,
        liquid: LiquidHandler,
        plate: PlateController,
        safety: SafetyInterlocks,
        config: StainingConfig,
        run_state: RunState,
    ):
        self.liquid = liquid
        self.plate = plate
        self.safety = safety
        self.config = config
        self.run_state = run_state
        self.operations = LabOperations(liquid, plate, safety)

    def preflight(self) -> None:
        self.liquid.park_for_plate_motion()
        status = self.plate.get_status()
        if status.fault:
            raise RuntimeError(f"Plate preflight fault: {status.fault}")
        if not status.calibrated:
            raise RuntimeError("Plate controller is not calibrated")

    def confirm_fixed_samples_loaded(self) -> None:
        # Simulation proceeds; hardware mode is an explicit operator checkpoint.
        self.run_state.record("CONFIRM_FIXED_SAMPLES")

    def run_cycle(self, cycle: int) -> None:
        dish_ids = list(self.liquid.deck.dish_positions)
        for dish_id in dish_ids:
            self.run_elution(dish_id, cycle)
            self.run_blocking(dish_id, cycle)
            self.run_primary(dish_id, cycle)
            self.run_secondary(dish_id, cycle)
            self.run_dna_staining(dish_id, cycle)
            self.prepare_for_imaging(dish_id, cycle)
            self.pause_for_imaging(dish_id, cycle)

    def replace_dish_liquid(self, dish_id: str, reagent_name: str) -> None:
        reagent = self.liquid.deck.reagent_positions[reagent_name]
        self.operations.replace_solution(
            dish_id,
            reagent.name,
            reagent.volume_per_dish_ul,
            residual_ul=self.config.aspiration_residual_ul,
        )

    def run_elution(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "Elution buffer")
        self.run_state.record(f"CYCLE_{cycle}_ELUTION")

    def run_blocking(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "Blocking buffer")
        self.run_state.record(f"CYCLE_{cycle}_BLOCKING")

    def run_primary(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "Primary antibody")
        self.run_state.record(f"CYCLE_{cycle}_PRIMARY")

    def run_secondary(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "Secondary antibody")
        self.run_state.record(f"CYCLE_{cycle}_SECONDARY")

    def run_dna_staining(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "DNA stain")
        self.run_state.record(f"CYCLE_{cycle}_DNA")

    def prepare_for_imaging(self, dish_id: str, cycle: int) -> None:
        self.replace_dish_liquid(dish_id, "Imaging buffer")
        self.run_state.record(f"CYCLE_{cycle}_IMAGING_BUFFER")

    def pause_for_imaging(self, dish_id: str, cycle: int) -> None:
        self.run_state.record(f"CYCLE_{cycle}_OPERATOR_IMAGING_{dish_id}")

    def finish(self) -> None:
        self.liquid.park_for_plate_motion()
        status = self.plate.home()
        self.safety.verify_pose(status, 0.0, 0.0)
        self.run_state.record("FINISH")
