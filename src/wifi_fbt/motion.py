"""A deterministic, synthetic baseline; NOT a human pose estimator.

For a production avatar, replace this generator with HMD-conditioned IK,
foot contacts, and/or a learned motion prior. Motions here only demonstrate
OSC transport, state transitions, and calibration plumbing.
"""

from __future__ import annotations

import math
from typing import Literal

from .osc import TrackerFrame, TrackerPose, Vector3

MotionName = Literal["idle", "walk", "squat"]
MOTION_NAMES = frozenset(("idle", "walk", "squat"))


class ProceduralMotion:
    """Generate a nominal hip + left/right foot gait in Unity coordinates.

    All coordinates are world-space metres, with +Y up. Tracker orientations
    are identity Euler rotations, not inferred limb or foot orientation.
    Nominal limb proportions are *not* a measurement of the user.
    """

    def __init__(self, height_m: float = 1.70, transition_seconds: float = 0.15):
        if not (1.0 <= height_m <= 2.3) or not math.isfinite(height_m):
            raise ValueError("height_m must be finite and in 1.0..2.3")
        if transition_seconds <= 0 or not math.isfinite(transition_seconds):
            raise ValueError("transition_seconds must be positive and finite")
        self.height_m = height_m
        self.transition_seconds = transition_seconds
        self._previous: TrackerFrame | None = None
        self._previous_t: float | None = None

    def sample(self, t: float, motion: str = "idle") -> TrackerFrame:
        """Return a smoothed frame at nondecreasing monotonic time t (s)."""
        if motion not in MOTION_NAMES:
            raise ValueError(f"unknown motion: {motion}")
        if not math.isfinite(t) or t < 0:
            raise ValueError("time must be a nonnegative finite number")
        if self._previous_t is not None and t < self._previous_t:
            raise ValueError("timestamps must be nondecreasing")

        hip_y = self.height_m * 0.53
        foot_y = 0.055
        spacing = self.height_m * 0.07
        hip_z = 0.0
        left_y, right_y = foot_y, foot_y
        left_z, right_z = 0.0, 0.0
        if motion == "walk":
            phase = 2 * math.pi * 1.35 * t
            left, right = math.sin(phase), -math.sin(phase)
            left_y += 0.12 * max(0.0, left)
            right_y += 0.12 * max(0.0, right)
            left_z = 0.18 * left
            right_z = 0.18 * right
            hip_y += 0.012 * abs(math.sin(phase))
        elif motion == "squat":
            fraction = 0.5 - 0.5 * math.cos(2 * math.pi * 0.32 * t)
            hip_y -= self.height_m * 0.20 * fraction
            hip_z += 0.07 * fraction

        zero = Vector3(0.0, 0.0, 0.0)
        target = TrackerFrame(
            hip=TrackerPose(Vector3(0.0, hip_y, hip_z), zero),
            left_foot=TrackerPose(Vector3(-spacing, left_y, left_z), zero),
            right_foot=TrackerPose(Vector3(spacing, right_y, right_z), zero),
        )

        if self._previous is not None and self._previous_t is not None:
            dt = t - self._previous_t
            weight = 1.0 - math.exp(-dt / self.transition_seconds)
            target = TrackerFrame(*(
                TrackerPose(
                    getattr(self._previous, key).position.blend(
                        getattr(target, key).position, weight
                    ),
                    zero,
                )
                for key in ("hip", "left_foot", "right_foot")
            ))
        self._previous = target
        self._previous_t = t
        return target


def scripted_motion(t: float) -> MotionName:
    """Synthetic demo cycle: 2 s idle, 3 s walk, 2 s squat, repeat."""
    cycle = t % 7.0
    if cycle < 2.0:
        return "idle"
    if cycle < 5.0:
        return "walk"
    return "squat"
