"""Hamilton VENUS SDK adapter.

Hardware calls intentionally remain behind this type. The SDK is optional and
is imported only in hardware mode.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class HamiltonUnavailable(RuntimeError):
    pass


@dataclass
class HamiltonStatus:
    initialized: bool
    instrument_name: str
    parked: bool
    simulation: bool
    pipetting_modes: tuple[str, ...] = ("1mL_span8", "MPH96")


class HamiltonClient:
    def __init__(
        self,
        simulate: bool = True,
        instrument: str = "STARlet",
        pipetting_modes: tuple[str, ...] = ("1mL_span8", "MPH96"),
    ):
        self.simulate = simulate
        self.instrument = instrument
        self.pipetting_modes = pipetting_modes
        self.client: Any | None = None
        self.initialized = False
        self.parked = False

    def __enter__(self) -> "HamiltonClient":
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def connect(self) -> HamiltonStatus:
        if self.simulate:
            self.initialized = True
            self.parked = True
            return HamiltonStatus(True, "SIMULATION STARlet", True, True, self.pipetting_modes)
        try:
            if self.instrument.upper() == "VANTAGE":
                from hamilton_venus import VantageClient
                self.client = VantageClient(simulate=False, auto_connect=True)
            else:
                from hamilton_venus import StarClient
                self.client = StarClient(simulate=False, auto_connect=True)
        except ImportError as exc:
            raise HamiltonUnavailable("hamilton-venus SDK is not installed") from exc
        self.client.start()
        return HamiltonStatus(False, self.instrument, False, False, self.pipetting_modes)

    def instrument_init(self) -> HamiltonStatus:
        if not self.simulate:
            if self.client is None:
                raise HamiltonUnavailable("Hamilton client is not connected")
            self.client.instrument_init()
        self.initialized = True
        self.parked = True
        return HamiltonStatus(True, self.instrument, True, self.simulate, self.pipetting_modes)

    def park_for_plate_motion(self) -> HamiltonStatus:
        if not self.initialized:
            raise HamiltonUnavailable("Instrument is not initialized")
        # Hardware implementation must call the target instrument's verified
        # park/travel command. It is deliberately not inferred from this file.
        self.parked = True
        return HamiltonStatus(True, self.instrument, True, self.simulate, self.pipetting_modes)

    def get_status(self) -> HamiltonStatus:
        return HamiltonStatus(
            self.initialized,
            self.instrument,
            self.parked,
            self.simulate,
            self.pipetting_modes,
        )

    def close(self) -> None:
        if self.client is not None:
            try:
                self.client.stop()
            finally:
                self.client = None
        self.initialized = False
        self.parked = False
