import pytest

from automation.labware import DeckLayout, Dish, Reagent
from automation.hamilton_client import HamiltonClient
from automation.plate_controller_client import SimulationPlateController
from automation.plate_geometry import PlateGeometry
from automation.safety import SafetyInterlocks
from automation.liquid_handling import LiquidHandler, LiquidHandlingFault


def make_handler():
    geometry = PlateGeometry(measurement_status="TEST")
    plate = SimulationPlateController()
    robot = HamiltonClient(simulate=True)
    robot.instrument_init()
    deck = DeckLayout(
        "test",
        "TEST",
        dish_positions={"A-1": Dish("A-1", "A1", 1000.0, residual_volume_ul=30.0)},
        reagent_positions={
            "PBS": Reagent("PBS", "reservoir", "A1", "test-liquid", 100.0)
        },
    )
    safety = SafetyInterlocks(geometry)
    return LiquidHandler(robot, plate, geometry, deck, safety)


def test_transfer_tracks_volume_and_limit():
    handler = make_handler()
    handler.park_for_plate_motion()
    result = handler.transfer("PBS", "A-1", 100.0)
    assert result.volume_ul == 100.0
    assert handler.deck.dish_positions["A-1"].current_volume_ul == 100.0


def test_aspirate_residual_guard():
    handler = make_handler()
    handler.deck.dish_positions["A-1"].current_volume_ul = 50.0
    with pytest.raises(LiquidHandlingFault):
        handler.aspirate_from_dish("A-1", 30.0, residual_volume_ul=30.0)
