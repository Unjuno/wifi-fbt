"""Replay input contract for future Wi-Fi CSI action classifiers.

Input is JSONL observations at a regular cadence, *not* raw CSI samples.
No current implementation reads ESP32 CSI, and this module never claims to.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

from .motion import MOTION_NAMES


@dataclass(frozen=True)
class Observation:
    t: float
    state: str
    confidence: float


def load_observations(path: str | Path) -> list[Observation]:
    """Read ordered time-stamped classifier predictions from JSONL."""
    observations: list[Observation] = []
    with open(path, encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                t = item["t"]
                state = item["state"]
                confidence = item["confidence"]
                if isinstance(t, bool) or isinstance(confidence, bool):
                    raise ValueError("bool is not a numeric observation")
                t = float(t)
                confidence = float(confidence)
                if not math.isfinite(t) or t < 0:
                    raise ValueError("t must be nonnegative and finite")
                if state not in MOTION_NAMES:
                    raise ValueError("unknown state")
                if not math.isfinite(confidence) or not (0.0 <= confidence <= 1.0):
                    raise ValueError("confidence must be in [0, 1]")
                if observations and t < observations[-1].t:
                    raise ValueError("observations must be ordered by t")
            except (ValueError, KeyError, TypeError, AttributeError) as exc:
                raise ValueError(f"invalid observation on line {line_number}: {exc}") from exc
            observations.append(Observation(t, state, confidence))
    if not observations:
        raise ValueError("observation file is empty")
    return observations


class StateGate:
    """Debounce confident predictions and fail safely to idle on dropout."""

    def __init__(
        self,
        confidence_threshold: float = 0.65,
        hold_seconds: float = 0.15,
        stale_seconds: float = 0.55,
    ):
        if not (0 <= confidence_threshold <= 1):
            raise ValueError("confidence_threshold must be in [0, 1]")
        if hold_seconds < 0 or stale_seconds <= 0:
            raise ValueError("hold_seconds must be >=0 and stale_seconds >0")
        self.confidence_threshold = confidence_threshold
        self.hold_seconds = hold_seconds
        self.stale_seconds = stale_seconds
        self._candidate = "idle"
        self._candidate_since = 0.0
        self._accepted = "idle"
        self._last_valid: float | None = None
        self._last_observed: float | None = None

    def observe(self, sample: Observation) -> None:
        if self._last_observed is not None and sample.t < self._last_observed:
            raise ValueError("out-of-order observation")
        self._last_observed = sample.t
        if sample.confidence < self.confidence_threshold:
            return
        if sample.state != self._candidate:
            self._candidate = sample.state
            self._candidate_since = sample.t
        self._last_valid = sample.t

    def current(self, t: float) -> str:
        if self._last_valid is None or (t - self._last_valid) > self.stale_seconds:
            self._accepted = "idle"
            self._candidate = "idle"
            self._candidate_since = t
            return "idle"
        if (t - self._candidate_since) >= self.hold_seconds:
            self._accepted = self._candidate
        return self._accepted
