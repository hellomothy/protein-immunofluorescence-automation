"""Short declarative entry point for the reusable automation system."""

from __future__ import annotations

import uuid
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from automation.labware import DeckLayout, Dish, Reagent
from automation.plate_controller_client import SimulationPlateController
from automation.plate_geometry import PlateGeometry
from automation.hamilton_client import HamiltonClient
from automation.liquid_handling import LiquidHandler
from automation.safety import SafetyInterlocks
from automation.workflow import ImmunofluorescenceWorkflow, StainingConfig
from automation.run_state import RunState


def build_simulation() -> tuple[ImmunofluorescenceWorkflow, RunState]:
    geometry = PlateGeometry()
    plate = SimulationPlateController()
    plate.connect()
    robot = HamiltonClient(simulate=True)
    robot.instrument_init()
    safety = SafetyInterlocks(geometry)
    dish = Dish("A-1", "Adapter@A1", max_volume_ul=1000.0, residual_volume_ul=30.0)
    reagents = {
        name: Reagent(name, container, "Operator-configured", "Operator-configured",
                      volume_ul, light_protected=name in {"Secondary antibody", "DNA stain", "Imaging buffer"})
        for name, container, volume_ul in [
            ("Elution buffer", "reservoir", 100.0),
                ("Blocking buffer", "reservoir", 30.0),
                ("Primary antibody", "1.5ml_tube", 30.0),
                ("Secondary antibody", "1.5ml_tube", 30.0),
            ("DNA stain", "1.5ml_tube", 100.0),
            ("Imaging buffer", "reservoir", 100.0),
        ]
    }
    deck = DeckLayout(
        "40 mm dish simulation",
        "SIM",
        dish_positions={"A-1": dish},
        reagent_positions=reagents,
    )
    liquid = LiquidHandler(robot, plate, geometry, deck, safety)
    state = RunState(str(uuid.uuid4()), "4i_simulation")
    workflow = ImmunofluorescenceWorkflow(
        liquid,
        plate,
        safety,
        StainingConfig(cycles=2),
        state,
    )
    return workflow, state


def main() -> int:
    workflow, state = build_simulation()
    workflow.preflight()
    workflow.confirm_fixed_samples_loaded()
    for cycle in range(1, workflow.config.cycles+1):
        workflow.run_cycle(cycle)
    workflow.finish()
    print(f"Simulation complete: {len(state.completed_steps)} checkpoints")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
