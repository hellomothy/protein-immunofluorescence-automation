"""Structured labware, reagent, and resource definitions."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


@dataclass(frozen=True)
class Reagent:
    name: str
    container: Literal["50ml_tube", "1.5ml_tube", "reservoir", "plate_well", "waste"]
    deck_position: str
    liquid_class: str
    volume_per_dish_ul: float
    dead_volume_ul: float = 0.0
    preparation_allowance_ul: float = 0.0
    light_protected: bool = False
    fresh_tip: bool = True


@dataclass
class Dish:
    dish_id: str
    position: str
    max_volume_ul: float
    residual_volume_ul: float = 30.0
    current_volume_ul: float = 0.0
    aspiration_height_mm: float | None = None
    dispense_height_mm: float | None = None


@dataclass
class TipResource:
    rack_position: str
    tip_type: str
    remaining: int


@dataclass
class DeckLayout:
    name: str
    layout_id: str
    dish_positions: dict[str, Dish] = field(default_factory=dict)
    reagent_positions: dict[str, Reagent] = field(default_factory=dict)
    tip_racks: dict[str, TipResource] = field(default_factory=dict)
    waste_position: str = "Waste"
