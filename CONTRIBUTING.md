# Contributing

Contributions are welcome when they have a clear, reproducible test case and stay within the documented scope.

1. Create a descriptive issue before substantial architecture changes.
2. Keep OSC protocol code and CSI/model code separated; do not label synthetic input as real sensing.
3. Run `python -m unittest discover -s tests -v` and `python -m wifi_fbt demo --seconds 0.2`.
4. When making performance claims, include actual hardware, software versions, capture settings, trial count, median/p95 and ground truth protocol.
5. Do not commit raw CSI captures, personally identifying data, private network details, unauthorized recordings, trained weights with unknown provenance or code with incompatible licenses.
6. Avoid depending on commercial services for core operation; keep local-only operation possible.

Development should be compatible with Python 3.10+ and preferably use standard-library dependencies for the data plane. We may add explicitly versioned dependencies where justified by measurements.
