"""Typed, transport-independent plate-controller API."""

from __future__ import annotations

import json
import time
import urllib.request
import urllib.error
import uuid
from dataclasses import dataclass, asdict
from typing import Protocol


@dataclass(frozen=True)
class PlateStatus:
    roll_deg: float
    pitch_deg: float
    is_moving: bool
    calibrated: bool
    fault: str | None
    timestamp: float
    command_id: str | None = None
    settled: bool = True


class PlateController(Protocol):
    def connect(self) -> None: ...
    def home(self, timeout_s: float = 60.0) -> PlateStatus: ...
    def move_to(self, roll: float, pitch: float, timeout_s: float = 60.0) -> PlateStatus: ...
    def start_rocking(self, amplitude: float, cycles: int, timeout_s: float = 120.0) -> PlateStatus: ...
    def stop(self) -> PlateStatus: ...
    def get_pose(self) -> PlateStatus: ...
    def is_moving(self) -> bool: ...
    def wait_until_settled(self, timeout_s: float = 60.0) -> PlateStatus: ...
    def get_status(self) -> PlateStatus: ...
    def close(self) -> None: ...


class HardwareOwnershipError(RuntimeError):
    pass


class SimulationPlateController:
    """Deterministic hardware-free implementation for workflow tests."""

    def __init__(self, limit_deg: float = 15.0):
        self.limit_deg = limit_deg
        self.status = PlateStatus(0.0, 0.0, False, True, None, time.time())

    def connect(self) -> None:
        return

    def _bounded(self, value: float, name: str) -> float:
        if not isinstance(value, (int, float)) or abs(value) > self.limit_deg:
            raise ValueError(f"{name} must be between ±{self.limit_deg:g} degrees")
        return float(value)

    def _complete(self, roll: float, pitch: float) -> PlateStatus:
        command_id = str(uuid.uuid4())
        self.status = PlateStatus(roll, pitch, False, True, None, time.time(), command_id, True)
        return self.status

    def home(self, timeout_s: float = 60.0) -> PlateStatus:
        return self._complete(0.0, 0.0)

    def move_to(self, roll: float, pitch: float, timeout_s: float = 60.0) -> PlateStatus:
        return self._complete(self._bounded(roll, "roll"), self._bounded(pitch, "pitch"))

    def start_rocking(self, amplitude: float, cycles: int, timeout_s: float = 120.0) -> PlateStatus:
        amplitude = self._bounded(amplitude, "amplitude")
        if not 1 <= cycles <= 100:
            raise ValueError("cycles must be between 1 and 100")
        return self._complete(amplitude, 0.0)

    def stop(self) -> PlateStatus:
        return self._complete(self.status.roll_deg, self.status.pitch_deg)

    def get_pose(self) -> PlateStatus:
        return self.status

    def is_moving(self) -> bool:
        return self.status.is_moving

    def wait_until_settled(self, timeout_s: float = 60.0) -> PlateStatus:
        return self.status

    def get_status(self) -> PlateStatus:
        return self.status

    def close(self) -> None:
        return


class HttpPlateController:
    """JSON HTTP client for a bridge running beside plate_controller.py."""

    def __init__(self, base_url: str, timeout_s: float = 3.0):
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s

    def _request(self, path: str, payload: dict | None = None) -> PlateStatus:
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + path,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST" if payload is not None else "GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise HardwareOwnershipError(f"Plate controller connection lost: {exc}") from exc
        if body.get("ok") is False:
            raise HardwareOwnershipError(body.get("error", "Plate controller fault"))
        status = body.get("status", body)
        return PlateStatus(**{k: status[k] for k in PlateStatus.__dataclass_fields__ if k in status})

    def connect(self) -> None:
        self.get_status()

    def home(self, timeout_s: float = 60.0) -> PlateStatus:
        return self._request("/home", {"timeout_s": timeout_s, "command_id": str(uuid.uuid4())})

    def move_to(self, roll: float, pitch: float, timeout_s: float = 60.0) -> PlateStatus:
        return self._request("/move", {"roll": roll, "pitch": pitch, "timeout_s": timeout_s,
                                       "command_id": str(uuid.uuid4())})

    def start_rocking(self, amplitude: float, cycles: int, timeout_s: float = 120.0) -> PlateStatus:
        return self._request("/rock", {"amplitude": amplitude, "cycles": cycles,
                                       "timeout_s": timeout_s, "command_id": str(uuid.uuid4())})

    def stop(self) -> PlateStatus:
        return self._request("/stop", {"command_id": str(uuid.uuid4())})

    def get_pose(self) -> PlateStatus:
        return self.get_status()

    def is_moving(self) -> bool:
        return self.get_status().is_moving

    def wait_until_settled(self, timeout_s: float = 60.0) -> PlateStatus:
        return self._request("/wait", {"timeout_s": timeout_s})

    def get_status(self) -> PlateStatus:
        return self._request("/status")

    def close(self) -> None:
        return
