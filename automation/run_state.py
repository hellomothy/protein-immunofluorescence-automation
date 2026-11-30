"""Run checkpoints and safe operator-controlled recovery."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class RunState:
    run_id: str
    protocol: str
    checkpoint: str = "START"
    completed_steps: list[str] = field(default_factory=list)
    started_utc: str = field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    updated_utc: str = field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))

    def record(self, checkpoint: str) -> None:
        self.completed_steps.append(checkpoint)
        self.checkpoint = checkpoint
        self.updated_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=2)+"\n")

    @classmethod
    def load(cls, path: Path) -> "RunState":
        return cls(**json.loads(path.read_text()))
