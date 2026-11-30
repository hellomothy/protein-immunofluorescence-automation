"""Coordinate transforms for the custom two-axis plate adapter.

Coordinate convention:
- deck coordinates are right-handed millimetres, Z upward.
- dish-local coordinates use +X right, +Y toward tray width, +Z upward.
- all measured/cad values are explicit so they can be replaced by calibration.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable


Vector = tuple[float, float, float]


def radians(degrees: float) -> float:
    return math.radians(degrees)


def rx(point: Vector, angle_deg: float) -> Vector:
    c, s = math.cos(radians(angle_deg)), math.sin(radians(angle_deg))
    x, y, z = point
    return (x, c*y-s*z, s*y+c*z)


def ry(point: Vector, angle_deg: float) -> Vector:
    c, s = math.cos(radians(angle_deg)), math.sin(radians(angle_deg))
    x, y, z = point
    return (c*x+s*z, y, -s*x+c*z)


def add(a: Vector, b: Vector) -> Vector:
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def sub(a: Vector, b: Vector) -> Vector:
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def mat_rotate_y(point: Vector, angle_deg: float) -> Vector:
    return ry(point, angle_deg)


@dataclass(frozen=True)
class DishGeometry:
    diameter_mm: float = 40.0
    rim_height_mm: float = 0.0
    recessed_floor_depth_mm: float = 0.0
    recessed_region_diameter_mm: float = 0.0
    max_working_volume_ul: float = 1000.0
    approach_clearance_mm: float = 20.0
    floor_safety_margin_mm: float = 2.0


@dataclass(frozen=True)
class PlateGeometry:
    # CAD dimensions from plate_adapter.scad.
    pitch_pivot_cad: Vector = (63.9, 0.0, 36.0)
    tray_y_positions_cad: tuple[float, ...] = (21.375, 65.625)
    dish_x_positions_cad: tuple[float, ...] = (21.3, 63.9, 106.5)
    tray_top_z_cad: float = 33.5
    holder_diameter_mm: float = 42.4
    holder_bore_mm: float = 40.4

    # Measured/calibrated mapping from adapter origin to Hamilton deck origin.
    deck_rotation_deg: float = 0.0
    deck_translation_mm: Vector = (0.0, 0.0, 0.0)
    measurement_status: str = "UNCALIBRATED"

    dish: DishGeometry = field(default_factory=DishGeometry)

    def deck_transform(self, point: Vector) -> Vector:
        c, s = math.cos(radians(self.deck_rotation_deg)), math.sin(radians(self.deck_rotation_deg))
        x, y, z = point
        rotated = (c*x-s*y, s*x+c*y, z)
        return add(rotated, self.deck_translation_mm)

    def tray_pose(self, tray_index: int, roll_deg: float, pitch_deg: float) -> dict[str, Vector]:
        if tray_index not in (0, 1):
            raise ValueError("tray_index must be 0 or 1")
        tray_y = self.tray_y_positions_cad[tray_index]

        # Dish center in tray-local frame. Roll occurs around the tray X axis
        # at the tray axis origin, then pitch rotates the entire moving frame.
        local_center = (0.0, 0.0, self.tray_top_z_cad)
        rolled_center = rx(local_center, roll_deg)
        moving_frame_point = add(rolled_center, (0.0, tray_y, 0.0))

        pivot = self.pitch_pivot_cad
        pitched = ry(sub(moving_frame_point, pivot), pitch_deg)
        pitched = add(pitched, pivot)
        base_point = self.deck_transform(pitched)

        local_normal = rx((0.0, 0.0, 1.0), roll_deg)
        normal_moving = ry(local_normal, pitch_deg)
        normal_deck = self.deck_transform(add(normal_moving, (0.0, 0.0, 0.0)))
        origin_deck = self.deck_transform((0.0, 0.0, 0.0))
        normal_deck = sub(normal_deck, origin_deck)
        normal_length = math.sqrt(sum(v*v for v in normal_deck))
        normal_deck = tuple(v/normal_length for v in normal_deck)
        return {"center": base_point, "normal": normal_deck}

    def dish_pose(self, dish_id: str, roll_deg: float, pitch_deg: float) -> dict[str, Vector]:
        tray_index, holder_index = self.parse_dish_id(dish_id)
        tray_y = self.tray_y_positions_cad[tray_index]
        dish_x = self.dish_x_positions_cad[holder_index]

        local = (dish_x, 0.0, self.tray_top_z_cad)
        rolled = rx(local, roll_deg)
        moving_frame_point = add(rolled, (0.0, tray_y, 0.0))
        pivot = self.pitch_pivot_cad
        pitched = add(ry(sub(moving_frame_point, pivot), pitch_deg), pivot)
        center = self.deck_transform(pitched)

        normal_moving = ry(rx((0.0, 0.0, 1.0), roll_deg), pitch_deg)
        normal_deck = sub(self.deck_transform(normal_moving), self.deck_transform((0.0, 0.0, 0.0)))
        length = math.sqrt(sum(v*v for v in normal_deck))
        normal = tuple(v/length for v in normal_deck)
        return {"center": center, "normal": normal}

    @staticmethod
    def parse_dish_id(dish_id: str) -> tuple[int, int]:
        try:
            tray_text, holder_text = dish_id.upper().split("-")
            return int(tray_text.replace("A", "0").replace("B", "1")), int(holder_text)-1
        except (AttributeError, ValueError):
            raise ValueError("dish_id must look like A-1, A-2, A-3, B-1, ...")

    def target_xyz(
        self,
        dish_id: str,
        roll_deg: float,
        pitch_deg: float,
        local_xy: Vector = (0.0, 0.0, 0.0),
        height_mm: float = 0.0,
    ) -> Vector:
        tray_index, holder_index = self.parse_dish_id(dish_id)
        tray_y = self.tray_y_positions_cad[tray_index]
        dish_x = self.dish_x_positions_cad[holder_index]
        lx, ly, lz = local_xy
        local = (dish_x+lx, ly, self.tray_top_z_cad+lz+height_mm)
        rolled = rx(local, roll_deg)
        moving = add(rolled, (0.0, tray_y, 0.0))
        pivot = self.pitch_pivot_cad
        pitched = add(ry(sub(moving, pivot), pitch_deg), pivot)
        return self.deck_transform(pitched)

    def lower_side_xyz(
        self,
        dish_id: str,
        roll_deg: float,
        pitch_deg: float,
        radius_fraction: float = 0.75,
    ) -> Vector:
        pose = self.dish_pose(dish_id, roll_deg, pitch_deg)
        center, normal = pose["center"], pose["normal"]
        gravity = (0.0, 0.0, -1.0)
        dot = sum(gravity[i]*normal[i] for i in range(3))
        tangent = tuple(gravity[i]-dot*normal[i] for i in range(3))
        length = math.sqrt(sum(v*v for v in tangent))
        if length < 1e-9:
            return center
        down = tuple(v/length for v in tangent)
        # Placeholder: experimental pooling direction must be measured.
        radius = self.dish.diameter_mm/2*radius_fraction
        return tuple(center[i]+down[i]*radius for i in range(3))

    def safe_approach_xyz(
        self,
        dish_id: str,
        roll_deg: float,
        pitch_deg: float,
    ) -> Vector:
        pose = self.dish_pose(dish_id, roll_deg, pitch_deg)
        center, normal = pose["center"], pose["normal"]
        height = self.dish.approach_clearance_mm
        return tuple(center[i]+normal[i]*height for i in range(3))
