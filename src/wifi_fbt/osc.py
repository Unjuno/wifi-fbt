"""Dependency-free OSC 1.0 encoder and VRChat tracker UDP sender.

Protocol: one OSC address, a ',fff' type tag, and three network-endian
32-bit floats. This intentionally does not implement arbitrary OSC messages.
"""

from __future__ import annotations

import math
import socket
import struct
from dataclasses import dataclass
from typing import Iterable


def _osc_string(text: str) -> bytes:
    if not text or "\x00" in text:
        raise ValueError("OSC strings must be nonempty and contain no NUL")
    encoded = text.encode("ascii") + b"\x00"
    return encoded + b"\x00" * ((-len(encoded)) % 4)


def encode_vector3(address: str, values: Iterable[float]) -> bytes:
    """Encode an OSC message containing exactly three finite 32-bit floats."""
    if not address.startswith("/"):
        raise ValueError("OSC address must begin with /")
    xyz = tuple(values)
    if len(xyz) != 3:
        raise ValueError("vector must have exactly three values")
    try:
        floats = tuple(float(v) for v in xyz)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("vector values must be numeric") from exc
    if not all(math.isfinite(v) for v in floats):
        raise ValueError("vector values must be finite")
    try:
        packed = struct.pack(">fff", *floats)
    except (OverflowError, struct.error) as exc:
        raise ValueError("vector values must fit float32") from exc
    return _osc_string(address) + _osc_string(",fff") + packed


@dataclass(frozen=True)
class Vector3:
    """X, Y, Z in Unity world space; metres for position, degrees for Euler."""

    x: float
    y: float
    z: float

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def blend(self, target: "Vector3", fraction: float) -> "Vector3":
        return Vector3(
            self.x + (target.x - self.x) * fraction,
            self.y + (target.y - self.y) * fraction,
            self.z + (target.z - self.z) * fraction,
        )


@dataclass(frozen=True)
class TrackerPose:
    position: Vector3
    rotation: Vector3


@dataclass(frozen=True)
class TrackerFrame:
    """Demo slots: 1=hip, 2=left foot, 3=right foot (not VRChat-fixed)."""

    hip: TrackerPose
    left_foot: TrackerPose
    right_foot: TrackerPose

    def indexed(self) -> tuple[tuple[int, TrackerPose], ...]:
        return ((1, self.hip), (2, self.left_foot), (3, self.right_foot))


class OscTrackerSender:
    """Send world-space tracker transforms to VRChat over UDP.

    VRChat's actual body-part assignment happens during calibration; the slot
    mapping above is a convention of *this sender*, not a VRChat guarantee.
    """

    def __init__(self, host: str = "127.0.0.1", port: int = 9000):
        if not (1 <= port <= 65535):
            raise ValueError("port must be in 1..65535")
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._destination = (host, port)

    def send_frame(self, frame: TrackerFrame) -> None:
        for index, pose in frame.indexed():
            for part, xyz in (
                ("position", pose.position.as_tuple()),
                ("rotation", pose.rotation.as_tuple()),
            ):
                packet = encode_vector3(f"/tracking/trackers/{index}/{part}", xyz)
                self._socket.sendto(packet, self._destination)

    def close(self) -> None:
        self._socket.close()

    def __enter__(self) -> "OscTrackerSender":
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()
