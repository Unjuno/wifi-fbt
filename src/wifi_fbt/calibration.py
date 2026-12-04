"""Manual tracking-space alignment before sending VRChat OSC messages."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .osc import TrackerFrame, TrackerPose, Vector3


@dataclass(frozen=True)
class Calibration:
    """Rotate around +Y then translate, using left-handed Unity world axes.

    This is a manual affine adjustment, not an HMD or VRChat calibration.
    +90 deg yaw rotates a forward (+Z) vector toward +X.
    """

    offset: Vector3 = field(default_factory=lambda: Vector3(0.0, 0.0, 0.0))
    yaw_degrees: float = 0.0

    def __post_init__(self) -> None:
        values = (*self.offset.as_tuple(), self.yaw_degrees)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("calibration values must be finite")

    def apply(self, frame: TrackerFrame) -> TrackerFrame:
        angle = math.radians(self.yaw_degrees)
        sine, cosine = math.sin(angle), math.cos(angle)

        def adjust(pose: TrackerPose) -> TrackerPose:
            p, r = pose.position, pose.rotation
            shifted = Vector3(
                cosine * p.x + sine * p.z + self.offset.x,
                p.y + self.offset.y,
                -sine * p.x + cosine * p.z + self.offset.z,
            )
            rotated = Vector3(r.x, r.y + self.yaw_degrees, r.z)
            return TrackerPose(shifted, rotated)

        return TrackerFrame(adjust(frame.hip), adjust(frame.left_foot),
                            adjust(frame.right_foot))
