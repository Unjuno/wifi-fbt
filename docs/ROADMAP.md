# Development roadmap

We optimize for *natural VRChat behavior*, not millimetre-accurate reconstruction. Check each gate before purchasing more hardware or training a larger model.

## Milestone 0 — OSC synthetic demo (in progress)

- [x] Dependency-free OSC serialization, finite demo, 3 tracker slots, dry-run
- [x] Unit tests for packets, motion invariants and unreliable input fallback
- [ ] Test on actual VRChat PCVR using a real avatar (not verified by CI)
- [ ] Calibrate world-frame origin, scale, rotation and tracker assignment

Gate: user can reliably see three trackers in VRChat, calibrate them and stop the sender. No claims of physical tracking.

## Milestone 1 — HMD-only baseline

- Read actual HMD/controllers via SteamVR/OpenXR adapter (choose one after implementation check)
- Infer likely movement; implement contact-aware procedural gait or licensed motion prior
- Preserve stationary feet and avoid floor penetration
- Benchmark perceived naturalness and movement onset latency

Gate: natural standing, turning, squatting and stepping without any Wi-Fi data.

## Milestone 2 — Wi-Fi CSI capture

- Confirm chipset and ESP-IDF version; record channel, bandwidth, antenna geometry and packet frequency
- Start with two ESP32-S3 nodes / Espressif CSI examples
- Store timestamped CSI locally; implement recording/replay and clock alignment
- Compare stationary room, movement and furniture changes

Gate: real CSI is captured with reproducible metadata, not simulated CSI.

## Milestone 3 — Action state recognition

- Collect labels for idle, walking, crouching, rising; keep held-out people and sessions
- Train light baseline (hand-crafted time-frequency features + linear classifier)
- Expose timestamp, state and confidence through an adapter
- Tune hysteresis, stale timeout and false positive policy

Gate: Wi-Fi observations improve movement-state recognition over HMD-only baseline on held-out sessions.

## Milestone 4 — Integrated comparison

- Fuse CSI action state with HMD pose before motion synthesis
- Compare HMD-only and HMD+CSI at the same latency and compute budgets
- Report confusion matrix, onset p95, false movement rate, qualitative motion rating
- Run in a second room and publish limitations

Gate: measurable benefit versus simpler system. If not, revise or remove the CSI dependency.

## Out of scope for the MVP

Full 3D radio tomography, accurate joint-by-joint radio pose recovery, multi-person tracking, and generic plug-and-play use with arbitrary consumer routers.
