"""Run a finite, testable VRChat tracker demo; no actual Wi-Fi sensing yet."""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Sequence

from .calibration import Calibration
from .events import StateGate, load_observations
from .motion import ProceduralMotion, scripted_motion
from .osc import OscTrackerSender, TrackerFrame, Vector3


def _positive_float(text: str) -> float:
    number = float(text)
    if not (0 < number <= 10000):
        raise argparse.ArgumentTypeError("must be in (0, 10000]")
    return number


def _port(text: str) -> int:
    value = int(text)
    if not 1 <= value <= 65535:
        raise argparse.ArgumentTypeError("port must be in 1..65535")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wifi-fbt",
        description="Experimental VRChat OSC virtual-tracker sender (synthetic input).",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("demo", "replay"):
        cmd = sub.add_parser(name, help=(
            "Generate procedural motion without sensors" if name == "demo"
            else "Replay JSONL classification observations (not raw CSI)"
        ))
        cmd.add_argument("--send", action="store_true", help="Send UDP packets (default: dry-run)")
        cmd.add_argument("--host", default="127.0.0.1", help="VRChat receiver host")
        cmd.add_argument("--port", type=_port, default=9000, help="VRChat OSC receive port")
        cmd.add_argument("--fps", type=_positive_float, default=30.0)
        cmd.add_argument("--height", type=_positive_float, default=1.70, help="Nominal height in metres")
        cmd.add_argument("--seconds", type=_positive_float, default=None, help="Finite run duration")
        cmd.add_argument("--offset-x", type=float, default=0.0, help="Manual X translation (m)")
        cmd.add_argument("--offset-y", type=float, default=0.0, help="Manual Y translation (m)")
        cmd.add_argument("--offset-z", type=float, default=0.0, help="Manual Z translation (m)")
        cmd.add_argument("--yaw", type=float, default=0.0, help="Manual yaw rotation (degrees)")
        if name == "demo":
            cmd.add_argument("--motion", choices=("idle", "walk", "squat", "cycle"),
                             default="cycle")
        else:
            cmd.add_argument("input", type=Path, help="JSONL file of state observations")
    return parser


def _display(t: float, state: str, frame: TrackerFrame) -> None:
    hip = frame.hip.position
    left = frame.left_foot.position
    right = frame.right_foot.position
    print(
        f"t={t:5.2f}s state={state:5s} "
        f"hip=({hip.x:+.2f},{hip.y:.2f},{hip.z:+.2f}) "
        f"L=({left.x:+.2f},{left.y:.2f},{left.z:+.2f}) "
        f"R=({right.x:+.2f},{right.y:.2f},{right.z:+.2f})",
        flush=True,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not (1 <= args.height <= 2.3):
        parser.error("--height must be between 1.0 and 2.3 metres")
    if args.fps > 240:
        parser.error("--fps must not exceed 240")
    observations = None
    gate = None
    if args.command == "replay":
        try:
            observations = load_observations(args.input)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        gate = StateGate()
    duration = args.seconds or (
        (observations[-1].t + 0.6) if observations else 7.0
    )
    motion = ProceduralMotion(height_m=args.height)
    try:
        calibration = Calibration(
            offset=Vector3(args.offset_x, args.offset_y, args.offset_z),
            yaw_degrees=args.yaw,
        )
    except ValueError as exc:
        parser.error(str(exc))
    sender = OscTrackerSender(args.host, args.port) if args.send else None
    interval = 1.0 / args.fps
    start = time.perf_counter()
    frame_count = 0
    observed = 0
    printed_second = -1
    mode = "SEND" if args.send else "DRY-RUN"
    print(f"WiFi-FBT {mode} — synthetic/recorded states, NOT live CSI; stop with Ctrl+C")
    try:
        while True:
            elapsed = time.perf_counter() - start
            if elapsed >= duration:
                break
            deadline = start + frame_count * interval
            if deadline > time.perf_counter():
                time.sleep(deadline - time.perf_counter())
            elapsed = time.perf_counter() - start
            if elapsed >= duration:
                break
            if observations is None:
                state = scripted_motion(elapsed) if args.motion == "cycle" else args.motion
            else:
                assert gate is not None
                while observed < len(observations) and observations[observed].t <= elapsed:
                    gate.observe(observations[observed])
                    observed += 1
                state = gate.current(elapsed)
            frame = calibration.apply(motion.sample(elapsed, state))
            if sender is not None:
                sender.send_frame(frame)
            second = int(elapsed)
            if second != printed_second:
                _display(elapsed, state, frame)
                printed_second = second
            frame_count += 1
    except KeyboardInterrupt:
        print("Interrupted by user")
    finally:
        if sender is not None:
            sender.close()
    print(f"Done: {frame_count} frames; elapsed={time.perf_counter()-start:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
