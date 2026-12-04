# Input / output contract (pre-alpha)

## OSC output

Transport: OSC 1.0 messages over UDP; default destination `127.0.0.1:9000`.
The sender emits six datagrams per frame:

| Slot | Part in this demo | Path | Values |
| --- | --- | --- | --- |
| 1 | hip | `/tracking/trackers/1/position` | `(x, y, z)` float32, metres |
| 1 | hip | `/tracking/trackers/1/rotation` | `(x, y, z)` float32, Euler degrees |
| 2 | left foot | `/tracking/trackers/2/position` | `(x, y, z)` float32, metres |
| 2 | left foot | `/tracking/trackers/2/rotation` | `(x, y, z)` float32, Euler degrees |
| 3 | right foot | `/tracking/trackers/3/position` | `(x, y, z)` float32, metres |
| 3 | right foot | `/tracking/trackers/3/rotation` | `(x, y, z)` float32, Euler degrees |

VRChat maps tracker slots through calibration, **not by a standard numbering convention**. Coordinate system is left-handed Unity world space, +Y up, 1 unit = 1 metre. Euler rotations are applied in Z-X-Y order by VRChat. No automatic tracker/head origin alignment is implemented yet. Zero rotations are test placeholders.

Official spec: https://docs.vrchat.com/docs/osc-trackers

## Simulated classifier observations (JSONL)

One UTF-8 JSON record per line, ordered by nondecreasing time:

```json
{"t":0.0,"state":"idle","confidence":0.99}
```

| Field | Definition | Unit | Allowed values |
| --- | --- | --- | --- |
| `t` | seconds from start of replay | seconds | finite nonnegative number; nondecreasing |
| `state` | predicted action | — | `idle`, `walk`, `squat` |
| `confidence` | classifier confidence | fraction | finite number in [0, 1] |

The JSONL file represents **post-inference action labels, not raw CSI**. A future hardware receiver must emit the same labels at a regular cadence (target at least 10 Hz) or define an equivalent live streaming adapter.

The state gate uses confidence >= 0.65, a 150 ms dwell time, and reverts to idle 550 ms after the last confident observation. These are design defaults, **not calibrated measurements**. The generator smooths transitions with a 150 ms time constant; it does not attempt to reproduce an individual's actual foot positions.

## Safety and validation

- Dry-run is the default. Explicit `--send` is required for OSC network output.
- Test with the VRChat OSC debug interface or a local UDP listener before connecting physical sensing.
- `--height` is nominal model height, not a height measurement.
- For OSC head alignment, see VRChat's official tracking-space guidance. This project does not yet emit head anchors.
- Input timestamps currently assume one local monotonic clock; clock synchronization from different machines is future work.

## Manual alignment

The CLI supports `--yaw` (degrees around Unity +Y) and `--offset-x`, `--offset-y`, `--offset-z` (world-space metres). These are applied to all tracker poses just before encoding OSC; automatic head alignment remains unimplemented.
